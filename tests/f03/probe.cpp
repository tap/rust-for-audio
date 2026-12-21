// Original, fixed compiler fixtures. No loader, native code generator or call path.
#include <clang/Basic/Version.h>
#include <clang/CodeGen/CodeGenAction.h>
#include <clang/Frontend/CompilerInstance.h>
#include <clang/Frontend/CompilerInvocation.h>
#include <llvm/ExecutionEngine/Orc/ExecutorProcessControl.h>
#include <llvm/ExecutionEngine/Orc/Layer.h>
#include <llvm/ExecutionEngine/Orc/Shared/OrcError.h>
#include <llvm/IR/Instructions.h>
#include <llvm/IR/Verifier.h>
#include <llvm/Passes/PassBuilder.h>
#include <llvm/Support/SHA256.h>
#include <llvm/Support/VirtualFileSystem.h>

#include <cstdlib>
#include <limits>
#include <string>
#include <sys/resource.h>

namespace {
using namespace llvm;
using namespace llvm::orc;

void require(bool ok, StringRef message) {
    if (!ok) {
        errs() << "F03 failure: " << message << "\n";
        std::exit(1);
    }
}

std::string digest(StringRef content) {
    return toHex(SHA256::hash(arrayRefFromStringRef(content)), true);
}

constexpr char header[] = R"cpp(
struct Gain { static float apply(float x) { return x * 0.5f; } };
struct Offset { static float apply(float x) { return x + 0.125f; } };
template<class First, class Second>
float chain(float x) { return Second::apply(First::apply(x)); }
)cpp";

enum class Trial { gainFirst, offsetFirst, missingHeader, malformed, missingEntry, helper };

std::string source(Trial trial) {
    std::string text = "#include \"stage.h\"\n";
    if (trial == Trial::helper)
        text += "extern float ambient(float);\n";
    text += trial == Trial::missingEntry ? "extern \"C\" float other" : "extern \"C\" float process";
    text += "(float x) { return ";
    switch (trial) {
    case Trial::malformed: return text + "); }\n";
    case Trial::helper: return text + "ambient(x); }\n";
    case Trial::offsetFirst: return text + "chain<Offset, Gain>(x); }\n";
    default: return text + "chain<Gain, Offset>(x); }\n";
    }
}

struct Diagnostics final : clang::DiagnosticConsumer {
    std::string error;
    unsigned id = 0, line = 0;
    void HandleDiagnostic(clang::DiagnosticsEngine::Level level,
                          const clang::Diagnostic &info) override {
        clang::DiagnosticConsumer::HandleDiagnostic(level, info);
        if (level < clang::DiagnosticsEngine::Error) return;
        SmallString<128> text;
        info.FormatDiagnostic(text);
        id = info.getID();
        if (info.hasSourceManager() && info.getLocation().isValid())
            line = info.getSourceManager().getSpellingLineNumber(info.getLocation());
        error += text.str().str();
        errs() << "diagnostic " << info.getID() << " " << text << "\n";
    }
};

constexpr char triple[] = "x86_64-unknown-linux-gnu";

// Test-only requests for trailing spaces. Check lengths before expanding them.
struct Padding {
    size_t source = 0, header = 0;
};

enum class Limit { ok, overflow, source, header, total };

Limit checkBytes(size_t code, size_t include, Padding extra) {
    constexpr auto max = std::numeric_limits<size_t>::max();
    if (extra.source > max - code || extra.header > max - include)
        return Limit::overflow;
    code += extra.source;
    include += extra.header;
    if (include > max - code) return Limit::overflow;
    if (code > 128) return Limit::source;
    if (include > 256) return Limit::header;
    if (code + include > 368) return Limit::total;
    return Limit::ok;
}

struct FileSizes {
    size_t source, header;
};

unsigned frontendStarts = 0;

