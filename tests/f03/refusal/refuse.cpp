// Deny every JITLink allocation. This fixture has no path to a callable entry.
#include <llvm/ExecutionEngine/Orc/ExecutorProcessControl.h>
#include <llvm/ExecutionEngine/Orc/ObjectLinkingLayer.h>
#include <llvm/ADT/StringExtras.h>
#include <cstdlib>

namespace {
using namespace llvm;
using namespace llvm::orc;

void demand(bool ok, StringRef reason) {
    if (!ok) {
        errs() << "F03 refusal mismatch: " << reason << "\n";
        std::exit(1);
    }
}

// UnsupportedExecutorProcessControl uses an in-place dispatcher here.
// No shared state may be used with a concurrent dispatcher.
struct RefuseAll final : jitlink::JITLinkMemoryManager {
    const jitlink::JITLinkDylib *owner = nullptr;
    unsigned requests = 0;
    std::string name, body;

    void allocate(const jitlink::JITLinkDylib *jd, jitlink::LinkGraph &graph,
                  OnAllocatedFunction done) override {
        ++requests;
        owner = jd;
        name = graph.getName();
        demand(graph.external_symbols().empty(), "external reference");
        body.clear();
        for (const auto *symbol : graph.defined_symbols()) {
            if (symbol->hasName() && symbol->getName() == "process") {
                demand(body.empty() && symbol->isCallable() && symbol->getSize() == 17,
                       "entry shape");
                auto bytes = symbol->getSymbolContent();
                body = toHex(StringRef(bytes.data(), bytes.size()));
            }
        }
        // There is no allocation, in-flight token, finalizer or delegate.
        done(make_error<StringError>("F03 denied " + name, inconvertibleErrorCode()));
    }

    void deallocate(std::vector<FinalizedAlloc> allocations,
                    OnDeallocatedFunction done) override {
        demand(allocations.empty(), "unexpected allocation");
        done(Error::success());
    }

    bool matches(JITDylib &jd, StringRef generation, StringRef expected) const {
        return owner == &jd && name == generation && body == expected;
    }
};

void missing(ExecutionSession &session, JITDylib &jd) {
    auto absent = session.lookup({&jd}, "process");
    demand(!absent, "unexpected success after removal");
    handleAllErrors(absent.takeError(), [](const SymbolsNotFound &error) {
        auto &names = error.getSymbols();
        demand(names.size() == 1 && *names.front() == "process", "wrong missing symbol");
    });
}
} // namespace

void refuse(llvm::StringRef first, llvm::StringRef second) {
    RefuseAll manager;
    std::vector<std::string> errors;
    ExecutionSession session(std::make_unique<UnsupportedExecutorProcessControl>(
        nullptr, nullptr, "x86_64-unknown-linux-gnu"));
    session.setErrorReporter([&](Error error) { errors.push_back(toString(std::move(error))); });
    ObjectLinkingLayer objects(session, manager);
    ExitOnError checked;
    JITDylib *dylibs[] = {&session.createBareJITDylib("g1"), &session.createBareJITDylib("g2")};
    ResourceTrackerSP trackers[] = {dylibs[0]->createResourceTracker(),
                                    dylibs[1]->createResourceTracker()};
    checked(objects.add(trackers[0], MemoryBuffer::getMemBufferCopy(first, "g1")));
    checked(objects.add(trackers[1], MemoryBuffer::getMemBufferCopy(second, "g2")));
    demand(manager.requests == 0 && errors.empty(), "early request");

    // Repeat the independent instruction-order predictions at allocation time.
    const StringRef code[] = {"F30F590500000000F30F580500000000C3",
                              "F30F580500000000F30F590500000000C3"};
    for (unsigned i = 0; i < 2; ++i) {
        auto &jd = *dylibs[i];
        const std::string generation = i == 0 ? "g1" : "g2";
        auto result = session.lookup({&jd}, "process");
        demand(!result, "entry returned");
        handleAllErrors(result.takeError(), [&](const FailedToMaterialize &failure) {
            const auto &map = failure.getSymbols();
            demand(map.size() == 1 && map.count(&jd) && map.at(&jd).size() == 1 &&
                   map.at(&jd).count(session.intern("process")), "wrong failed symbol");
        });
        demand(manager.requests == i + 1 && errors.size() == i + 1 &&
               errors.back() == "F03 denied " + generation, "refusal reason");
        demand(manager.matches(jd, generation, code[i]), "allocation identity");
        demand(!manager.matches(*dylibs[1 - i], generation, code[i]) &&
               !manager.matches(jd, i == 0 ? "g2" : "g1", code[i]) &&
               !manager.matches(jd, generation, code[1 - i]), "wrong identity accepted");
        checked(trackers[i]->remove());
        demand(trackers[i]->isDefunct(), "tracker still active");
        missing(session, jd);
        outs() << generation << " process refused, removed, absent\n";
    }
    checked(session.endSession());
    demand(manager.requests == 2 && errors.size() == 2, "unexpected retry or late error");
    outs() << "F03 refusal checks passed\n";
}
