<!-- academy:title -->
# Computer Systems and Cloud Essentials for AI Work

أساسيات أنظمة الحاسب والحوسبة السحابية لأعمال الذكاء الاصطناعي

Data & AI Foundations Track · SDAIA Academy · FND-PRG-105 · Level 100

Estimate, measure and price what data and AI code asks of a machine, a network and a cloud tenancy, before and after you run it

Participants build a working model of the machine and the cloud beneath data and AI code. They measure how processors, accelerators, memory and storage limit a workload, compare threads and processes, follow an API call from name lookup to response, and run a containerised batch job on a cloud virtual machine with object storage and least-privilege access. Every lab ends with a cost figure. Serving, orchestration and capacity planning follow in DEV-OPS-201, DEV-INF-201 and DEV-INF-302.

**Format:** Intensive: 4 teaching days and a capstone day, with guided pre-work and a tracked follow-up task

**Course page:** https://sdaiaacademy.github.io/fnd-prg-105/
<!-- /academy:title -->

## Outcomes

| | Outcomes | Level | Evidence |
|---|---|---|---|
| LO1 | Explain the memory hierarchy and how accelerators differ from processors, and identify what limits a workload, given four described workloads, including loading model weights | Awareness | the limiting resource named correctly for three of four |
| LO2 | Describe the steps between calling an API and receiving its response, from name lookup to status code, given a captured Hypertext Transfer Protocol (HTTP) trace | Awareness | an annotated trace checked against a reference |
| LO3 | Measure a program's processor, memory and disk use, and compare threaded and multi-process versions, given a synthetic text-processing batch job | Applied | a measurement table explaining the speed-up obtained |
| LO4 | Use an HTTP API from code with authentication, timeouts and retries with back-off, given a mock API that fails and rate-limits on a schedule | Applied | a client that finishes within the limit, with a log of each retry |
| LO5 | Configure a virtual machine, object storage, a container image and a least-privilege role for a batch job, given a provided training cloud account with a spending cap | Applied | a run log, a minimal permissions policy and a teardown record |
| LO6 | Plan, size and price a small batch inference job, run it, and explain the gap between estimate and actual, given a small open-weight model, synthetic text and a fixed budget | Performance | a sizing note, run logs, the measured cost and a defence |

<!-- academy:units -->
## Units

| Unit | Title | Sessions | Slides |
|---|---|---|---|
| Day 1 | One machine under load | Cores, threads and accelerators; Memory hierarchy and bandwidth; Storage throughput; Processes, threads and the global interpreter lock | [`slides/day1.html`](slides/day1.html) |
| Day 2 | Models in memory, and waiting well | Model memory from parameter count and number format; Loading weights: what the process really holds; Asynchronous input and output; What limits a workload | [`slides/day2.html`](slides/day2.html) |
| Day 3 | Networks and APIs | Addresses, ports and name lookup; Transport encryption, methods, status codes and headers; Timeouts and retries; Rate limits | [`slides/day3.html`](slides/day3.html) |
| Day 4 | Containers and the cloud | Pushing an image to a registry and running it remotely; Compute, object storage and managed services; regions and residency; Identity, roles and least privilege; Cost basics, idle resources and teardown | [`slides/day4.html`](slides/day4.html) |
| Capstone | Capstone: size, price and run a batch inference job |  | [`slides/capstone.html`](slides/capstone.html) |
<!-- /academy:units -->

## Case study

**The lift maintenance company.** A private contractor that services passenger and goods lifts in
client buildings of one unnamed city. Its nightly job tags each technician's visit note with a
fault category and hides building access codes; the operations lead wants it moved to a capped
cloud tenancy, the data protection officer wants the access codes kept where the company's rules
allow, and the finance analyst wants a price.

