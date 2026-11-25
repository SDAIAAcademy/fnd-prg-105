# Lab 1.3 · what the three layouts show

On the reference laptop the 3,000 small files took about 30 times longer than the same notes in
one file (0.24 s against 0.008 s). Each file costs an open, a lookup in the folder, a close and a
separate read call to the operating system; one file pays those once and then reads lines from
a buffer. The bytes were the same 0.68 MiB in both cases, so the gap is per-file overhead.

gzip shrank the archive to about 8% of its size (1.13 MiB against 13.62 MiB) and read almost as
fast, because these notes repeat a small vocabulary. It trades processor time (decompressing) for
fewer bytes stored and moved; on a slow disk or network the smaller file would win outright.

For the nightly job's input in object storage I would keep one gzip object per month of visits:
about 0.005 SAR per month on the training price sheet, against about 288 SAR per month for one
object per note, almost all of it GET requests. Requests are priced per call, not per byte.
