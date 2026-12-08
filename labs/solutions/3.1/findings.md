# Lab 3.1 · where the time of one call goes

The mock's port answered and connected in about 1.6 ms. The next port, where nothing listens,
was refused: the system answered that no program takes connections there. On this Windows laptop
the refusal took about 2 s because Windows tries the connection again before giving up; on Linux
and macOS it comes back in well under a millisecond. "Refused" means the machine is there and the
port is closed; "no answer" means nothing replied at all, which points at a firewall, a wrong
address or a machine that is down.

The medians of twenty calls: lookup 1.0 ms, connect 0.8 ms, first byte 53.2 ms, the rest 0.5 ms,
total 55.4 ms. My estimate was close. The wait for the first byte dominates because the server
waits 50 ms before answering; on the same machine there is no network to cross, so lookup and
connect are almost free. Across a real network each of them adds a round trip.

The lookup of parts-api.lift.test failed after about 61 ms ("getaddrinfo failed"): names ending in
.test do not exist. A client should treat a failed lookup as a configuration error to report, not
as a passing fault to retry many times: the name will not start to exist in a second.
