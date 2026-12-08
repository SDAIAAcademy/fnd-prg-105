# Lab 3.3 · what the flaky night taught

naive.py waited 2.6 s on P-DR-0007 (the mock's stall: without a timeout the client waits as
long as the server takes), stored no price for the 503 answers without noticing, and died at
P-DR-0011 when the connection dropped, after 10 of 80 parts and about 3 s. In the morning the
team would have found ten prices, two of them missing, and no line saying why the job stopped.

The client retries 5xx answers, timeouts and dropped connections: the server or the path failed
and a later attempt may succeed. It does not retry 2xx (done) or 4xx: a 404 for the retired part
or a 401 for a wrong key would get the same answer every time, and retrying only adds calls to
the bill and load to the server. The retired part ends with one call and a clear 404.

The wait is random (full jitter) so that clients that failed together do not come back together.
If every client of the API retried after exactly 0.2 s, a failure at 2 in the morning would
return as a second wave of calls at the same instant, and the wave could cause the next failure.

On the build laptop the 80 parts took 114 calls and 20 s: 30 % of the calls were retries. At
12,000 parts a night that is 17,100 calls, 25.65 SAR a month for the API against 18.00 SAR for a
night with no failures, and 2.50 SAR for an s1. The 1 s timeout cut each of the nine stalls from
2.5 s to about 1 s plus a short back-off, and it is what lets a stalled call be retried at all.
