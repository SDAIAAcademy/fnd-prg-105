# Lab 2.1 · what fits where

Models S (10.6 million parameters) and M (33.5 million) fit the s1 machine at every format: even
M at fp32 is 127.8 MiB of weights, about 1.15 GiB with the overhead and the runtime allowance,
inside 2 GiB. Small models are small: tens of millions of parameters are tens to hundreds of MiB.

Model X needs 14.41 GiB at fp32 (an m4, 42.00 SAR a month for 2 hours a night), 7.71 GiB at fp16
(an s4, 24.00 SAR), 4.35 GiB at int8 (an s4, 24.00 SAR) and 2.68 GiB at q4 (an s2, 12.00 SAR).
Halving the bytes per number halves the weights, but the machine sizes come in steps, so the bill
falls in steps too.

A real 4-bit file also stores a scale (and often an offset) for each small block of numbers, so
that the 16 possible values can be mapped back to real weights: that adds a few percent.