The company, its city, its buildings and its people are invented and described only generically:
buildings are codes such as B-0172, technicians are coded roles such as TC-07, access codes are
two-letter, two-digit tokens such as AC-QK72 that open nothing, the cloud regions are Region A (in the
Kingdom) and Region B (outside it), and people appear only as roles (the operations lead, the data
protection officer, the platform engineer, the finance analyst). Prices come from the course's own
training price sheet (`data/price_sheet.json` in the lab workspace): illustrative numbers in Saudi
riyals, not the price list of any provider.

The data generator `labs/kit/data.py` (Python standard library, seed 105) writes 60,000 visit
notes, a restricted extract, 1,200 unseen notes for the capstone, two synthetic model shapes, four
workload cards, a captured HTTP trace that uses documentation addresses, and the price sheet.

<!-- academy:labs -->
## Labs

Every lab is a page in `labs/`, opened from the course page and from the lab slide of its session.

| | Session | Lab | File |
|---|---|---|---|
| 1.1 | Day 1 · Session 1 | Profile the tagging job | [`D1_1.html`](labs/D1_1.html) |
| 1.2 | Day 1 · Session 2 | The cache cliff | [`D1_2.html`](labs/D1_2.html) |
| 1.3 | Day 1 · Session 3 | Three layouts, one dataset | [`D1_3.html`](labs/D1_3.html) |
| 1.4 | Day 1 · Session 4 | Threads against processes | [`D1_4.html`](labs/D1_4.html) |
| 2.1 | Day 2 · Session 1 | Estimate two models at two formats | [`D2_1.html`](labs/D2_1.html) |
| 2.2 | Day 2 · Session 2 | Measure the load | [`D2_2.html`](labs/D2_2.html) |
| 2.3 | Day 2 · Session 3 | Overlap the waiting | [`D2_3.html`](labs/D2_3.html) |
| 2.4 | Day 2 · Session 4 | Name the limit of four workloads | [`D2_4.html`](labs/D2_4.html) |
| 3.1 | Day 3 · Session 1 | Time the phases of one call | [`D3_1.html`](labs/D3_1.html) |
| 3.2 | Day 3 · Session 2 | Annotate a captured trace | [`D3_2.html`](labs/D3_2.html) |
| 3.3 | Day 3 · Session 3 | Survive a failing API | [`D3_3.html`](labs/D3_3.html) |
| 3.4 | Day 3 · Session 4 | Finish within the limit | [`D3_4.html`](labs/D3_4.html) |
| 4.1 | Day 4 · Session 1 | Package the job | [`D4_1.html`](labs/D4_1.html) |
| 4.2 | Day 4 · Session 2 | Place the data | [`D4_2.html`](labs/D4_2.html) |
| 4.3 | Day 4 · Session 3 | A role with only what the job needs | [`D4_3.html`](labs/D4_3.html) |
| 4.4 | Day 4 · Session 4 | Run, price and tear down | [`D4_4.html`](labs/D4_4.html) |
<!-- /academy:labs -->

## Capstone

Size, price and run a batch inference job with a small open-weight model over synthetic text, defended in ten minutes; the follow-up task repeats the run with one change and reports its effect on time and cost

Each participant writes a sizing note before running anything (memory from the model's parameter
count and number format, time from a measured sample, cost from the price sheet, the machine and
region with reasons), runs the job over the 1,200 unseen synthetic notes within a budget of
5.00 SAR on the training price sheet, and compares the measured cost with the estimate. The brief
and the runner are in `labs/kit/start/capstone/`.

The default model is a story model of about 260 thousand parameters in a 1.19 MB file
(`stories260K.gguf`, MIT licence), small enough that no lab or capstone depends on a large
download; a participant may choose a larger open-weight model when the tenancy and the budget
allow. Its output quality is not assessed: time, memory and cost are. The runner sends each note
to the completions endpoint (`POST /v1/completions`) that a local runtime (llama.cpp's server or
Ollama) offers, and has a scripted stand-in model (`liftlab.standin`, random weights, not a
language model) for rehearsal without any runtime.