std::unique_ptr<Module> compile(Trial trial, const std::string &path, LLVMContext &context,
                                Padding extra = {}, Limit expectedLimit = Limit::ok,
                                const FileSizes *expectedSizes = nullptr) {
    auto code = source(trial);
    const bool withHeader = trial != Trial::missingHeader;
    require(withHeader || !extra.header, "padding absent header");
    const auto limit = checkBytes(code.size(), withHeader ? sizeof(header) - 1 : 0, extra);
    require(limit == expectedLimit, "unexpected source budget result");
    if (limit != Limit::ok) return nullptr;

    code.append(extra.source, ' ');
    outs() << path << " source=" << digest(code) << "\n";
    auto fs = makeIntrusiveRefCnt<vfs::InMemoryFileSystem>();
    require(fs->addFile(path, 0, MemoryBuffer::getMemBufferCopy(code, path)), "source");
    if (withHeader) {
        std::string contents(header);
        contents.append(extra.header, ' ');
        require(fs->addFile("/fixture/stage.h", 0, MemoryBuffer::getMemBufferCopy(contents)), "header");
    }

    // Whitespace does not affect IR. Check what Clang will actually read.
    if (expectedSizes) {
        auto unit = fs->getBufferForFile(path);
        auto stage = fs->getBufferForFile("/fixture/stage.h");
        require(unit && (*unit)->getBufferSize() == expectedSizes->source, "source buffer length");
        require(stage && (*stage)->getBufferSize() == expectedSizes->header, "header buffer length");
    }

    Diagnostics diagnostics;
    ++frontendStarts;
    clang::CompilerInstance compiler;
    compiler.createDiagnostics(&diagnostics, false);
    const char *args[] = {
        "-triple", triple, "-target-cpu", "x86-64", "-x", "c++", "-std=c++17",
        "-ffreestanding", "-undef", "-nobuiltininc", "-nostdsysteminc", "-nostdinc++",
        "-ffp-contract=off", "-O1", "-disable-llvm-passes", "-emit-llvm-only", path.c_str()
    };
    require(clang::CompilerInvocation::CreateFromArgs(compiler.getInvocation(), args,
                                                      compiler.getDiagnostics()), "cc1 options");
    compiler.createFileManager(fs);
    compiler.createSourceManager(compiler.getFileManager());
    clang::EmitLLVMOnlyAction action(&context);
    const bool ok = compiler.ExecuteAction(action);
    auto module = action.takeModule();
    if (trial == Trial::malformed || trial == Trial::missingHeader) {
        const auto expected = trial == Trial::malformed
            ? "expected expression"
            : "'stage.h' file not found";
        const bool syntax = trial == Trial::malformed;
        require(!ok && !module && diagnostics.getNumErrors() == 1 && diagnostics.error == expected
                && diagnostics.id == (syntax ? 1508u : 1128u) && diagnostics.line == (syntax ? 2u : 1u),
                "unexpected frontend result");
        return nullptr;
    }
    require(ok && module && diagnostics.error.empty(), "frontend");
    require(!verifyModule(*module, &errs()), "IR verifier");
    require(module->getSourceFileName() == path && module->getModuleIdentifier() == path,
            "module identity");
    require(module->getTargetTriple() == triple, "target");
    return module;
}

void optimize(Module &module) {
    LoopAnalysisManager loops;
    FunctionAnalysisManager functions;
    CGSCCAnalysisManager components;
    ModuleAnalysisManager modules;
    PassBuilder passes;
    passes.registerModuleAnalyses(modules);
    passes.registerCGSCCAnalyses(components);
    passes.registerFunctionAnalyses(functions);
    passes.registerLoopAnalyses(loops);
    passes.crossRegisterProxies(loops, functions, components, modules);
    auto pipeline = passes.buildPerModuleDefaultPipeline(OptimizationLevel::O1);
    pipeline.run(module, modules);
    require(!verifyModule(module, &errs()), "optimized IR verifier");
}

std::string fingerprint(Module &module) {
    std::string ir;
    raw_string_ostream stream(ir);
    module.print(stream, nullptr);
    return digest(ir);
}

// This admits only the observed straight-line IR of the two closed fixtures.
enum class Check { accepted, generation, entry, dependency, operations };

Check inspect(Module &module, StringRef requested, bool gainFirst) {
    if (module.getModuleIdentifier() != requested) return Check::generation;
    auto *entry = module.getFunction("process");
    auto *sample = Type::getFloatTy(module.getContext());
    if (!entry || entry->isDeclaration() || !entry->hasExternalLinkage() ||
        entry->getCallingConv() != CallingConv::C ||
        entry->getFunctionType() != FunctionType::get(sample, {sample}, false))
        return Check::entry;
    if (module.size() != 1 || !module.global_empty() || !module.alias_empty() ||
        !module.ifunc_empty() || !module.getModuleInlineAsm().empty())
        return Check::dependency;
    if (entry->size() != 1 || entry->front().size() != 3) return Check::operations;
    auto inst = entry->front().begin();
    Value *input = entry->getArg(0);
    for (bool gain : {gainFirst, !gainFirst}) {
        if (inst->getOpcode() != (gain ? Instruction::FMul : Instruction::FAdd) ||
            inst->getFastMathFlags().any() || inst->getOperand(0) != input ||
            inst->getOperand(1) != ConstantFP::get(sample, gain ? 0.5 : 0.125))
            return Check::operations;
        input = &*inst++;
    }
    auto *ret = dyn_cast<ReturnInst>(&*inst);
    return ret && ret->getReturnValue() == input ? Check::accepted : Check::operations;
}

