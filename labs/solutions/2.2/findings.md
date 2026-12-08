# Lab 2.2 · what loading really holds

Model S at fp16 is a 20.2 MiB file. Before the fix, loader.py added 40.5 MiB to memory: np.load
reads the 20.2 MiB of fp16 numbers, and astype(np.float32) makes a new array of twice the size;
what stays is the fp32 copy. Every model loaded this way takes twice the memory it was stored in.

The untouched memory map added 0.1 MiB: the file is mapped into the address space, and pages are
read only when touched. After reading every number once, it held 20.4 MiB, the size of the file.
A memory map is useful when a program needs only parts of a large file, or when several processes
share one copy through the page cache.

My prediction of 40 MiB for loader.py was right, and after the fix the loader adds 20.3 MiB, the
file size. For model X at fp16 the conversion decides the machine: 14.4 GiB needs an m4 at
42.00 SAR a month for 2 hours a night, against 7.7 GiB on an s4 at 24.00 SAR when kept as stored.
