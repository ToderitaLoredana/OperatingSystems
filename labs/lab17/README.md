# Lab 17

`src/fire_two.c` is the two-thread Part 1 baseline. `src/fire.c` is the final four-thread Part 2 program. Compile with optimization disabled so the classroom race remains directly observable.

```sh
gcc -O0 -Wall -Wextra -pthread -o fire_two src/fire_two.c
./fire_two
./fire_two
./fire_two

gcc -O0 -Wall -Wextra -pthread -o fire src/fire.c
./fire
./fire
./fire
```
