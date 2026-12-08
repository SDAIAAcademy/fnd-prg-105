# Lab 1.2 · where the cliff is, and why

On the reference laptop the shuffled read stays near 2 to 4 ns per element up to 2 MiB and jumps
to about 17 ns at 16 MiB, then about 33 ns at 256 MiB. Up to a few MiB the array fits in the
processor's caches; at 16 MiB it no longer fits in the last-level cache, so most shuffled reads
go to main memory and wait for it.

The in-order sum hardly slows down, because the processor fetches whole cache lines and
prefetches the next ones while it adds: each trip to memory brings eight neighbours that are
used next. A shuffled read uses one number of each line it fetches and cannot predict the next.

In the company's work, looking up building records by a random list of building codes in a large
in-memory table reads memory in a shuffled order; sorting the lookups by code first turns it
back into a mostly in-order read.
