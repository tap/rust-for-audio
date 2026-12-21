// Closed-world checks for three trusted, pinned compiler outputs only.
#include <llvm/ADT/StringExtras.h>
#include <llvm/Object/ELF.h>
#include <llvm/Support/SHA256.h>

#include <cstdlib>
#include <string>

namespace {
using namespace llvm;

void check(bool ok, StringRef reason) {
    if (!ok) {
        errs() << "object mismatch: " << reason << "\n";
        std::exit(1);
    }
}

enum class Result { matched, external, stale, operations, digest };

Result inspect(StringRef bytes, bool gainFirst) {
    ExitOnError get;
    auto elf = get(object::ELF64LEFile::create(bytes));
    const auto &h = elf.getHeader();
    check(h.checkMagic() && h.getFileClass() == ELF::ELFCLASS64 && elf.isLE() &&
          h.e_ident[ELF::EI_OSABI] == ELF::ELFOSABI_NONE && h.e_machine == ELF::EM_X86_64 &&
          h.e_type == ELF::ET_REL && !h.e_phnum && !h.e_entry, "ELF ABI");

    // The exact section indices belong to this LLVM build and fixture.
    auto sections = get(elf.sections());
    check(sections.size() == 7 || sections.size() == 8, "section count");
    const auto &text = sections[2], &rela = sections[3], &table = sections.back();
    check(get(elf.getSectionName(text)) == ".text" && text.sh_type == ELF::SHT_PROGBITS &&
          text.sh_flags == (ELF::SHF_ALLOC | ELF::SHF_EXECINSTR), "text");
    check(table.sh_type == ELF::SHT_SYMTAB && table.sh_link == 1 &&
          sections[1].sh_type == ELF::SHT_STRTAB, "symbol table");
    check(rela.sh_type == ELF::SHT_RELA && rela.sh_info == 2 &&
          rela.sh_link == sections.size() - 1, "relocation associations");
    auto names = get(elf.getStringTableForSymtab(table));
    auto symbols = get(elf.symbols(&table));
    auto refs = get(elf.relas(rela));
    check(symbols.size() == 4 || symbols.size() == 5, "symbol count");
    check(symbols[0].isUndefined() && !symbols[0].st_name &&
          symbols[1].getType() == ELF::STT_FILE && symbols[1].isAbsolute() &&
          !symbols[1].isExternal(), "null and file symbols");
    auto origin = get(symbols[1].getName(names));
    const auto &entry = symbols[symbols.size() == 5 ? 4 : 2];
    check(get(entry.getName(names)) == "process" && entry.getBinding() == ELF::STB_GLOBAL &&
          entry.getType() == ELF::STT_FUNC && entry.getVisibility() == ELF::STV_DEFAULT &&
          entry.st_shndx == 2 && !entry.st_value && entry.st_size == text.sh_size, "process");

    if (symbols.back().isUndefined()) {
        check(symbols.size() == 4 && symbols.back().getBinding() == ELF::STB_GLOBAL &&
              get(symbols.back().getName(names)) == "_Z7ambientf", "forbidden helper");
        check(refs.size() == 1 && refs[0].getType(false) == ELF::R_X86_64_PLT32 &&
              refs[0].getSymbol(false) == 3 && refs[0].r_offset == 1 &&
              refs[0].r_addend == -4 && text.sh_size == 5, "external relocation");
        return Result::external;
    }

    check(symbols.size() == 5 && sections.size() == 8 && refs.size() == 2, "local counts");
    const auto &pool = sections[4];
    check(get(elf.getSectionName(pool)) == ".rodata.cst4" && pool.sh_size == 8 &&
          pool.sh_flags == (ELF::SHF_ALLOC | ELF::SHF_MERGE) && pool.sh_entsize == 4,
          "constant pool");
    for (unsigned i = 0; i != 2; ++i) {
        const auto &constant = symbols[2 + i];
        check(!constant.isExternal() && constant.st_shndx == 4 &&
              constant.st_value == 4 * i, "local constant");
        check(refs[i].getType(false) == ELF::R_X86_64_PC32 && refs[i].r_addend == -4 &&
              refs[i].getSymbol(false) == 2 + i && refs[i].r_offset == 4 + 8 * i,
              "constant relocation");
    }
    if (origin != (gainFirst ? "g1.cpp" : "g2.cpp")) return Result::stale;
    // Legacy scalar SSE on xmm0 with two RIP-relative operands, then ret.
    auto code = gainFirst ? "F30F590500000000F30F580500000000C3"
                          : "F30F580500000000F30F590500000000C3";
    auto constants = gainFirst ? "0000003F0000003E" : "0000003E0000003F";
    if (toHex(get(elf.getSectionContents(text))) != code ||
        toHex(get(elf.getSectionContents(pool))) != constants)
        return Result::operations;
    auto expected = gainFirst ? "654882ce70df956aa3535802a904847ab81ac0c19eaa4c482189ff6404afc6cc"
                              : "f93261d2bc8a7fc9f2b373cb06a7b8e520c663da25cf7e36e899efc5b31b48bc";
    return toHex(SHA256::hash(arrayRefFromStringRef(bytes)), true) == expected
        ? Result::matched : Result::digest;
}
} // namespace

void inspectObjects(llvm::StringRef first, llvm::StringRef second, llvm::StringRef helper) {
    check(inspect(first, true) == Result::matched && inspect(second, false) == Result::matched,
          "generation objects");
    check(inspect(helper, true) == Result::external, "external accepted");
    check(inspect(first, false) == Result::stale && inspect(second, true) == Result::stale,
          "swapped identity");
    std::string relabelled = second.str();
    auto pos = relabelled.find("g2.cpp");
    check(pos != std::string::npos, "generation marker");
    relabelled[pos + 1] = '1';
    check(inspect(relabelled, true) == Result::operations, "relabelled generation");
    // A change outside all inspected fields must still fail the object pin.
    std::string changed = first.str();
    changed[llvm::ELF::EI_PAD] ^= 1;
    check(inspect(changed, true) == Result::digest, "unchecked object padding");
    llvm::outs() << "F03 object checks passed\n";
}
