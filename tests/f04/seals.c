// One disposable Linux process. Only non-executable data mappings.
#define _GNU_SOURCE
#include <errno.h>
#include <fcntl.h>
#include <linux/memfd.h>
#include <stdio.h>
#include <stdlib.h>
#include <sys/mman.h>
#include <sys/personality.h>
#include <sys/stat.h>
#include <unistd.h>

enum { SIZE = 4096 };

static void require(int ok, const char *operation) {
    if (!ok) {
        fprintf(stderr, "F04 seal check failed: %s\n", operation);
        exit(EXIT_FAILURE);
    }
}

static int seals(int fd) {
    int result = fcntl(fd, F_GET_SEALS);
    require(result >= 0, "query seals");
    return result;
}

static void reject_writes(int fd) {
    require(pwrite(fd, "x", 1, 0) == -1 && errno == EPERM, "pwrite");
    require(mmap(NULL, SIZE, PROT_READ | PROT_WRITE, MAP_SHARED, fd, 0) == MAP_FAILED
            && errno == EPERM, "new shared writer");
}

int main(void) {
    int personality_flags = personality(0xffffffffUL);
    require(personality_flags >= 0 && !(personality_flags & READ_IMPLIES_EXEC),
            "implicit execution");
    require(sysconf(_SC_PAGESIZE) == SIZE, "page size");

    int fd = memfd_create("f04-data", MFD_CLOEXEC | MFD_ALLOW_SEALING | MFD_NOEXEC_SEAL);
    require(fd >= 0 && ftruncate(fd, SIZE) == 0, "create data page");
    struct stat info;
    require(fstat(fd, &info) == 0 && !(info.st_mode & 0111)
            && (seals(fd) & F_SEAL_EXEC), "non-executable file mode");
    int second = fcntl(fd, F_DUPFD_CLOEXEC, 0);
    require(second >= 0 && pwrite(fd, "a", 1, 0) == 1, "duplicate and prime");

    // Close the original view and descriptor, leaving a second shared writer.
    volatile unsigned char *first = mmap(NULL, SIZE, PROT_READ | PROT_WRITE, MAP_SHARED, fd, 0);
    volatile unsigned char *alias = mmap(NULL, SIZE, PROT_READ | PROT_WRITE, MAP_SHARED, second, 0);
    require(first != MAP_FAILED && alias != MAP_FAILED && first != alias, "two writers");
    first[0] = 'b';
    require(alias[0] == 'b' && munmap((void *)first, SIZE) == 0 && close(fd) == 0,
            "retire original");

    // Blocking new writers alone leaves the old writer effective.
    require(fcntl(second, F_ADD_SEALS, F_SEAL_FUTURE_WRITE) == 0, "future writes");
    reject_writes(second);
    const volatile unsigned char *reader = mmap(NULL, SIZE, PROT_READ, MAP_SHARED, second, 0);
    require(reader != MAP_FAILED && reader[0] == 'b', "read-only view");
    alias[0] = 'c';
    require(reader[0] == 'c', "existing writer remains effective");
    require(fcntl(second, F_ADD_SEALS, F_SEAL_WRITE) == -1 && errno == EBUSY,
            "live alias must block sealing");
    require(!(seals(second) & F_SEAL_WRITE), "failed seal changed state");
    require(munmap((void *)alias, SIZE) == 0, "remove last writer");

    int final = F_SEAL_WRITE | F_SEAL_GROW | F_SEAL_SHRINK | F_SEAL_SEAL;
    int status = fcntl(second, F_ADD_SEALS, final);
    if (status == -1) {
        require(errno == EBUSY, "unexpected seal error");
        require(0, "writer still busy");
    }
    require(status == 0, "seal return value");
    const int required = F_SEAL_WRITE | F_SEAL_GROW | F_SEAL_SHRINK | F_SEAL_SEAL
                         | F_SEAL_EXEC | F_SEAL_FUTURE_WRITE;
    require((seals(second) & required) == required, "verify all final seals");
    reject_writes(second);
    require(ftruncate(second, SIZE * 2) == -1 && errno == EPERM, "grow");
    require(ftruncate(second, 0) == -1 && errno == EPERM, "shrink");
    require(mprotect((void *)reader, SIZE, PROT_READ | PROT_WRITE) == -1 && errno == EACCES,
            "reopen mapped view for writing");

    // Closing a descriptor does not retire the outstanding view.
    require(close(second) == 0 && reader[0] == 'c', "reader outlives descriptors");
    require(munmap((void *)reader, SIZE) == 0, "release last view");
    puts("F04 data only: live writer detected, final seals verified, reader released");
    return 0;
}
