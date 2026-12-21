// Linux x86-64. Disposable process, anonymous data only, no entry point.
#define _GNU_SOURCE
#include <errno.h>
#include <linux/filter.h>
#include <linux/seccomp.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <sys/personality.h>
#include <sys/prctl.h>
#include <sys/syscall.h>
#include <unistd.h>

#if !defined(__x86_64__) || defined(__ILP32__)
#error This fixture requires the x86-64 Linux LP64 ABI.
#endif

static void require(int condition, const char *reason) {
    if (!condition) {
        fprintf(stderr, "F04 stopped at %s\n", reason);
        exit(EXIT_FAILURE);
    }
}

// Sample the mapping containing the page. This cannot rule out aliases.
static void check_page(uintptr_t page, const char *expected) {
    FILE *maps = fopen("/proc/self/maps", "r");
    require(maps != NULL, "maps");
    char line[4096], perms[5];
    unsigned long start, end;
    int found = 0;
    while (fgets(line, sizeof line, maps)) {
        require(strchr(line, '\n') != NULL &&
                sscanf(line, "%lx-%lx %4s", &start, &end, perms) == 3, "maps record");
        if (start <= page && page < end) {
            require(strcmp(perms, expected) == 0, "page permissions");
            found++;
        }
    }
    require(feof(maps) && !ferror(maps) && found == 1, "mapping count");
    require(fclose(maps) == 0, "close maps");
}

// Add a restriction to this single process. Deny ALL its ordinary mprotect
// requests, including a harmless control. This is a fault injector only.
static void deny_protection_changes(void) {
    struct sock_filter rules[] = {
        BPF_STMT(BPF_LD | BPF_W | BPF_ABS, offsetof(struct seccomp_data, nr)),
        BPF_JUMP(BPF_JMP | BPF_JEQ | BPF_K, SYS_mprotect, 0, 1),
        BPF_STMT(BPF_RET | BPF_K, SECCOMP_RET_ERRNO | EACCES),
        BPF_STMT(BPF_RET | BPF_K, SECCOMP_RET_ALLOW),
    };
    struct sock_fprog filter = { .len = sizeof rules / sizeof rules[0], .filter = rules };
    require(prctl(PR_SET_NO_NEW_PRIVS, 1L, 0L, 0L, 0L) == 0, "no new privileges");
    require(prctl(PR_SET_SECCOMP, SECCOMP_MODE_FILTER, &filter) == 0, "deny filter");
}

int main(void) {
    require(sysconf(_SC_PAGESIZE) == 4096, "page size");
    int flags = personality(0xffffffffUL);  // query only
    require(flags != -1 && !(flags & READ_IMPLIES_EXEC), "read must not imply execute");
    const size_t size = 4096;
    unsigned char resident;
    puts("F04 begin");
    require(fflush(stdout) == 0, "start");
    unsigned char *data = mmap(NULL, size, PROT_READ | PROT_WRITE,
                               MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
    require(data != MAP_FAILED, "allocation");
    uintptr_t page = (uintptr_t)data;
    check_page(page, "rw-p");
    data[0] = 42;
    require(mprotect(data, size, PROT_READ) == 0, "remove write");
    check_page(page, "r--p");
    deny_protection_changes();
    require(mprotect(data, size, PROT_READ) == -1 && errno == EACCES, "denial control");
    require(mprotect(data, size, PROT_READ | PROT_EXEC) == -1 && errno == EACCES,
            "execute denial");
    check_page(page, "r--p");
    require(data[0] == 42, "data");
    require(munmap(data, size) == 0, "cleanup");
    require(mincore((void *)page, size, &resident) == -1 && errno == ENOMEM, "unmapped");
    puts("F04 denied and unmapped, native excluded");
    return 0;
}
