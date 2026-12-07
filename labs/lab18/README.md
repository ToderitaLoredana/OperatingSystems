# Lab 18

The installer copies the completed `uthread.c` and `uthread_switch.S` files into an xv6-riscv tree and adds `_uthread` plus its special link rule to the xv6 Makefile.

```sh
python3 apply_lab18.py ~/xv6-riscv
cd ~/xv6-riscv
make clean
make qemu
```

At the xv6 shell, run `uthread`.
