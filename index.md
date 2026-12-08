---
course: "Computer Systems and Cloud Essentials for AI Work"
code: "FND-PRG-105"
version: "2027.1.0"
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/fnd-prg-105/index.html"
---

# Computer Systems and Cloud Essentials for AI Work

أساسيات أنظمة الحاسب والحوسبة السحابية لأعمال الذكاء الاصطناعي

Data & AI Foundations Track · 4 teaching days + capstone day · 30 hours · Level 100

Estimate, measure and price what data and AI code asks of a machine, a network and a cloud tenancy, before and after you run it

Participants build a working model of the machine and the cloud beneath data and AI code. They measure how processors, accelerators, memory and storage limit a workload, compare threads and processes, follow an API call from name lookup to response, and run a containerised batch job on a cloud virtual machine with object storage and least-privilege access. Every lab ends with a cost figure. Serving, orchestration and capacity planning follow in DEV-OPS-201, DEV-INF-201 and DEV-INF-302.

**Who it is for:** Beginners. Graduates and career changers heading for analysis, data science, data engineering or AI engineering courses, and computing graduates whose degree did not require testing, version control or reproducible environments.

**Format:** Intensive: 4 teaching days and a capstone day, with guided pre-work and a tracked follow-up task

## The case study

**The lift maintenance company.** A private contractor that services passenger and goods lifts in client buildings of one unnamed city, whose nightly job tags technicians' visit notes; every lab sizes, measures and prices that job on its synthetic data (60,000 notes, buildings coded B-0001 onward, technicians as coded roles, building access codes that open nothing), a mock parts price API and a local stand-in of a capped training cloud tenancy with Region A in the Kingdom and Region B outside it. The capstone runs a small open-weight model over 1,200 unseen synthetic notes; prices come from the course's own illustrative training price sheet, and people appear only as roles.

## The course

### Day 1: One machine under load

Slides: https://sdaiaacademy.github.io/fnd-prg-105/slides/day1.md

