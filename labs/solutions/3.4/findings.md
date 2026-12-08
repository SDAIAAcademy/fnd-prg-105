# Lab 3.4 · inside the owner's limit

burst.py made 1,090 calls for 300 parts in 27 s, and 88 % of them were refused with 429. Only 79
parts got a price: the others spent their four attempts on refusals. Eight threads asked for far
more than 5 calls a second, every refusal was billed and fed the next wave, and the short random
back-off brought the threads back before the window had moved. More threads made it worse.

The Pacer is one token bucket shared by the four threads: a token comes back every 1/4.5 s and the
bucket holds one, so calls leave at most every 0.22 s whatever the threads do. A rate of 5 with a
capacity of 5 would allow a burst of five plus the next token inside the same second, and the
small differences between the client's clock and the server's window would turn into 429s.

Retry-After alone (--no-pace, quick mode) brought the refusals from 86 % to about 42 %, but four
threads still started together after each wait and some parts ran out of attempts. With the
Pacer, the night met at most one 429 and waited the 1 s it asked for. The server knows when its
window frees; the client's own back-off is a guess that can come back too early, as the burst
showed.

At 12,000 parts a night, the burst would cost 65.40 SAR a month for the API, 57.72 of it wasted on
429 answers, and leave about 8,840 parts a night without a price. The paced night costs 25.68 SAR
with 0.06 wasted, and took 100 s against a deadline of 120 s: at 4.5 calls a second it needs about
428 / 4.5 = 95 s, so the rate cannot fall much below 4 calls a second before the night misses it.
