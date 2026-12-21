// The trusted runner extracts the original fixed frontend up to testLimits.
#include "frontend.inc"
#include <llvm/IR/LegacyPassManager.h>
#include <llvm/MC/TargetRegistry.h>
#include <llvm/Support/TargetSelect.h>
#include <llvm/Target/TargetMachine.h>

void inspectObjects(llvm::StringRef first, llvm::StringRef second, llvm::StringRef helper);

namespace {
std::string emit(Trial trial, const std::string &path, StringRef expectedIR) {
    LLVMContext context;
    auto module = compile(trial, path, context);
    optimize(*module);
    auto ir = fingerprint(*module);
    // The only allowed rejection specimen is the fixed unresolved helper.
    auto expected = trial == Trial::helper ? Check::dependency : Check::accepted;
    require(inspect(*module, path, trial == Trial::gainFirst) == expected, "IR shape");
    require(ir == expectedIR, "optimized IR identity");

    std::string error;
    auto *target = TargetRegistry::lookupTarget(triple, error);
    require(target != nullptr, error);
    std::unique_ptr<TargetMachine> machine(target->createTargetMachine(
        triple, "x86-64", "", TargetOptions{}, Reloc::PIC_, CodeModel::Small));
    require(machine && machine->createDataLayout() == module->getDataLayout(), "target layout");

    SmallVector<char, 1024> bytes;
    raw_svector_ostream stream(bytes);
    legacy::PassManager passes;
    require(!machine->addPassesToEmitFile(passes, stream, nullptr,
                                          CodeGenFileType::ObjectFile, /*DisableVerify=*/false),
            "unsupported object emission");
    passes.run(*module);
    require(!bytes.empty() && bytes.size() <= 4096, "object size");
    outs() << path << " IR=" << ir << " bytes=" << bytes.size()
           << " object=" << digest(stream.str()) << "\n";
    return stream.str().str();
}
} // namespace

int main() {
    require(!InitializeNativeTarget() && !InitializeNativeTargetAsmPrinter(), "x86 backend");
    auto first = emit(Trial::gainFirst, "/fixture/g1.cpp",
                      "25b7fb3797230d9ceef05cdc91c823579acf145bf73977fa8cbb822e7f6278ee");
    auto second = emit(Trial::offsetFirst, "/fixture/g2.cpp",
                       "dce91398f10ea35231fb7d4b9e146b5e005ce011226525f4fcee4db1106868bb");
    auto helper = emit(Trial::helper, "/fixture/control.cpp",
                       "333e0409d827c4a3d57cf6ba7d9ded81c4363c0a150f3ddb75e671f4169e4de4");
    require(frontendStarts == 3, "frontend count");
    inspectObjects(first, second, helper);
}
