# Lab 2.3 · what overlapping the waits changed

On the reference laptop (busy with other work): one after another 13.4 s for 200 calls; with
asyncio 14.3 s at a limit of 1, 2.8 s at 5, 1.6 s at 20 and 2.2 s at 50. Busy cores stayed below
one in every run (0.3 to 0.9); in this solution run the mock API ran inside the same process
(--self-serve), so its own work is counted too.

Each call spends almost all its time waiting for the answer. One after another, the program
waits 200 times in a row. With the event loop, a task that waits gives the loop back, and the
loop starts or resumes another; the waits overlap. A limit of 1 is the sequential program again.
Beyond about 20 the gain stops: the server and the connections become the limit.

For the real parts API I would choose a limit of about 10 to 20 and agree it with its owner, since
every extra connection is load on their server. The monthly cost shows the money is in the API
calls (9.00 SAR for 6,000 calls a night) and not in the machine (0.05 to 0.36 SAR): overlapping
the waits saves time, not the API bill.
