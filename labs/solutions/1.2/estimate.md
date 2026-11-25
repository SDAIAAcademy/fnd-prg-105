# Lab 1.2 · your estimate, written before you run anything (AI off)

The sweep reads arrays of 8-byte numbers from 32 KiB up to 256 MiB, once in order and once in a
shuffled order. Replace each ? before you run it.

- sequential_ns_per_element_at_32_KiB: 0.5
- random_ns_per_element_at_32_KiB: 1
- random_ns_per_element_at_256_MiB: 50
- size_where_random_reads_slow_down_sharply: 8 MiB, where the last cache runs out
