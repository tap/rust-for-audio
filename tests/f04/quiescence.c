// Linux controller rehearsal. Readers touch sealed data only. No callback.
#define _GNU_SOURCE
#include <errno.h>
#include <fcntl.h>
#include <linux/memfd.h>
#include <pthread.h>
#include <semaphore.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <sys/mman.h>
#include <sys/personality.h>
#include <sys/stat.h>
#include <unistd.h>

enum { SIZE = 4096 };
enum phase { READY, HELD, RETIRED, JOINED, DESTROYED, FINALIZED, UNBOUND, UNMAPPED };

struct state {
    sem_t entered, resume;
    const volatile unsigned char *view;
    unsigned first, last;
};

// Only the controller touches owner records. A state belongs to exactly
// one reader from successful creation until the controller joins it.
struct owner {
    unsigned id;
    int fd;
    struct stat file;
    void *page;
    struct state *state;
    pthread_t thread;
    enum phase phase;
    unsigned receipt;
};

static void require(int ok, const char *reason) {
    if (!ok) {
        dprintf(STDERR_FILENO, "quiescence failed: %s\n", reason);
        _Exit(1);
    }
}

static void prepare(struct owner *o, unsigned char id) {
    o->id = id;
    o->fd = memfd_create("data", MFD_NOEXEC_SEAL | MFD_ALLOW_SEALING | MFD_CLOEXEC);
    require(o->fd >= 0 && ftruncate(o->fd, SIZE) == 0, "create");
    require(pwrite(o->fd, &id, 1, 0) == 1, "write");
    int flags = F_SEAL_WRITE | F_SEAL_SHRINK | F_SEAL_GROW | F_SEAL_SEAL;
    require(fcntl(o->fd, F_ADD_SEALS, flags) == 0, "seal");
    require(fcntl(o->fd, F_GET_SEALS) == (flags | F_SEAL_EXEC), "read seals");
    require(fstat(o->fd, &o->file) == 0, "file identity");
    o->page = mmap(NULL, SIZE, PROT_READ, MAP_SHARED, o->fd, 0);
    require(o->page != MAP_FAILED && o->page != NULL, "map");
    o->state = calloc(1, sizeof *o->state);
    require(o->state && sem_init(&o->state->entered, 0, 0) == 0 &&
            sem_init(&o->state->resume, 0, 0) == 0, "state");
    o->state->view = o->page;
}

static int same_file(const struct stat *a, const struct stat *b) {
    return a->st_dev == b->st_dev && a->st_ino == b->st_ino;
}

static void *read_twice(void *arg) {
    struct state *s = arg;
    s->first = s->view[0];
    require(sem_post(&s->entered) == 0 && sem_wait(&s->resume) == 0, "reader");
    s->last = s->view[0];
    return s;
}

static int enter(struct owner *selected) {
    if (!selected || selected->phase != READY)
        return 0;
    require(pthread_create(&selected->thread, NULL, read_twice, selected->state) == 0,
            "start");
    require(sem_wait(&selected->state->entered) == 0, "first access");
    selected->phase = HELD;
    return 1;
}

static void retire(struct owner **selected, struct owner *next) {
    require(*selected && (*selected)->phase == HELD, "retire");
    (*selected)->phase = RETIRED;
    *selected = next;
}

// The only route to JOINED is a successful join of this owner's reader.
// A wrong request returns before touching reader state or changing any resource.
static int advance(struct owner *o, unsigned requested, enum phase step) {
    if (requested != o->id || o->phase < RETIRED || step != o->phase + 1)
        return 0;

    switch (step) {
    case JOINED: {
        void *result;
        require(sem_post(&o->state->resume) == 0, "resume");
        require(pthread_join(o->thread, &result) == 0 && result == o->state, "join");
        require(o->state->first == requested && o->state->last == requested, "reader bytes");
        break;
    }
    case DESTROYED:
        require(sem_destroy(&o->state->entered) == 0 &&
                sem_destroy(&o->state->resume) == 0, "semaphores");
        free(o->state);
        o->state = NULL;
        break;
    case FINALIZED:
        require(!o->state, "state retained");
        o->receipt = *(const volatile unsigned char *)o->page;
        require(o->receipt == requested, "final read");
        break;
    case UNBOUND: {
        struct stat current;
        require(fstat(o->fd, &current) == 0 && same_file(&o->file, &current), "wrong file");
        require(o->receipt == requested && close(o->fd) == 0, "close");
        o->fd = -1;
        break;
    }
    case UNMAPPED: {
        unsigned char vec;
        uintptr_t address = (uintptr_t)o->page;
        require(o->fd == -1 && munmap(o->page, SIZE) == 0, "unmap");
        o->page = NULL;
        require(mincore((void *)address, SIZE, &vec) == -1 && errno == ENOMEM, "still mapped");
        break;
    }
    default:
        return 0;
    }
    o->phase = step;
    return 1;
}

static void drain(struct owner *o, unsigned id) {
    require(advance(o, id, JOINED), "join order");
    require(!advance(o, id, JOINED), "second join");
    require(!advance(o, id, FINALIZED), "skipped destruction");
    require(advance(o, id, DESTROYED), "destroy order");
    require(!advance(o, id, UNBOUND), "skipped finalizer");
    require(advance(o, id, FINALIZED), "finalize order");
    require(!advance(o, id, UNMAPPED), "skipped close");
    require(advance(o, id, UNBOUND), "unbind order");
    require(advance(o, id, UNMAPPED), "unmap order");
    require(!advance(o, id, UNMAPPED), "second removal");
    printf("released %u\n", o->receipt);
}

int main(void) {
    int flags = personality(0xffffffffUL);
    require(flags >= 0 && !(flags & READ_IMPLIES_EXEC) && sysconf(_SC_PAGESIZE) == SIZE,
            "platform");
    struct owner a = {0}, b = {0};
    prepare(&a, 17);
    prepare(&b, 29);
    require(a.id != b.id && !same_file(&a.file, &b.file), "duplicate identity");
    struct owner *selected = &a;
    require(enter(selected) && !enter(selected), "one reader");
    require(!advance(&a, 17, JOINED), "active join");
    retire(&selected, &b);
    require(!enter(&a) && enter(selected), "replacement");
    require(!advance(&a, 17, DESTROYED), "A still reading");
    require(!advance(&b, 29, JOINED), "B active");
    retire(&selected, NULL);
    require(!enter(selected) && !enter(&b), "stopped");
    require(!advance(&a, 29, JOINED) && !advance(&b, 17, JOINED), "wrong generation");
    drain(&b, 29);
    require(!advance(&a, 17, DESTROYED), "B cannot release A");
    drain(&a, 17);
    puts("F04 stop complete");
    return 0;
}
