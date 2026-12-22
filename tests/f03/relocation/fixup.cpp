// Two pinned ELF files only. All addresses are labels in a synthetic layout.
// No ORC lookup, memory manager, pointer conversion or entry invocation.
#include <llvm/ADT/StringExtras.h>
#include <llvm/ExecutionEngine/JITLink/ELF_x86_64.h>
#include <llvm/ExecutionEngine/JITLink/x86_64.h>
#include <llvm/Support/Endian.h>
#include <cstdlib>
#include <sys/personality.h>

namespace {
using namespace llvm;
using namespace llvm::jitlink;
using orc::ExecutorAddr;

void check(bool ok, StringRef reason) {
    if (!ok) {
        errs() << "F03 relocation mismatch: " << reason << "\n";
        std::exit(1);
    }
}

struct Prediction {
    StringRef name;
    int64_t entry, pool;
    StringRef code, constants;
};

const Prediction predictions[] = {
    {"g1", 0x10000, 0x11000, "F30F5905F80F0000F30F5805F40F0000C3", "0000003F0000003E"},
    {"g2", 0x22000, 0x20000, "F30F5805F8DFFFFFF30F5905F4DFFFFFC3", "0000003E0000003F"}
};

struct Parts {
    Symbol *entry = nullptr;
    Symbol *constant[2] = {};
};

Parts identify(LinkGraph &graph) {
    Parts p;
    for (auto *s : graph.defined_symbols()) {
        check(s->hasName() && s->getLinkage() == Linkage::Strong, "definition");
        auto name = s->getName();
        if (name == "process") {
            check(!p.entry && s->isCallable() && s->getScope() == Scope::Default &&
                  s->getOffset() == 0 && s->getSize() == 17, "entry");
            p.entry = s;
        } else {
            check((name == ".LCPI0_0" || name == ".LCPI0_1") && !s->isCallable() &&
                  s->getScope() == Scope::Local, "constant");
            unsigned i = name == ".LCPI0_0" ? 0 : 1;
            check(!p.constant[i] && s->getOffset() == 4 * i, "constant offset");
            p.constant[i] = s;
        }
    }
    check(p.entry && p.constant[0] && p.constant[1], "missing definition");
    auto &text = p.entry->getBlock();
    auto &pool = p.constant[0]->getBlock();
    check(text.getSection().getName() == ".text" && !text.isZeroFill() && text.getSize() == 17 &&
          pool.getSection().getName() == ".rodata.cst4" && !pool.isZeroFill() &&
          pool.getSize() == 8 && &pool == &p.constant[1]->getBlock(), "section layout");
    return p;
}

// Pin the entire edge set before giving LLVM a mutable buffer. The only
// absolute symbol is LLVM's unreferenced stand-in for ELF symbol zero.
bool closed(LinkGraph &graph, const Parts &p) {
    if (!graph.external_symbols().empty()) return false;
    unsigned zeros = 0;
    for (auto *s : graph.absolute_symbols()) {
        if (!s->hasName() || s->getName() != "__jitlink_ELF_SYM_UND_0" ||
            s->getAddress().getValue() || s->getScope() != Scope::Local) return false;
        ++zeros;
    }
    unsigned n = 0;
    for (auto *b : graph.blocks()) {
        for (auto &edge : b->edges()) {
            if (b != &p.entry->getBlock() || n >= 2 || edge.getKind() != x86_64::Delta32 ||
                edge.getOffset() != 4 + 8 * n || edge.getAddend() != -4 ||
                &edge.getTarget() != p.constant[n]) return false;
            ++n;
        }
    }
    return zeros == 1 && n == 2;
}

// Independently decode signed RIP-relative operands from the resulting data.
// Use the next instruction address, without querying the relocation edges.
bool bound(const Prediction &want, StringRef owner, uint64_t entry, uint64_t pool,
           StringRef body, StringRef constants) {
    if (owner != want.name || entry != uint64_t(want.entry) || pool != uint64_t(want.pool) ||
        body.size() != 17 || constants.size() != 8) return false;
    for (int i = 0; i != 2; ++i) {
        const char *field = body.data() + 4 + 8 * i;
        auto delta = support::endian::read<int32_t>(field, llvm::endianness::little);
        if (want.entry + 8 * (i + 1) + delta != want.pool + 4 * i) return false;
    }
    return toHex(body) == want.code && toHex(constants) == want.constants;
}

void test(LinkGraph &graph, const Prediction &want, const Prediction &other) {
    auto p = identify(graph);
    check(closed(graph, p), "open graph");
    auto &text = p.entry->getBlock();
    auto &pool = p.constant[0]->getBlock();
    text.setAddress(ExecutorAddr(want.entry));
    pool.setAddress(ExecutorAddr(want.pool));
    auto &first = *text.edges().begin();
    first.setTarget(*p.constant[1]);
    check(!closed(graph, p), "wrong local target accepted");
    first.setTarget(*p.constant[0]);
    first.setAddend(0);
    check(!closed(graph, p), "wrong addend accepted");
    first.setAddend(-4);
    first.setOffset(16);
    check(!closed(graph, p), "overrun accepted");
    first.setOffset(4);
    first.setKind(x86_64::Pointer32);
    check(!closed(graph, p), "wrong relocation accepted");
    first.setKind(x86_64::Delta32);
    check(closed(graph, p), "restore edge");

    // LLVM allocates a copy in the graph's ordinary data allocator.
    auto original = text.getContent();
    auto working = text.getMutableContent(graph);
    check(working.size() == 17 && working.data() != original.data(), "working copy");
    auto matches = [&] {
        auto current = identify(graph);
        auto &code = current.entry->getBlock();
        auto &data = current.constant[0]->getBlock();
        return closed(graph, current) &&
               bound(want, graph.getName(), current.entry->getAddress().getValue(),
                     data.getAddress().getValue(), {code.getContent().data(), code.getSize()},
                     {data.getContent().data(), data.getSize()});
    };
    check(!matches(), "unpatched image accepted");
    ExitOnError get;
    for (const auto &edge : text.edges()) {
        get(x86_64::applyFixup(graph, text, edge, nullptr));
        if (&edge == &first) check(!matches(), "partial image accepted");
    }
    check(matches(), "final image");
    text.setAddress(ExecutorAddr(other.entry));
    check(!matches(), "wrong entry accepted");
    text.setAddress(ExecutorAddr(want.entry));
    pool.setAddress(ExecutorAddr(other.pool));
    check(!matches(), "wrong pool accepted");
    pool.setAddress(ExecutorAddr(want.pool));
    check(matches(), "layout restoration");

    StringRef body(text.getContent().data(), text.getSize());
    StringRef constants(pool.getContent().data(), pool.getSize());
    auto entry = p.entry->getAddress().getValue();
    auto base = pool.getAddress().getValue();
    check(!bound(want, other.name, entry, base, body, constants), "wrong owner accepted");
    for (unsigned pos : {0, 4, 12, 16}) {
        auto wrong = body.str();
        wrong[pos] ^= 1;
        check(!bound(want, graph.getName(), entry, base, wrong, constants),
              "altered code accepted");
    }
    auto changed = constants.str();
    changed[0] ^= 1;
    check(!bound(want, graph.getName(), entry, base, body, changed), "altered pool accepted");
    graph.addExternalSymbol("forbidden", 0, false);
    check(!matches(), "post-fixup import accepted");
    outs() << want.name << " process " << toHex(body) << " local bindings checked\n";
}
} // namespace

void relocate(llvm::StringRef first, llvm::StringRef second) {
    int flags = personality(0xffffffffUL);
    check(flags >= 0 && !(flags & READ_IMPLIES_EXEC), "implicit execution");
    // Both caller-owned object strings outlive the two borrowing graphs.
    ExitOnError get;
    auto g1 = get(createLinkGraphFromELFObject_x86_64(MemoryBufferRef(first, "g1")));
    auto g2 = get(createLinkGraphFromELFObject_x86_64(MemoryBufferRef(second, "g2")));
    test(*g1, predictions[0], predictions[1]);
    test(*g2, predictions[1], predictions[0]);
    outs() << "F03 data-only fixups passed\n";
}
