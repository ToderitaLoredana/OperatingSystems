# Lab 17 - Threads Share Memory and Race

## Part 1 observations

Thread 2 can print a non-zero value at startup because both threads refer to the same global `counter` in the process address space. The value written by thread 1 is therefore immediately visible to thread 2; threads have separate stacks and register state, but share the process's global memory.

The final counter is usually below 2,000,000 and changes between runs because `counter++` is a read-modify-write operation rather than one indivisible action: a thread (1) reads the old value, (2) adds one, and (3) writes the result. If two threads read the same old value before either writes, both calculate and store the same next value, so one increment is lost. The scheduler interleaves these steps differently on each run.

## Part 2 observation

With four threads, there are more overlapping read-modify-write operations and the number of lost updates generally increases. A mutex around `counter++` would provide mutual exclusion, allowing only one thread at a time to perform the complete read-add-write sequence.