**Submission:** Individual. A public GitHub repository link holding the sizing note (written before the run), the run scripts, the timestamped run logs, the measured cost against the estimate with the gap explained, the placement and teardown records, and later the follow-up note on one change. The data stays synthetic; no key is committed.

The defence is ten minutes: six minutes of talk and four of questions, in which the assessor
chooses a model size and the participant re-estimates its memory and cost aloud, without an
assistant. The rubric below scores the capstone's sizing note and cost comparison (30% of the
course); the defence (15%) is scored separately.

| Rubric criterion (sizing note and cost comparison) | Weight |
|---|---|
| Sizing note written before the run: memory from parameter count and format, time from a measured sample, cost from the price sheet, the machine and region chosen with reasons | 25 |
| Run logs: timestamped, complete, matching the note's plan, with the measured time, memory and tokens | 20 |
| Measured cost and comparison: the actual cost computed from the logs and the price sheet, set against the estimate | 20 |
| The gap explained: each difference between estimate and actual traced to a cause, with the number that shows it | 20 |
| Placement and teardown: the data's class and region recorded with the reason, and a teardown record with nothing left running | 15 |

## Prerequisites

- FND-PRG-101 Python Programming for Data and AI
- FND-PRG-102 Command Line, Git and Reproducible Environments

## How the course is organised

Four teaching days of four one-hour sessions (about 25 minutes of ideas, then a lab of 30 or 35
minutes), then a capstone day. Every lab opens with an estimate written with the assistant off
and ends with a cost figure.

Minutes, for a cohort of 16:

- **Instruction 420:** 105 a day (sessions of 25, 25, 30 and 25 minutes on Days 1, 2 and 4; 25,
  30, 25 and 25 on Day 3). The planned minutes of the slides add up to these.
- **Labs 540:** 135 a day (labs of 35, 35, 30 and 35 minutes; 35, 30, 35 and 35 on Day 3).
- **Guided self-study 360:** pre-work 90 (the workspace, the setup check, powers of two), after
  each of Days 1 to 3 30 (90), capstone preparation after Day 4 120, the tracked follow-up task 60.
- **Assessment 120:** the supervised AI-off estimation check 30, then defences in two parallel
  panels of 8 participants, each 10 minutes plus 1 minute of changeover (88), and 2 minutes of
  briefing.
- **Capstone 360:** opening and brief 15, the sizing note and the run 165, peer review of sizing
  notes 45, the room's cost comparison 30, trainer review 40, teardown verification 25, the
  follow-up task's brief 40.

## Pre-work (90 minutes, before Day 1)

1. Build the lab workspace as below and run `uv run lab.py machine`; note your processors and
   memory (about 40 minutes, most of it the first `uv sync`).
2. Run `uv run lab.py list` and `uv run lab.py check 1.1`: the check should say what is still to
   do, not crash. Bring any error to the first session (about 10 minutes).
3. Revise powers of two: KiB, MiB and GiB, and 1, 2 and 4 bytes per number; work out by hand how
   many GiB a billion numbers of 4 bytes take (about 40 minutes).

## The lab workspace

The labs are lab pages with a starter kit. From the course folder:

```
uv run labs/kit/setup.py          # writes the workspace beside the course folder
cd ../fnd-prg-105-labs
copy .env.example .env            # macOS and Linux: cp .env.example .env
uv sync
uv run lab.py machine
```

Each lab has a folder in the workspace (`1.1` to `4.4`) with its starting files, and
`uv run lab.py check <id>` checks what the lab asks for without printing an answer. The lab
package `liftlab` holds the tagging job, a resource monitor built on psutil, the mock parts price
API and `liftcloud`, a local stand-in of the training cloud tenancy. The Day 4 labs are written for
the tenancy the Academy provides; `liftcloud` runs the same steps on a laptop as the reference
state, the fallback and the solutions' target. The only key is the course's demonstration key in
`.env.example`, which opens nothing outside the workspace.

