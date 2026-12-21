#!/bin/bash
# Local replay only. Trace one disposable Linux process, never an existing PID.
set -euo pipefail
if [[ $# != 0 || -v CI ]]; then
    echo 'Local replay only: bash tests/f04/denial.sh' >&2
    exit 2
fi
umask 077
here=$(dirname "$(realpath "$0")")
work=$(mktemp -d /tmp/f04.XXXXXXXX)
trap 'rm -rf -- "$work"' EXIT
cd "$work"
env -i PATH=/usr/bin:/bin TMPDIR="$work" gcc -std=c17 -O2 -Wall -Wextra -Werror \
    -Wl,-z,now -o denial "$here/denial.c"
sha256sum "$here/denial.c" "$here/denial.sh" denial
env -i /usr/bin/strace -s 100 -qq -o trace \
    -e trace=mmap,mprotect,pkey_mprotect,prctl,write,mincore,munmap,execve ./denial

# Bind each operation to the same data page. Reject extra trace events in
# this window, including a different mapping or another protection request.
check_trace() {
    awk '
    /F04 begin/ { started++ }
    !started { next }
    {
        gsub(/ +/, " ")
        event[++n] = $0
    }
    END {
        if (started != 1 || n != 10 ||
            event[1] != "write(1, \"F04 begin\\n\", 10) = 10" ||
            event[2] !~ /^mmap\(NULL, 4096, PROT_READ\|PROT_WRITE, MAP_PRIVATE\|MAP_ANONYMOUS, -1, 0\) = 0x[0-9a-f]+$/)
            exit 1
        split(event[2], parts, " = ")
        page = parts[2] ", 4096"
        call = "mprotect(" page ", PROT_READ"
        denied = ") = -1 EACCES (Permission denied)"
        if (event[3] != call ") = 0" ||
            event[4] != "prctl(PR_SET_NO_NEW_PRIVS, 1, 0, 0, 0) = 0" ||
            event[5] !~ /^prctl\(PR_SET_SECCOMP, SECCOMP_MODE_FILTER, \{len=4, filter=0x[0-9a-f]+\}\) = 0$/ ||
            event[6] != call denied ||
            event[7] != call "|PROT_EXEC" denied ||
            event[8] != "munmap(" page ") = 0" ||
            event[9] !~ ("^mincore\\(" page ", 0x[0-9a-f]+\\) = -1 ENOMEM \\(Cannot allocate memory\\)$") ||
            event[10] != "write(1, \"F04 denied and unmapped, native excluded\\n\", 41) = 41")
            exit 1
    }' "$1"
}
check_trace trace
# Change only the page identity, keeping a well-formed aligned address.
other=0x10000
if grep -Fq 'mprotect(0x10000, 4096, PROT_READ|PROT_EXEC)' trace; then
    other=0x20000
fi
for edit in '/PROT_EXEC/d' '/PROT_EXEC/s/EACCES/EPERM/' '/^munmap/d' \
            "/PROT_EXEC/s/0x[0-9a-f]+/$other/"; do
    sed -E "$edit" trace > altered
    if check_trace altered; then
        echo "Accepted altered trace: $edit" >&2
        exit 1
    fi
done
echo 'F04 trace verified, four altered records rejected'
