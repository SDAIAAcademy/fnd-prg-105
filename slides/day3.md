---
course: "Computer Systems and Cloud Essentials for AI Work"
code: "FND-PRG-105"
version: "2027.1.0"
deck: "day3"
day: 3
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/fnd-prg-105/slides/day3.html"
---

# Computer Systems and Cloud Essentials for AI Work

## Day 3: Networks and APIs

From name lookup to status code, then a client that survives failures and limits

#### [day3#title] Networks and APIs

*SDAIA Academy · Computer Systems and Cloud Essentials for AI Work*

Day 3: From name lookup to status code, then a client that survives failures and limits

Data & AI Foundations Track · 4 teaching days + capstone day · 4 sessions · 4 labs · FND-PRG-105

#### [day3#agenda] Networks and APIs

*Today*

- **Session 1 · Addresses, ports and name lookup**: How a name becomes an address and a port becomes a conversation
- **Session 2 · Transport encryption, methods, status codes and headers**: What a certificate proves, and what each line of a request and a response says
- **Session 3 · Timeouts and retries**: Deciding what to retry, how long to wait and when to stop
- **Session 4 · Rate limits**: Honouring 429 and Retry-After, and pacing a client so it rarely sees them

#### [day3#review-day2] Which machine does this model need?

*Review of Day 2*

**Question:** A summarising model has 1.8 billion parameters, stored and kept at fp16. Using the course's allowances (weights x 1.2, plus 1 GiB), what is the smallest memory that holds it?

- A. About 3.4 GiB
- B. About 5.0 GiB
- C. About 9.0 GiB
- D. About 1.8 GB

### Session 1: Addresses, ports and name lookup

#### [day3#s1] Addresses, ports and name lookup

*Session 1*

- Explain addresses, ports and sockets
- Describe what name lookup does and how it fails
- Time the phases of one request

#### [day3#address-port] An address finds the machine; a port finds the program on it

*Where a call goes*

- **Address**: the machine, such as 203.0.113.24 (a documentation address)
- **Port**: a number from 0 to 65,535; a server program listens on one
- **Socket**: one end of a conversation, an address and a port

- **In the case.** The parts team's price API listens on port 443 of its machine. In the labs, the mock listens on port 8765 of your own computer, address 127.0.0.1.

#### [day3#open-closed] Open, refused or no answer: three different stories

*Knocking on a port*

| Result | What it means | Look next at |
| --- | --- | --- |
| open | a program accepted the connection | what it answers |
| refused | the machine is there; nothing listens on that port | the port number, whether the server runs |
| no answer (timeout) | nothing replied at all | the address, a firewall, the machine |

> **Varies by system.** Some systems retry a refused connection before reporting it, so "refused" can take seconds. Lab 3.1 shows what yours does.

#### [day3#name-lookup] Before connecting, the client turns a name into an address

*Name lookup*

1. **1 · Name** parts-api.lift.test
2. **2 · Lookup** the system's resolver asks
3. **3 · Address** or an error: no such name

- Answers are cached, so the second lookup is usually faster
- A name that does not exist will not exist a second later: report it, do not retry it many times

#### [day3#phases] One call to a local alarm status service: 25.4 ms, almost all of it waiting

*The phases of one call*

| Phase | Median, ms |
| --- | --- |
| name lookup | 1.4 |
| connect | 1.2 |
| send, then wait for the first byte (the service works 20 ms) | 22.5 |
| read the rest | 0.4 |

Twenty calls on the build laptop to a small service started for the slide, not the lab's mock; `labs/_tools/slide_examples.py day3`. Yours will differ.

#### [day3#check-phases] Where does the time go?

*Checkpoint*

**Question:** A building's access-log service, in the same data centre as the client, answers in 140 ms. The trace shows lookup 2 ms, connect 1 ms, first byte 135 ms, rest 2 ms. What would shorten the call most?

- A. Caching the name lookup
- B. Moving the client to a machine nearer the service's region
- C. Compressing the answer
- D. Faster work at the service, or fewer calls to it

