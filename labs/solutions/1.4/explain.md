# Lab 1.4 · the speed-up you obtained, explained

Threads gave no speed-up: about 3.2 to 3.4 s with 1, 2, 4 or 8 threads against 3.2 s serially, and
the busy-cores column stays at 1.0. The job is pure Python, and the global interpreter lock lets
only one thread run Python code at a time, so the threads take turns on one core.

Processes did help: 2 processes 1.7 times faster, 4 processes 2.2 times, 8 processes only 1.8
times (reference laptop, shared with other work; your numbers differ). Each process has its own
interpreter and lock, so the busy cores rise to 3.5 and 5.7. The speed-up stays below the number
of workers because starting the processes, sending the notes to them and the results back costs
time, and because this laptop's cores are not all equally fast. Each extra process adds about
35 to 55 MiB of memory: 114 MiB serially, 252 MiB with 4.

The cheapest night is the serial run on an s1 (about 2.1 minutes for the archive). If the
nightly window were tight I would run 2 processes on an s2 (about 1.3 minutes, a little dearer),
not 4 on an s4, which pays twice the rate for a speed-up of well under two. Parallel work buys
time, not money: the bill is time multiplied by the machine's rate, and the rate grows with the
cores.