void testLimits() {
    // The original gain-first fixture has 88 source bytes and 237 header bytes.
    constexpr auto max = std::numeric_limits<size_t>::max();
    const std::string path = "/fixture/boundary.cpp";
    auto check = [&](Padding extra, Limit expected, FileSizes sizes = {}) {
        LLVMContext context;
        const auto before = frontendStarts;
        auto module = compile(Trial::gainFirst, path, context, extra, expected, &sizes);
        if (expected != Limit::ok) {
            require(!module && frontendStarts == before, "rejected input reached Clang");
            return;
        }
        require(module && frontendStarts == before + 1, "expected one boundary compile");
        optimize(*module);
        require(inspect(*module, path, true) == Check::accepted, "boundary operations");
    };
    check({40, 0}, Limit::ok, {128, 237});
    check({41, 0}, Limit::source);
    check({0, 19}, Limit::ok, {88, 256});
    check({0, 20}, Limit::header);
    check({32, 11}, Limit::ok, {120, 248});
    check({32, 12}, Limit::total);
    check({max, 0}, Limit::overflow);
    check({0, max}, Limit::overflow);
    check({max - 88, 0}, Limit::overflow); // addition of header to SIZE_MAX
    outs() << "F03 byte limits passed: 3 compiled, 6 rejected before Clang\n";
}

struct Definition final : IRMaterializationUnit {
    using IRMaterializationUnit::IRMaterializationUnit;
    void materialize(std::unique_ptr<MaterializationResponsibility>) override {
        errs() << "F03 forbidden materialization\n";
        std::abort();
    }
};

std::unique_ptr<Definition> prepare(ExecutionSession &session, Trial trial,
                                    const std::string &path, StringRef stale) {
    auto context = std::make_unique<LLVMContext>();
    auto module = compile(trial, path, *context);
    auto before = fingerprint(*module);
    optimize(*module);
    require(module->getDataLayoutStr() ==
            "e-m:e-p270:32:32-p271:32:32-p272:64:64-i64:64-i128:128-f80:128-n8:16:32:64-S128",
            "unexpected data layout");
    const bool gainFirst = trial == Trial::gainFirst;
    require(inspect(*module, stale, gainFirst) == Check::generation, "stale identity");
    require(inspect(*module, path, !gainFirst) == Check::operations, "wrong order");
    require(inspect(*module, path, gainFirst) == Check::accepted, "entry or operations");
    outs() << path << " pre=" << before << " post=" << fingerprint(*module) << "\n";

    auto definition = std::make_unique<Definition>(
        session, IRSymbolMapper::ManglingOptions{},
        ThreadSafeModule(std::move(module), std::move(context)));
    auto &symbols = definition->getSymbols();
    auto entry = symbols.find(session.intern("process"));
    require(definition->getName() == path && symbols.size() == 1 && entry != symbols.end()
            && entry->second.isExported() && entry->second.isCallable(), "ORC interface");
    return definition;
}
} // namespace

int main() {
    outs() << "F03 begin\n";
    outs().flush();
    outs() << clang::getClangFullVersion() << " header=" << digest(header) << "\n";
    testLimits();
    for (Trial trial : {Trial::missingHeader, Trial::malformed, Trial::missingEntry, Trial::helper}) {
        LLVMContext context;
        auto module = compile(trial, "/fixture/control.cpp", context);
        if (!module) continue;
        optimize(*module);
        auto expected = trial == Trial::missingEntry ? Check::entry : Check::dependency;
        require(inspect(*module, "/fixture/control.cpp", true) == expected, "control");
    }

    ExecutionSession session(std::make_unique<UnsupportedExecutorProcessControl>(
        nullptr, nullptr, triple));
    auto &first = session.createBareJITDylib("g1");
    auto &second = session.createBareJITDylib("g2");
    const std::string a = "/fixture/g1.cpp", b = "/fixture/g2.cpp";
    ExitOnError check;
    check(first.define(prepare(session, Trial::gainFirst, a, b)));
    auto other = prepare(session, Trial::offsetFirst, b, a);
    // The lvalue overload retains our definition when the name collides.
    Error collision = first.define(other);
    require(collision.isA<DuplicateDefinition>() && other, "expected ORC duplicate");
    outs() << toString(std::move(collision)) << "\n";
    check(second.define(std::move(other)));
    outs() << "ORC defined g1:process and g2:process\n";
    check(session.endSession());
    require(frontendStarts == 9, "unexpected frontend count");
    rusage usage{};
    require(getrusage(RUSAGE_SELF, &usage) == 0, "peak RSS");
    outs() << "peak RSS KiB=" << usage.ru_maxrss << "\nF03 definition checks passed\n";
}