#### [day3#lab-3-1] Time the phases of one call

Lab 3.1 · 35 min

Addition to the catalog's lab list. Find ports, look up names and time each phase of a call to the mock API, then price a thousand calls

[D3_1.html](https://sdaiaacademy.github.io/fnd-prg-105/labs/D3_1.html)

- [ ] Estimate each phase of a call, AI off (5 min)
- [ ] Find an open and a closed port (7 min)
- [ ] Time the phases of twenty calls (13 min)
- [ ] Look up three names, one that cannot resolve (5 min)
- [ ] Price a thousand calls (5 min)
- [ ] ✱ Stretch: Keep the connection open for all twenty calls and compare

### Session 2: Transport encryption, methods, status codes and headers

#### [day3#s2] Transport encryption, methods, status codes and headers

*Session 2*

- Describe the handshake and what the certificate check proves
- Read a method, a status code and its class
- Use headers for authentication, content and waiting

#### [day3#tls-three] An encrypted connection gives three things: who, secret, unchanged

*Transport encryption*

- **Authentication.** The server proves it is the name you asked for, with its certificate.
- **Confidentiality.** Only the two ends can read what passes, the key included.
- **Integrity.** Nothing can be changed on the way without being noticed.

TLS 1.3, RFC 8446 (in course sources).

#### [day3#handshake] The handshake agrees keys and shows the certificate before any request

*The handshake*

1. **1 · Hellos** versions and ciphers offered and chosen
2. **2 · Certificate** the server's, signed by an issuer
3. **3 · Finished** both sides confirm the keys
4. **4 · Request** only now

> **A cost per connection.** The handshake adds round trips. Reusing one connection for many calls pays it once.

#### [day3#certificate] The client checks the name, the dates and the issuer, and stops if any fails

*The certificate check*

- The name in the certificate matches the host the client asked for
- Today is between its start and expiry dates
- It is signed by an issuer the client trusts

> **Never switch the check off.** "Verify = false" makes the error go away and removes the authentication: the key then goes to whoever answers.

#### [day3#request-anatomy] A request is a method, a path and headers

*A request*

```http
// file: request
POST /v1/alarms/B-0217/acknowledge HTTP/1.1
Host: alarms.lift.test
Authorization: Bearer [hidden]
Content-Type: application/json

{"by": "TC-07"}
```

- **GET** reads; **POST** asks the server to act; **PUT** and **DELETE** set or remove
- Headers carry who you are, what you send and what you accept

#### [day3#status-classes] The first digit of the status says who should act

*Status codes*

| Class | Meaning | Examples |
| --- | --- | --- |
| 2xx | success | 200 OK, 201 Created |
| 3xx | look elsewhere, or reuse your copy | 301 Moved, 304 Not Modified |
| 4xx | the client's request is the problem | 401, 404, 429 |
| 5xx | the server failed | 500, 503 |

RFC 9110, section 15; 429 from RFC 6585 (in course sources).

#### [day3#headers-wait] Some headers tell the client how long to wait

*Headers that matter today*

```http
// file: response
HTTP/1.1 503 Service Unavailable
Retry-After: 30
Content-Type: application/json

{"error": "maintenance", "detail": "back at 02:15"}
```

- **Retry-After**: seconds, or a date, before trying again
- **Cache-Control: max-age**: how long an answer may be reused

#### [day3#key-in-env] The key lives in the environment, never in the code, the log or a trace

*The key*

- **Where it leaks.** Committed in code, printed in a log line, pasted into a trace or into a chat with an assistant.
- **Where it lives.** A `.env` file outside git, or the tenancy's secret store; the program reads it at start.

> **The company's rule.** Only Public data goes into a generative AI tool. A key, a trace with a key, or Restricted notes never do.

#### [day3#check-trace] What should the client do with this answer?

*Checkpoint*

**Question:** A client asks the alarm service for a building's status and gets `HTTP/1.1 401 Unauthorized`. What should it do?

- A. Stop and report it: the key is missing, wrong or expired
- B. Retry three times with back-off
- C. Switch off certificate verification and send the call again
- D. Wait for the server to recover

#### [day3#lab-3-2] Annotate a captured trace

Lab 3.2 · 30 min

Addition to the catalog's lab list. Label each part of a captured trace of one API call, check the labels and price the refused call

[D3_2.html](https://sdaiaacademy.github.io/fnd-prg-105/labs/D3_2.html)

- [ ] Read the trace and mark where time goes, AI off (5 min)
- [ ] Label the fourteen parts of the trace (15 min)
- [ ] Answer five questions on the trace (5 min)
- [ ] Price the refused call and its wait (5 min)
- [ ] ✱ Stretch: Capture a trace of your own against the mock API and label it

### Session 3: Timeouts and retries

#### [day3#s3] Timeouts and retries

*Session 3*

- Set connect and read timeouts
- Retry only what can succeed, with exponential back-off and jitter
- Keep the key in the environment and the log free of it

#### [day3#timeouts] Without a timeout, one stalled call holds the whole night

*Timeouts*

- Many libraries wait for ever unless you give them a timeout
- A **connect timeout** bounds the wait for a connection; a **read timeout** bounds the wait for each answer
- Choose it from the service's normal times: a few times its slow answers, not a guess

> **A timeout turns a stall into an error**, and an error can be retried, logged and counted.

#### [day3#what-to-retry] Retry what a later attempt may fix, and nothing else

*What to retry*

- **Retry.** Timeouts, dropped connections, 5xx answers, and 429 after waiting.
- **Do not retry.** 400, 401, 403, 404: the same request gets the same answer. Report them.

#### [day3#idempotent] Repeat a request blindly only if repeating it changes nothing

*Safe to repeat?*

- GET, HEAD, PUT and DELETE are idempotent: two are the same as one
- POST is not: a lost answer to "acknowledge this alarm" may hide a success
- For a POST, retry only with an idempotency key the server honours, or check first

Idempotent methods: RFC 9110, section 9.2.2 (in course sources).

#### [day3#backoff] Exponential back-off doubles the longest wait after each failure, up to a cap

*How long to wait*

| Attempt | Wait up to, s |
| --- | --- |
| 1 | 0.5 |
| 2 | 1 |
| 3 | 2 |
| 4 | 4 |
| 5 | 8 |

Base 0.5 s, cap 8 s: the bound doubles after each failure until it meets the cap.

**Full jitter**: wait a random time between 0 and that bound. Stop after a fixed number of attempts and report.

#### [day3#herd] 500 clients retrying after the same second arrive together; jitter spreads them

*Why random*

- **500** calls in the busiest 50 ms, fixed 1 s wait
- **35** calls in the busiest 50 ms, full jitter up to 1 s

A simulation, seed 3; `labs/_tools/slide_examples.py day3`.

#### [day3#retry-log] Log each attempt: what was asked, what came back, how long, what next

*The log*

```json
// file: retry log, one line per attempt
{"item": "B-0217", "attempt": 2, "outcome": "timeout", "ms": 1001, "wait_s": 0.41}
```

- Enough to count retries and price them the next morning
- Never the headers, so never the key

#### [day3#check-retry] Which failures should the client retry?

*Checkpoint*

**Question:** A nightly job reads 5,000 building statuses. Overnight it met: 12 timeouts, 30 answers of 503, 4 answers of 404 for demolished buildings, and 1 answer of 401 when a key expired during the night. Which should it retry?

- A. All 47
- B. Only the 30 answers of 503
- C. The 12 timeouts and the 30 answers of 503
- D. The 503s and the 404s

#### [day3#lab-3-3] Survive a failing API

Lab 3.3 · 35 min

A resilient client for a failing, rate-limited mock API (part 1 of 2: failures). Add a key from the environment, timeouts and retries with back-off, and log each retry

[D3_3.html](https://sdaiaacademy.github.io/fnd-prg-105/labs/D3_3.html)

- [ ] Estimate failures and time, AI off (5 min)
- [ ] Run the naive client and watch it fail (5 min)
- [ ] Add the key and timeouts (8 min)
- [ ] Add retries with back-off and the retry log (12 min)
- [ ] Report and price the run (5 min)
- [ ] ✱ Stretch: Add a circuit breaker that stops calling after five failures in a row

### Session 4: Rate limits

#### [day3#s4] Rate limits

*Session 4*

- Read 429, Retry-After and rate-limit headers
- Pace requests with a token bucket
- Count the cost of wasted calls

#### [day3#limit-429] A 429 says "too many requests": wait as long as the server asks

*Rate limits*

```http
// file: response
HTTP/1.1 429 Too Many Requests
Retry-After: 2
X-RateLimit-Limit: 10
X-RateLimit-Remaining: 0
```

- Retry-After wins over the client's own back-off: the server knows its window
- The X-RateLimit headers are common but not standard: read the API's documentation

#### [day3#token-bucket] A token bucket lets a call leave only when a token is there

*Pacing*

**Refill** tokens arrive at the rate → **Hold** at most the capacity → **Spend** one token per call, or wait

One bucket is shared by every thread of the client, under a lock, so the rate holds for the whole program.

#### [day3#capacity] At 3 a second, a capacity of 3 lets 5 calls through in the first second

*Capacity*

| Bucket | First sends, s | Calls in the first second |
| --- | --- | --- |
| rate 3, capacity 1 | 0, 0.33, 0.67, 1.0 | 3 |
| rate 3, capacity 3 | 0, 0, 0, 0.33, 0.67 | 5 |

A simulation; `labs/_tools/slide_examples.py day3`.

#### [day3#threads-rate] Under a rate limit, threads cover slow calls; they do not raise the rate

*More threads?*

- The shortest night is the calls divided by the rate, whatever the threads
- Enough threads to keep the bucket busy while some calls wait or time out
- More threads than that only queue at the bucket, or, without one, collect refusals

> **Estimate first.** 1,200 calls at 3 a second: at least 400 s. A deadline of 300 s cannot be met without a higher limit or fewer calls.

#### [day3#wasted-calls] Count wasted calls: on the training sheet, refusals and retries are billed like answers

*The bill*

- Cost of the night = calls x the price per call, refused ones included
- The share of 429s in the log is the share of the API bill wasted
- Plus the machine's time spent waiting, by the second

#### [day3#check-limit] How does the client meet the limit?

*Checkpoint*

**Question:** The access-log service allows 10 calls a second. A client with 16 threads gets 40% of its calls refused with 429 and Retry-After: 1. What should change first?

- A. 32 threads, to finish the retries sooner
- B. One shared token bucket a little under 10 a second, and wait as Retry-After asks
- C. A bucket of 10 a second in each thread
- D. Retry the 429s at once

#### [day3#lab-3-4] Finish within the limit

Lab 3.4 · 35 min

A resilient client for a failing, rate-limited mock API (part 2 of 2: limits). Honour Retry-After and pace the client to finish within the limit and the deadline

[D3_4.html](https://sdaiaacademy.github.io/fnd-prg-105/labs/D3_4.html)

- [ ] Estimate the shortest possible run, AI off (5 min)
- [ ] Burst the API and count the 429s (5 min)
- [ ] Honour Retry-After (8 min)
- [ ] Pace the client and finish within the deadline (12 min)
- [ ] Price the run and its wasted calls (5 min)
- [ ] ✱ Stretch: Share one pacer between two clients

#### [day3#wrap-up] Three things to keep

*Day 3*

- **Phases.** Lookup, connect, handshake, wait, read: time them before blaming the network.
- **Retry with judgement.** A timeout on every call; retry only what may succeed, with jitter.
- **Inside the limit.** One shared bucket, Retry-After honoured, wasted calls priced.

#### [day3#next] Thirty minutes of guided study

*Before Day 4*

- Finish any lab whose check does not say PASS
- Run `uv run liftcloud --help` in the workspace and read the commands of the stand-in tenancy
- Read the capstone brief in `capstone/BRIEF.md` once