Reference solutions are in `labs/solutions/`, one folder per lab with the commands it runs;
`uv run labs/solutions/run_all.py --work <a new folder>` builds a fresh workspace and runs and
checks every one (`--quick` for the small sizes).

No lab downloads a model or a dataset: the model weights of Day 2 are random numbers written on
your own disk, and the Python packages are numpy and psutil.

## Assessment

| Component | Weight |
|---|---|
| Supervised AI-off estimation check | 20% |
| Labs | 35% |
| Capstone sizing note and cost comparison | 30% |
| Defence | 15% |

- **Passing:** 65% overall, a passed defence, and a teardown record for every cloud lab.
- **Authenticity:** Timestamped run logs are inspected; in the defence the participant re-estimates memory and cost for a model size the assessor chooses.
- **Certificate:** completion with assessed work.
- **AI policy:** AI-off for the first estimate in each lab and the supervised check. AI-tutor for reading logs, errors and documentation. AI-full for capstone scripts, defended live.
- The cloud labs are 4.1 to 4.4; each ends with `teardown.json`, the teardown record.
- **Not in this repository, and why.** The estimation check paper and its key, the defence's
  re-estimation cards and marking guide, and the capstone's reference sizing are kept by the
  Academy, outside this public repository, because publishing them would defeat the assessment.
  Lab solutions are public. The practice questions on the course page are separate from the
  check's items.
- **Not written yet.** First drafts of the estimation check (one form) with its key, the
  defence's re-estimation cards and marking guide, and the capstone's reference sizing are with
  the Academy for review. A second form of the estimation check and a moderation sheet for the
  defence panels are not written yet.
- **Not yet run end to end in the real setting.** Every lab's reference solution runs end to end
  on a laptop (`labs/solutions/run_all.py`). Labs 4.1 to 4.4 have only been run against
  `liftcloud`, the local stand-in, never in a real cloud tenancy, and their container files have
  not been built with Podman or Docker. The capstone has only been rehearsed against the scripted
  stand-in model; it has not been run with `stories260K.gguf` or any real runtime.

## Responsible use

Treats data classification and residency as inputs to where a job may run, alongside least privilege, key protection and switching off idle resources. In the cloud lab participants place a synthetic restricted dataset in a permitted region and record why.

The classification levels used in lab 4.2 are the case organisation's own rule, modelled on the
four levels of the national Data Classification Policy (top secret, secret, restricted, public),
which is written for public entities; the company is private and adopts them by its own decision.
The rule that restricted data stays in Region A is likewise the company's own. Only synthetic
data is ever given to an AI assistant in this course, and nothing classified above public goes
into a generative AI tool: the restricted extract never leaves the workspace and is never pasted
into a tutor. Every reference answer that grants access keeps duties apart: the platform engineer
writes roles, the data protection officer approves placements, and the job's role can neither
delete data nor change its own permissions.

<!-- academy:tools -->
## Tools

Each line is a capability; the examples are interchangeable.

- **Resource monitoring:** htop, psutil, py-spy
- **Container engine:** Podman, Docker
- **Cloud account with a spending cap:** a provided academic or sovereign cloud tenancy, a training account on any major public cloud
- **Local runtime for small open-weight models:** llama.cpp, Ollama
<!-- /academy:tools -->

<!-- academy:sources -->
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
<!-- /academy:sources -->

### How the national references are used

The Data Classification Policy supplies the four level names the company's own rule adopts in lab
4.2. The visit notes name no person, but technician codes are pseudonyms the company can link to
its staff and may therefore count as personal data; the lab treats the notes as restricted under
the company's rule, and the data protection officer decides before any of them goes to Region B.
The Personal Data Protection Law and the Regulation on Personal Data Transfer Outside the Kingdom
are cited for that question, not summarised.
