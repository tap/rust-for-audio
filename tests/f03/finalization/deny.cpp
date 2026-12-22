// The pinned relocation checker supplies predictions and byte decoding.
#include "validator.inc"
#include <cstdio>
#include <fstream>
#include <llvm/ExecutionEngine/Orc/ExecutorProcessControl.h>
#include <llvm/ExecutionEngine/Orc/ObjectLinkingLayer.h>

namespace {
using namespace llvm::orc;

// Linux x86-64 snapshots only. No map address or pathname leaves the worker.
bool covers(uintptr_t lo, uintptr_t hi, StringRef mode, uintptr_t address, size_t count) {
    return mode == "rw-p" && lo <= address && address < hi && count <= hi - address;
}

template <size_t N> void observe(const char (&buffer)[N]) {
    std::ifstream maps("/proc/self/maps");
    auto start = reinterpret_cast<uintptr_t>(buffer);
    std::string line;
    while (std::getline(maps, line)) {
        unsigned long lo, hi;
        char mode[5];
        check(std::sscanf(line.c_str(), "%lx-%lx %4s", &lo, &hi, mode) == 3, "map fields");
        if (covers(lo, hi, mode, start, N)) return;
    }
    check(false, "missing private data mapping");
}

// One synchronous lookup at a time. The reporter and plugin outlive both links.
struct TrialState final : ObjectLinkingLayer::Plugin {
    JITDylib *owner = nullptr;
    unsigned starts = 0, loaded = 0, denied = 0, failed = 0, destroyed = 0;

    ResourceKey expected = 0;
    unsigned removed = 0;

    void notifyLoaded(MaterializationResponsibility &mr) override {
        ExitOnError checked;
        checked(mr.withResourceKeyDo([&](ResourceKey actual) {
            check(actual == expected, "wrong tracker");
        }));
        check(&mr.getTargetJITDylib() == owner && ++loaded == starts, "loaded");
    }
    Error notifyEmitted(MaterializationResponsibility &) override {
        check(false, "emitted");
        return Error::success();
    }
    Error notifyFailed(MaterializationResponsibility &mr) override {
        check(&mr.getTargetJITDylib() == owner && ++failed == denied, "failure");
        return Error::success();
    }
    Error notifyRemovingResources(JITDylib &jd, ResourceKey key) override {
        // End-session cleanup may remove additional, empty default trackers.
        if (owner)
            check(owner == &jd && key == expected && ++removed == destroyed, "wrong removal");
        return Error::success();
    }
    void notifyTransferringResources(JITDylib &, ResourceKey, ResourceKey) override {
        check(false, "transfer");
    }
};

// Graph addresses are synthetic labels. No delegate, executor memory,
// permission changes, finalization actions or callable entry are available.
struct DataOnly final : JITLinkMemoryManager {
    TrialState &state;
    explicit DataOnly(TrialState &state) : state(state) {}

    struct Pending final : InFlightAlloc {
        TrialState &state;
        LinkGraph &graph;
        const Prediction &want;
        alignas(16) char bytes[17] = {};
        alignas(16) char data[8] = {};

        Pending(TrialState &state, LinkGraph &graph, const Prediction &want)
            : state(state), graph(graph), want(want) {}
        ~Pending() override { ++state.destroyed; }

        void abandon(OnAbandonedFunction) override { check(false, "abandon"); }

        void finalize(OnFinalizedFunction done) override {
            observe(bytes);
            observe(data);
            auto p = identify(graph);
            auto &text = p.entry->getBlock();
            auto &pool = p.constant[0]->getBlock();
            check(closed(graph, p) && graph.allocActions().empty(), "open graph");
            check(text.getContent().data() == bytes && pool.getContent().data() == data,
                  "working buffers");
            auto matches = [&](StringRef owner, uint64_t entry, uint64_t constants) {
                return bound(want, owner, entry, constants, {bytes, sizeof(bytes)},
                             {data, sizeof(data)});
            };
            auto entry = p.entry->getAddress().getValue();
            auto base = pool.getAddress().getValue();
            auto name = graph.getName();
            check(matches(name, entry, base), "post-fixup binding");
            check(!matches("other", entry, base) && !matches(name, entry + 4, base) &&
                  !matches(name, entry, base + 4), "stale layout");
            // Change only these working bytes, restore them and recheck.
            bytes[4] ^= 1;
            check(!matches(name, entry, base), "bad displacement accepted");
            bytes[4] ^= 1;
            data[0] ^= 1;
            check(!matches(name, entry, base), "bad constant accepted");
            data[0] ^= 1;
            check(matches(name, entry, base), "restoration");
            check(state.loaded == state.starts && ++state.denied == state.starts, "ordering");
            outs() << name << " process " << toHex(StringRef(bytes, sizeof(bytes)))
                   << " before refusal\n";
            // This callback may destroy the allocation and graph. No further access.
            done(make_error<StringError>("F03 no finalization " + name,
                                          inconvertibleErrorCode()));
        }
    };