- **Session 1: Cores, threads and accelerators**
  - Name the four resources a workload can run out of
  - Contrast a processor's few fast cores with an accelerator's many simple ones and its separate memory
  - Turn a measured run time into a cost on a price sheet
  - [Lab 1.1: Profile the tagging job (35 min)](https://sdaiaacademy.github.io/fnd-prg-105/labs/D1_1.html)
- **Session 2: Memory hierarchy and bandwidth**
  - Order the levels of memory by size and by time to reach
  - Explain locality and what a cache line brings for free
  - Compute bandwidth from a measured time per element
  - [Lab 1.2: The cache cliff (35 min)](https://sdaiaacademy.github.io/fnd-prg-105/labs/D1_2.html)
- **Session 3: Storage throughput**
  - Tell throughput from per-operation cost in a storage measurement
  - Explain why a second read is faster than the first
  - Choose a file layout for a batch job from its reads and its bill
  - [Lab 1.3: Three layouts, one dataset (30 min)](https://sdaiaacademy.github.io/fnd-prg-105/labs/D1_3.html)
- **Session 4: Processes, threads and the global interpreter lock**
  - Distinguish a process from a thread by memory and scheduling
  - Explain the global interpreter lock and when it matters
  - Read a speed-up and an efficiency from a measurement table
  - [Lab 1.4: Threads against processes (35 min)](https://sdaiaacademy.github.io/fnd-prg-105/labs/D1_4.html)

### Day 2: Models in memory, and waiting well

Slides: https://sdaiaacademy.github.io/fnd-prg-105/slides/day2.md

- **Session 1: Model memory from parameter count and number format**
  - Count the parameters of a small transformer from its card
  - Convert parameters to bytes at fp32, fp16, int8 and 4-bit formats
  - Say whether a model fits a machine's memory with room to run
  - [Lab 2.1: Estimate two models at two formats (35 min)](https://sdaiaacademy.github.io/fnd-prg-105/labs/D2_1.html)
- **Session 2: Loading weights: what the process really holds**
  - Measure the resident memory a load adds
  - Explain memory mapping and why untouched pages cost nothing yet
  - Find a hidden conversion that doubles memory
  - [Lab 2.2: Measure the load (35 min)](https://sdaiaacademy.github.io/fnd-prg-105/labs/D2_2.html)
- **Session 3: Asynchronous input and output**
  - Explain why waiting on a network leaves the processor idle
  - Overlap many waits with an event loop and a semaphore
  - Pick a concurrency limit a server can bear
  - [Lab 2.3: Overlap the waiting (30 min)](https://sdaiaacademy.github.io/fnd-prg-105/labs/D2_3.html)
- **Session 4: What limits a workload**
  - Name the evidence that points to each limit
  - Treat loading model weights as storage, then memory
  - Defend a limit with numbers, not a feeling
  - [Lab 2.4: Name the limit of four workloads (35 min)](https://sdaiaacademy.github.io/fnd-prg-105/labs/D2_4.html)

### Day 3: Networks and APIs

Slides: https://sdaiaacademy.github.io/fnd-prg-105/slides/day3.md

- **Session 1: Addresses, ports and name lookup**
  - Explain addresses, ports and sockets
  - Describe what name lookup does and how it fails
  - Time the phases of one request
  - [Lab 3.1: Time the phases of one call (35 min)](https://sdaiaacademy.github.io/fnd-prg-105/labs/D3_1.html)
- **Session 2: Transport encryption, methods, status codes and headers**
  - Describe the handshake and what the certificate check proves
  - Read a method, a status code and its class
  - Use headers for authentication, content and waiting
  - [Lab 3.2: Annotate a captured trace (30 min)](https://sdaiaacademy.github.io/fnd-prg-105/labs/D3_2.html)
- **Session 3: Timeouts and retries**
  - Set connect and read timeouts
  - Retry only what can succeed, with exponential back-off and jitter
  - Keep the key in the environment and the log free of it
  - [Lab 3.3: Survive a failing API (35 min)](https://sdaiaacademy.github.io/fnd-prg-105/labs/D3_3.html)
- **Session 4: Rate limits**
  - Read 429, Retry-After and rate-limit headers
  - Pace requests with a token bucket
  - Count the cost of wasted calls
  - [Lab 3.4: Finish within the limit (35 min)](https://sdaiaacademy.github.io/fnd-prg-105/labs/D3_4.html)

### Day 4: Containers and the cloud

Slides: https://sdaiaacademy.github.io/fnd-prg-105/slides/day4.md

- **Session 1: Pushing an image to a registry and running it remotely**
  - Complete a container file and keep secrets and data out of the image
  - Tell a tag, which can move, from a digest, which cannot
  - Push an image and run it on a remote machine under a role
  - [Lab 4.1: Package the job (35 min)](https://sdaiaacademy.github.io/fnd-prg-105/labs/D4_1.html)
- **Session 2: Compute, object storage and managed services; regions and residency**
  - Contrast a virtual machine, object storage and a managed service
  - Treat classification and residency as inputs to placement
  - Split the duties of provider and customer
  - [Lab 4.2: Place the data (35 min)](https://sdaiaacademy.github.io/fnd-prg-105/labs/D4_2.html)
- **Session 3: Identity, roles and least privilege**
  - Read a policy: principal, action, resource, effect
  - Write a minimal policy and test it in simulation
  - Protect keys and split duties between people and roles
  - [Lab 4.3: A role with only what the job needs (30 min)](https://sdaiaacademy.github.io/fnd-prg-105/labs/D4_3.html)
- **Session 4: Cost basics, idle resources and teardown**
  - Price compute, storage, transfer and tokens in their units
  - Find and price idle resources
  - Write a teardown record and a budget guard
  - [Lab 4.4: Run, price and tear down (35 min)](https://sdaiaacademy.github.io/fnd-prg-105/labs/D4_4.html)

### Capstone: Capstone: size, price and run a batch inference job

Slides: https://sdaiaacademy.github.io/fnd-prg-105/slides/capstone.md

## Capstone

Size, price and run a batch inference job with a small open-weight model over synthetic text, defended in ten minutes; the follow-up task repeats the run with one change and reports its effect on time and cost

**What you submit:** Individual. A public GitHub repository link holding the sizing note (written before the run), the run scripts, the timestamped run logs, the measured cost against the estimate with the gap explained, the placement and teardown records, and later the follow-up note on one change. The data stays synthetic; no key is committed.

**Rubric:**

- Sizing note written before the run: memory from parameter count and format, time from a measured sample, cost from the price sheet, the machine and region chosen with reasons: 25%
- Run logs: timestamped, complete, matching the note's plan, with the measured time, memory and tokens: 20%
- Measured cost and comparison: the actual cost computed from the logs and the price sheet, set against the estimate: 20%
- The gap explained: each difference between estimate and actual traced to a cause, with the number that shows it: 20%
- Placement and teardown: the data's class and region recorded with the reason, and a teardown record with nothing left running: 15%

## Outcomes

- **LO1** Explain the memory hierarchy and how accelerators differ from processors, and identify what limits a workload, given four described workloads, including loading model weights (Awareness) Evidence: the limiting resource named correctly for three of four
- **LO2** Describe the steps between calling an API and receiving its response, from name lookup to status code, given a captured Hypertext Transfer Protocol (HTTP) trace (Awareness) Evidence: an annotated trace checked against a reference
- **LO3** Measure a program's processor, memory and disk use, and compare threaded and multi-process versions, given a synthetic text-processing batch job (Applied) Evidence: a measurement table explaining the speed-up obtained
- **LO4** Use an HTTP API from code with authentication, timeouts and retries with back-off, given a mock API that fails and rate-limits on a schedule (Applied) Evidence: a client that finishes within the limit, with a log of each retry
- **LO5** Configure a virtual machine, object storage, a container image and a least-privilege role for a batch job, given a provided training cloud account with a spending cap (Applied) Evidence: a run log, a minimal permissions policy and a teardown record
- **LO6** Plan, size and price a small batch inference job, run it, and explain the gap between estimate and actual, given a small open-weight model, synthetic text and a fixed budget (Performance) Evidence: a sizing note, run logs, the measured cost and a defence

## Tools

- **Resource monitoring:** htop, psutil, py-spy
- **Container engine:** Podman, Docker
- **Cloud account with a spending cap:** a provided academic or sovereign cloud tenancy, a training account on any major public cloud
- **Local runtime for small open-weight models:** llama.cpp, Ollama

## Prerequisites

- FND-PRG-101 Python Programming for Data and AI
- FND-PRG-102 Command Line, Git and Reproducible Environments

## Sources

### National references

- [National Data Management Office: Data Classification Policy (English)](https://sdaia.gov.sa/en/SDAIA/about/Documents/DataClassificationPolicy.pdf)
- [National Data Management Office: Data Classification Policy (Arabic)](https://sdaia.gov.sa/ar/SDAIA/about/Documents/DataClassificationPolicyAr.pdf)
- [Personal Data Protection Law (English)](https://sdaia.gov.sa/en/SDAIA/about/Documents/PersonalDataProtectionLaw.pdf)
- [Regulation on Personal Data Transfer Outside the Kingdom (English)](https://sdaia.gov.sa/Documents/RegulationonPersonalDataEN.pdf)
- [Regulation on Personal Data Transfer Outside the Kingdom (Arabic)](https://sdaia.gov.sa/Documents/RegulationonPersonalDataAR.pdf)

### Machines and operating systems

- [Python documentation: glossary, global interpreter lock](https://docs.python.org/3/glossary.html#term-global-interpreter-lock)
- [psutil documentation: API reference](https://psutil.io/api/)

### Networks and APIs

- [Python documentation: asyncio, coroutines and tasks (gather keeps the order of results; sleep lets other tasks run)](https://docs.python.org/3/library/asyncio-task.html)
- [Python documentation: asyncio synchronization primitives, Semaphore](https://docs.python.org/3/library/asyncio-sync.html)
- [RFC 9110: HTTP Semantics (methods, idempotent methods, status codes, Retry-After)](https://www.rfc-editor.org/rfc/rfc9110)
- [RFC 6585: Additional HTTP Status Codes (429 Too Many Requests)](https://www.rfc-editor.org/rfc/rfc6585)
- [RFC 8446: The Transport Layer Security (TLS) Protocol Version 1.3](https://www.rfc-editor.org/rfc/rfc8446)

### Models for the capstone

- [tinyllamas: small story models trained on the TinyStories dataset, MIT licence (model card)](https://huggingface.co/karpathy/tinyllamas)
- [ggml-org models (moved to models-moved): tinyllamas files in GGUF format, including stories260K.gguf (1.19 MB)](https://huggingface.co/ggml-org/models-moved/tree/main/tinyllamas)

---

SDAIA Academy · Data & AI Foundations Track · Computer Systems and Cloud Essentials for AI Work

Course version 2027.1.0 · engine 1.0.0 · built 2026-12-08 · commit 2a67952
