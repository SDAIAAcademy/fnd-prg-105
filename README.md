<!-- academy:title -->
# Computer Systems and Cloud Essentials for AI Work

أساسيات أنظمة الحاسب والحوسبة السحابية لأعمال الذكاء الاصطناعي

Data & AI Foundations Track · SDAIA Academy · FND-PRG-105 · Level 100

REPLACE: one line under the title: what participants can do after the course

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
| Day 1 | REPLACE: the theme of this unit, in a few words | REPLACE: the title of Session 1; REPLACE: the title of Session 2; REPLACE: the title of Session 3; REPLACE: the title of Session 4 | [`slides/day1.html`](slides/day1.html) |
| Day 2 | REPLACE: the theme of this unit, in a few words | REPLACE: the title of Session 1; REPLACE: the title of Session 2; REPLACE: the title of Session 3; REPLACE: the title of Session 4 | [`slides/day2.html`](slides/day2.html) |
| Day 3 | REPLACE: the theme of this unit, in a few words | REPLACE: the title of Session 1; REPLACE: the title of Session 2; REPLACE: the title of Session 3; REPLACE: the title of Session 4 | [`slides/day3.html`](slides/day3.html) |
| Day 4 | REPLACE: the theme of this unit, in a few words | REPLACE: the title of Session 1; REPLACE: the title of Session 2; REPLACE: the title of Session 3; REPLACE: the title of Session 4 | [`slides/day4.html`](slides/day4.html) |
| Capstone | Capstone project presentations |  | [`slides/capstone.html`](slides/capstone.html) |
<!-- /academy:units -->

## Case study

**REPLACE: the name of the fictional organisation every lab works on.** REPLACE: two sentences on the case study and its synthetic data

<!-- academy:labs -->
## Labs

Every lab is a page in `labs/`, opened from the course page and from the lab slide of its session.

| | Session | Lab | File |
|---|---|---|---|
| 1.1 | Day 1 · Session 1 | REPLACE: what participants build in lab 1.1 | [`D1_1.html`](labs/D1_1.html) |
| 1.2 | Day 1 · Session 2 | REPLACE: what participants build in lab 1.2 | [`D1_2.html`](labs/D1_2.html) |
| 1.3 | Day 1 · Session 3 | REPLACE: what participants build in lab 1.3 | [`D1_3.html`](labs/D1_3.html) |
| 1.4 | Day 1 · Session 4 | REPLACE: what participants build in lab 1.4 | [`D1_4.html`](labs/D1_4.html) |
| 2.1 | Day 2 · Session 1 | REPLACE: what participants build in lab 2.1 | [`D2_1.html`](labs/D2_1.html) |
| 2.2 | Day 2 · Session 2 | REPLACE: what participants build in lab 2.2 | [`D2_2.html`](labs/D2_2.html) |
| 2.3 | Day 2 · Session 3 | REPLACE: what participants build in lab 2.3 | [`D2_3.html`](labs/D2_3.html) |
| 2.4 | Day 2 · Session 4 | REPLACE: what participants build in lab 2.4 | [`D2_4.html`](labs/D2_4.html) |
| 3.1 | Day 3 · Session 1 | REPLACE: what participants build in lab 3.1 | [`D3_1.html`](labs/D3_1.html) |
| 3.2 | Day 3 · Session 2 | REPLACE: what participants build in lab 3.2 | [`D3_2.html`](labs/D3_2.html) |
| 3.3 | Day 3 · Session 3 | REPLACE: what participants build in lab 3.3 | [`D3_3.html`](labs/D3_3.html) |
| 3.4 | Day 3 · Session 4 | REPLACE: what participants build in lab 3.4 | [`D3_4.html`](labs/D3_4.html) |
| 4.1 | Day 4 · Session 1 | REPLACE: what participants build in lab 4.1 | [`D4_1.html`](labs/D4_1.html) |
| 4.2 | Day 4 · Session 2 | REPLACE: what participants build in lab 4.2 | [`D4_2.html`](labs/D4_2.html) |
| 4.3 | Day 4 · Session 3 | REPLACE: what participants build in lab 4.3 | [`D4_3.html`](labs/D4_3.html) |
| 4.4 | Day 4 · Session 4 | REPLACE: what participants build in lab 4.4 | [`D4_4.html`](labs/D4_4.html) |
<!-- /academy:labs -->

## Capstone

Size, price and run a batch inference job with a small open-weight model over synthetic text, defended in ten minutes; the follow-up task repeats the run with one change and reports its effect on time and cost

**Submission:** REPLACE: what participants submit and how: a public repository link, or a shared folder for a course without code

## Prerequisites

- FND-PRG-101 Python Programming for Data and AI
- FND-PRG-102 Command Line, Git and Reproducible Environments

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

- REPLACE: every source the course cites, with its address, in course.json under "sources"; this list is written from there
<!-- /academy:sources -->

### National references

- National Data Management Office (NDMO) Data Classification Policy: REPLACE: the address of the official text
- Personal Data Protection Law (PDPL) and its implementing regulations on transfer outside the Kingdom: REPLACE: the address of the official text
