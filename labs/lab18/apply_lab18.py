#!/usr/bin/env python3
"""Install the Lab 18 user-level thread program into an xv6-riscv tree."""

import sys
from pathlib import Path


LAB = Path(__file__).resolve().parent
PROGRAM = "\t$U/_uthread\\\n"
RULE = (
    "\n$U/_uthread: $U/uthread.o $U/uthread_switch.o $(ULIB) $U/user.ld\n"
    "\t$(LD) $(LDFLAGS) -T $U/user.ld -o $U/_uthread "
    "$U/uthread.o $U/uthread_switch.o $(ULIB)\n"
    "\t$(OBJDUMP) -S $U/_uthread > $U/uthread.asm\n"
)


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit(f"usage: {Path(sys.argv[0]).name} PATH_TO_XV6_RISCV")

    root = Path(sys.argv[1]).expanduser().resolve()
    makefile_path = root / "Makefile"
    user_dir = root / "user"
    if not makefile_path.is_file() or not user_dir.is_dir():
        raise SystemExit(f"Not an xv6 tree: {root}")

    makefile = makefile_path.read_text()
    if PROGRAM not in makefile:
        anchor = "\t$U/_zombie\\\n"
        if anchor not in makefile:
            raise SystemExit(f"Cannot find UPROGS anchor {anchor!r}")
        makefile = makefile.replace(anchor, anchor + PROGRAM, 1)
    if "$U/_uthread:" not in makefile:
        makefile = makefile.rstrip() + "\n" + RULE

    templates = {
        user_dir / "uthread.c": LAB / "user/uthread.c",
        user_dir / "uthread_switch.S": LAB / "user/uthread_switch.S",
    }
    for destination, source in templates.items():
        content = source.read_text()
        if destination.exists() and destination.read_text() != content:
            raise SystemExit(f"Refusing to overwrite different file: {destination}")

    makefile_path.write_text(makefile)
    for destination, source in templates.items():
        destination.write_text(source.read_text())
    print(f"Lab 18 installed in {root}")


if __name__ == "__main__":
    main()