    void allocate(const JITLinkDylib *jd, LinkGraph &graph, OnAllocatedFunction done) override {
        check(jd == state.owner && state.starts < 2 && state.starts == state.destroyed,
              "allocation owner");
        const auto &want = predictions[state.starts++];
        check(graph.getName() == want.name && graph.allocActions().empty(), "input");
        auto p = identify(graph);
        check(closed(graph, p), "pre-fixup edges");
        BasicLayout layout(graph);
        auto token = std::make_unique<Pending>(state, graph, want);
        observe(token->bytes);
        observe(token->data);
        bool code = false, data = false;
        for (auto &[group, segment] : layout.segments()) {
            check(!segment.ZeroFillSize && segment.Alignment.value() <= 16, "segment");
            if (group == AllocGroup(MemProt::Read | MemProt::Exec)) {
                check(!code && segment.ContentSize == sizeof(token->bytes), "code");
                segment.WorkingMem = token->bytes;
                segment.Addr = ExecutorAddr(want.entry);
                code = true;
            } else {
                check(!data && group == AllocGroup(MemProt::Read) &&
                      segment.ContentSize == sizeof(token->data), "data");
                segment.WorkingMem = token->data;
                segment.Addr = ExecutorAddr(want.pool);
                data = true;
            }
        }
        check(code && data, "segments");
        ExitOnError checked;
        checked(layout.apply());
        done(std::move(token));
    }

    void deallocate(std::vector<FinalizedAlloc> allocations, OnDeallocatedFunction done) override {
        check(allocations.empty(), "finalized allocation");
        done(Error::success());
    }
};

void missing(ExecutionSession &session, JITDylib &jd) {
    auto absent = session.lookup({&jd}, "process");
    check(!absent, "unexpected success after removal");
    handleAllErrors(absent.takeError(), [](const SymbolsNotFound &error) {
        auto &names = error.getSymbols();
        check(names.size() == 1 && *names.front() == "process", "wrong missing symbol");
    });
}
} // namespace

void refuseFinalization(llvm::StringRef first, llvm::StringRef second) {
    int flags = personality(0xffffffffUL);
    check(flags >= 0 && !(flags & READ_IMPLIES_EXEC), "implicit execution");
    check(covers(4, 12, "rw-p", 4, 8) && !covers(4, 12, "rw-p", 5, 8) &&
          !covers(4, 12, "rwxp", 4, 8) && !covers(4, 12, "rw-s", 4, 8), "map controls");
    auto state = std::make_shared<TrialState>();
    DataOnly manager(*state);
    std::vector<std::string> errors;
    ExecutionSession session(std::make_unique<UnsupportedExecutorProcessControl>(
        nullptr, nullptr, "x86_64-unknown-linux-gnu"));
    session.setErrorReporter([&](Error error) { errors.push_back(toString(std::move(error))); });
    ObjectLinkingLayer objects(session, manager);
    objects.addPlugin(state);
    ExitOnError checked;
    JITDylib *dylibs[] = {&session.createBareJITDylib("g1"), &session.createBareJITDylib("g2")};
    ResourceTrackerSP trackers[] = {dylibs[0]->createResourceTracker(),
                                    dylibs[1]->createResourceTracker()};
    checked(objects.add(trackers[0], MemoryBuffer::getMemBufferCopy(first, "g1")));
    checked(objects.add(trackers[1], MemoryBuffer::getMemBufferCopy(second, "g2")));
    check(state->starts == 0 && errors.empty(), "early request");
    for (unsigned i = 0; i < 2; ++i) {
        auto &jd = *dylibs[i];
        const std::string generation = i == 0 ? "g1" : "g2";
        // The tracker stays live through this one synchronous lookup and removal.
        state->owner = &jd;
        checked(trackers[i]->withResourceKeyDo([&](ResourceKey key) { state->expected = key; }));
        auto result = session.lookup({&jd}, "process");
        check(!result, "entry returned");
        handleAllErrors(result.takeError(), [&](const FailedToMaterialize &failure) {
            const auto &map = failure.getSymbols();
            check(map.size() == 1 && map.count(&jd) && map.at(&jd).size() == 1 &&
                   map.at(&jd).count(session.intern("process")), "wrong failed symbol");
        });
        check(state->starts == i + 1 && state->failed == i + 1 && state->destroyed == i + 1 &&
              errors.size() == i + 1 && errors.back() == "F03 no finalization " + generation,
              "failure and destruction");
        checked(trackers[i]->remove());
        check(trackers[i]->isDefunct() && state->removed == i + 1, "tracker still active");
        state->owner = nullptr;
        state->expected = 0;
        missing(session, jd);
        outs() << generation << " denied, destroyed, removed, absent\n";
    }
    checked(session.endSession());
    check(state->starts == 2 && errors.size() == 2, "retry or late error");
    outs() << "F03 finalization refusals passed\n";
}
