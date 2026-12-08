---
course: "Computer Systems and Cloud Essentials for AI Work"
code: "FND-PRG-105"
version: "2027.1.0"
scope: "course"
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/fnd-prg-105/"
---

# Computer Systems and Cloud Essentials for AI Work

Estimate, measure and price what data and AI code asks of a machine, a network and a cloud tenancy, before and after you run it

Participants build a working model of the machine and the cloud beneath data and AI code. They measure how processors, accelerators, memory and storage limit a workload, compare threads and processes, follow an API call from name lookup to response, and run a containerised batch job on a cloud virtual machine with object storage and least-privilege access. Every lab ends with a cost figure. Serving, orchestration and capacity planning follow in DEV-OPS-201, DEV-INF-201 and DEV-INF-302.

- **Audience:** Beginners. Graduates and career changers heading for analysis, data science, data engineering or AI engineering courses, and computing graduates whose degree did not require testing, version control or reproducible environments.
- **Prerequisites:** FND-PRG-101 Python Programming for Data and AI; FND-PRG-102 Command Line, Git and Reproducible Environments
- **Case study:** The lift maintenance company: A private contractor that services passenger and goods lifts in client buildings of one unnamed city, whose nightly job tags technicians' visit notes; every lab sizes, measures and prices that job on its synthetic data (60,000 notes, buildings coded B-0001 onward, technicians as coded roles, building access codes that open nothing), a mock parts price API and a local stand-in of a capped training cloud tenancy with Region A in the Kingdom and Region B outside it. The capstone runs a small open-weight model over 1,200 unseen synthetic notes; prices come from the course's own illustrative training price sheet, and people appear only as roles.

## Outcomes

- LO1 (Awareness): Explain the memory hierarchy and how accelerators differ from processors, and identify what limits a workload, given four described workloads, including loading model weights
- LO2 (Awareness): Describe the steps between calling an API and receiving its response, from name lookup to status code, given a captured Hypertext Transfer Protocol (HTTP) trace
- LO3 (Applied): Measure a program's processor, memory and disk use, and compare threaded and multi-process versions, given a synthetic text-processing batch job
- LO4 (Applied): Use an HTTP API from code with authentication, timeouts and retries with back-off, given a mock API that fails and rate-limits on a schedule
- LO5 (Applied): Configure a virtual machine, object storage, a container image and a least-privilege role for a batch job, given a provided training cloud account with a spending cap
- LO6 (Performance): Plan, size and price a small batch inference job, run it, and explain the gap between estimate and actual, given a small open-weight model, synthetic text and a fixed budget

## Day 1: One machine under load

Processors, memory, storage and the global interpreter lock, measured on the tagging job

#### [day1#title] One machine under load

*SDAIA Academy · Computer Systems and Cloud Essentials for AI Work*

Day 1: Processors, memory, storage and the global interpreter lock, measured on the tagging job

Data & AI Foundations Track · 4 teaching days + capstone day · 4 sessions · 4 labs · FND-PRG-105

#### [day1#agenda] One machine under load

*Today*

- **Session 1 · Cores, threads and accelerators**: What a workload asks of a machine, and how a processor and an accelerator differ in what they offer
- **Session 2 · Memory hierarchy and bandwidth**: Caches, main memory and disk: why reading in order is fast and reading at random is slow
- **Session 3 · Storage throughput**: Bytes per second against operations per second: files, the page cache and compression
- **Session 4 · Processes, threads and the global interpreter lock**: Why threads did not speed up the tagging job, and what processes cost

#### [day1#setup-check] Two commands prove the workspace is ready

*Before the first session*

The pre-work built the lab workspace beside the course folder. Inside it:

```bash
# file: terminal
uv sync
uv run lab.py machine
```

- It prints your logical and physical processors, memory and Python version
- **gil_enabled** must say true: the course uses the standard build of Python

- **If it fails.** No workspace: from the course folder run `uv run labs/kit/setup.py`, then `cd ../fnd-prg-105-labs`. Copy `.env.example` to `.env` once. Nothing in this course needs an account until Day 4.

### Session 1: Cores, threads and accelerators

#### [day1#s1] Cores, threads and accelerators

*Session 1*

- Name the four resources a workload can run out of
- Contrast a processor's few fast cores with an accelerator's many simple ones and its separate memory
- Turn a measured run time into a cost on a price sheet

#### [day1#four-resources] Every workload runs out of one of four things first

*The question of the day*

- **Processor.** Instructions to execute. Busy cores near the number of workers.
- **Memory.** Room to hold data, and the speed of reaching it.
- **Storage.** Bytes and operations per second from disk or object storage.
- **Network.** Waiting for another machine to answer.

> **Why it matters.** Buying more of a resource that is not the limit makes the bill bigger and the job no faster.

#### [day1#case-company] The lift maintenance company tags its technicians' notes every night

*The case study*

- A private contractor that services lifts in client buildings of one city; buildings are codes such as `B-0172`
- Technicians write a short note after each visit; the nightly job tags each note with a fault category and hides building access codes
- The operations lead wants the job moved to a capped cloud tenancy, the data protection officer wants the access codes kept where the rules allow, and the finance analyst wants a price

- **All synthetic.** 60,000 notes, a mock parts price API, a local stand-in of the tenancy and the course's own price sheet. People appear only as roles.

#### [day1#cores-and-threads] A core runs one stream of instructions; logical processors share a core

*Inside the processor*

A laptop processor has a few cores, each fast at anything: branches, lookups, text. Many offer two hardware threads per core, so the operating system sees more **logical processors** than cores.

The build laptop of this course reports 12 physical and 14 logical processors, of two kinds: some cores are faster than others.

| Word | Means |
| --- | --- |
| core | a unit that executes instructions |
| logical processor | what the operating system schedules on |
| busy cores | processor seconds divided by wall seconds |

#### [day1#accelerators] An accelerator trades flexibility for many simple units and its own memory

*Accelerators*

- **Processor.**
  - Few cores, each fast at anything
  - Shares the machine's main memory
  - Good at branchy work: parsing, rules, text
- **Accelerator.**
  - Thousands of simple arithmetic units doing the same operation on different numbers
  - Its own memory, separate from the machine's
  - Good at large regular arithmetic: matrix products in a model

> **What goes wrong.** Data must be copied into the accelerator's memory first, and a model that does not fit there does not run there. The training price sheet's g1 machine has one accelerator with 16 GiB and costs ten times an s4.

#### [day1#monitor-row] A monitor's row tells you which resource a run used

*Measure, do not guess*

| The quote-letter job, 20,000 letters | Value |
| --- | --- |
| wall time | 1.27 s |
| processor time | 1.27 s |
| busy cores | 1.00 |
| peak resident memory | 40 MiB |
| read and written | 0 MiB |

- One core fully busy, little memory, no disk: **processor-limited**
- The finance team's job, not the tagging job: lab 1.1 measures that one
- htop, psutil and py-spy all read these counters from the operating system

The build laptop; your machine differs. `labs/_tools/slide_examples.py day1`.

#### [day1#time-is-money] Cost is time multiplied by the rate of the machine you rent

*Every lab ends with a cost*

- **0.0017** SAR: 40 s on an s1, billed as 60 s
- **0.0111** SAR: 400 s on an s1
- **0.0100** SAR: 90 s on an s4

> **Two rules of the price sheet.** Billed per second with a one-minute minimum; the hourly rate grows with the cores. A faster run on a dearer machine can cost more.

#### [day1#check-limit] Which resource limits this run?

*Checkpoint*

**Question:** The company's invoice export runs for 300 s. The monitor shows 7.5 processor seconds, peak memory 90 MiB, 4 MiB read, and the log shows one call to the billing system after each of its 3,000 invoices. What limits it?

- A. The processor: the run takes 300 s of wall time
- B. The network: it waits on 3,000 calls
- C. Storage
- D. Memory

#### [day1#lab-1-1] Profile the tagging job

Lab 1.1 · 35 min

Profile a batch job, then compare threads and processes (part 1 of 4: profile). Measure the nightly job, find the work it repeats for every note, fix it and price both runs

[D1_1.html](https://sdaiaacademy.github.io/fnd-prg-105/labs/D1_1.html)

- [ ] Estimate time, memory and the limit, AI off (5 min)
- [ ] Run the job under the monitor (8 min)
- [ ] Profile it and find the work repeated per note (10 min)
- [ ] Do that work once and run again with the same answers (7 min)
- [ ] Price both runs per month (5 min)
- [ ] ✱ Stretch: Watch the same run with htop or py-spy top and compare what they show with the monitor's row

### Session 2: Memory hierarchy and bandwidth

#### [day1#s2] Memory hierarchy and bandwidth

*Session 2*

- Order the levels of memory by size and by time to reach
- Explain locality and what a cache line brings for free
- Compute bandwidth from a measured time per element

#### [day1#hierarchy] Memory is a ladder: each step down is larger and slower

*The memory hierarchy*

1. **Registers**: a few hundred bytes (inside the core)
2. **Caches**: kilobytes to megabytes (on the processor)
3. **Main memory**: gigabytes (beside the processor)
4. **Local disk**: hundreds of gigabytes (in the machine)
5. **Object storage**: without a practical limit (across the network)

> **The rule.** A program is fast when the data it needs next is already on a high rung.

#### [day1#latency-and-bandwidth] Latency is how long the first byte takes; bandwidth is how fast the rest flows

*Two different speeds*

- **Latency.** The wait for one item that is not close by. It dominates when you fetch many small things from far away.
- **Bandwidth.** Bytes per second once data flows. It dominates when you stream one large thing in order.

> **The same pair everywhere.** Memory, disks and networks all have a latency and a bandwidth. Lab 1.3 meets them in files, Day 3 in an API.

#### [day1#cache-lines] Memory arrives in lines, so the neighbours of what you read come for free

*Locality*

- A read from main memory brings a whole **cache line**, typically 64 bytes: eight 8-byte numbers
- Reading in order uses all eight, and the processor **prefetches** the next lines while you work
- Reading at random uses one number per line and gives the prefetcher nothing to predict

> **What goes wrong.** Code that hops through a large table, following a list of ids, waits on memory at every step even though it computes almost nothing.

#### [day1#rows-and-columns] The same 128 MiB summed by rows or by columns: twenty times apart

*A parallel example*

| Item | Value |
| --- | --- |
| By rows (in order) | 0.020 s |
| By columns (strided) | 0.416 s |

A 4,096 by 4,096 table of 8-byte numbers is stored row after row. Summing a column reads one number, then jumps 32 KiB to the next.

The build laptop; `labs/_tools/slide_examples.py day1`. Your machine differs.

#### [day1#rss] Resident memory is what a process holds in RAM right now

*What the monitor calls memory*

| Measure | Counts | Use it for |
| --- | --- | --- |
| resident set size (RSS) | pages of the process in RAM now | will it fit on the machine? |
| virtual size | everything the process has reserved, touched or not | rarely: it overstates |
| peak RSS | the highest RSS during the run | sizing: the machine must hold the peak |

> **What goes wrong.** Sizing a machine from the memory after the job finished. The peak, often while data is loaded and copied, is what crashes a small machine.

#### [day1#bandwidth-arithmetic] Bandwidth is bytes per element divided by time per element

*From time to bandwidth*

```python
# file: worked example
bytes_per_element = 8          # one float64
ns_per_element = 2.0           # measured
gib_per_s = bytes_per_element / (ns_per_element * 1e-9) / 2**30
# 3.73 GiB per second
```

> **Habit.** Write the units next to every number. Most wrong bandwidths divide by 1,024 once instead of by 2 to the 30th.

#### [day1#check-locality] Why is the second lookup order faster?

*Checkpoint*

**Question:** The parts team looks up 2 million part records in a 400 MiB table in memory. In the order the orders arrived it takes 9 s; sorted by part code first it takes 1.5 s, sorting included. Why?

- A. Sorting removes duplicate lookups
- B. The sorted run reads less from disk
- C. Sorted keys make each comparison cheaper
- D. Neighbouring lookups now share cache lines and the prefetcher can follow them

#### [day1#lab-1-2] The cache cliff

Lab 1.2 · 35 min

Profile a batch job, then compare threads and processes (part 2 of 4: memory). Read arrays in order and shuffled, find the cache cliff and price the reads

[D1_2.html](https://sdaiaacademy.github.io/fnd-prg-105/labs/D1_2.html)

- [ ] Estimate the time per element in order and shuffled, AI off (5 min)
- [ ] Run the sweep over six sizes (10 min)
- [ ] Find the cliff and say which level of memory ran out (8 min)
- [ ] Compute bandwidth in order and shuffled at the largest size (7 min)
- [ ] Price a million million reads of each kind (5 min)
- [ ] ✱ Stretch: Sort the shuffled indices before the gather and measure again

### Session 3: Storage throughput

#### [day1#s3] Storage throughput

*Session 3*

- Tell throughput from per-operation cost in a storage measurement
- Explain why a second read is faster than the first
- Choose a file layout for a batch job from its reads and its bill

#### [day1#throughput-vs-ops] Storage is measured in bytes per second and in operations per second

*Storage has two speeds too*

- **Throughput.** MiB per second while reading or writing one large file in order.
- **Operations.** Opens, reads, writes and closes per second, whatever their size. Each one pays a fixed cost in the operating system.

> **What goes wrong.** A folder of many tiny files is limited by operations, not by bytes: a faster disk barely helps.

#### [day1#many-files] Writing 2,000 price records as 2,000 files took 175 times longer than one file

*A parallel example*

| Item | Value |
| --- | --- |
| 2,000 files | 2.16 s |
| one file | 0.012 s |

The parts team's price list, 132 KiB either way. Every file paid a create, a write and a close.

The build laptop, a Windows file system with security scanning; `labs/_tools/slide_examples.py day1`. Gaps are smaller on most Linux machines.

#### [day1#page-cache] The page cache keeps recently read files in spare memory

*The operating system helps*

1. **1 · First read** from the disk, slow
2. **2 · Kept** the pages stay in free RAM
3. **3 · Second read** from memory, fast

> **For your measurements.** A file you just wrote is in the cache. A benchmark that reads it right away measures memory and the per-file work, not the disk. Say so when you report it.

#### [day1#compression-trade] Compression trades processor time for fewer bytes

*Compression*

**11%** of its size: the price list after gzip (132 KiB to 14 KiB)

- Fewer bytes to store, to send and to pay for
- More processor work to write and to read
- Wins when the link or the disk is slow, or when you pay per byte stored
- Text with a small vocabulary shrinks well; random bytes do not

`labs/_tools/slide_examples.py day1`.

#### [day1#object-storage-bill] Object storage charges for bytes kept and for every request

*The bill of a layout*

| Line of the training price sheet | Price |
| --- | --- |
| storage | 0.09 SAR per GiB-month |
| PUT requests | 0.02 SAR per 1,000 |
| GET requests | 0.004 SAR per 1,000 |

> **What goes wrong.** A layout of one object per record turns every nightly read into millions of requests. Requests are priced per call, whatever their size.

#### [day1#choose-a-layout] Choose a layout from how the data is read, not from how it was written

*Deciding*

- **Read all, in order.** Few large files, compressed. The nightly job's case.
- **Read one record by key.** A database or an index, not a file per record.
- **Read a slice by date.** One file per day or month, so a query skips the rest.

> **A question to ask the owner.** "How is this read, how often, and by whom?" The answer decides the layout and the bill.

#### [day1#check-layout] What will speed up this archive read?

*Checkpoint*

**Question:** The quality team's audit reads 400,000 inspection photos' captions, one 300-byte file each, 120 MB in all. It takes 25 minutes on a disk rated far above 120 MB a minute. What will help most?

- A. Pack the captions into a few large files
- B. A disk with twice the throughput of the current one
- C. Compress each caption file
- D. A machine with more cores

#### [day1#lab-1-3] Three layouts, one dataset

Lab 1.3 · 30 min

Profile a batch job, then compare threads and processes (part 3 of 4: storage). Time three layouts of the notes and price each in object storage

[D1_3.html](https://sdaiaacademy.github.io/fnd-prg-105/labs/D1_3.html)

- [ ] Estimate which layout reads fastest, AI off (4 min)
- [ ] Write the three layouts (6 min)
- [ ] Read each layout back and time it (10 min)
- [ ] Explain the gaps: per-file work and compression (5 min)
- [ ] Price each layout of the archive per month (5 min)
- [ ] ✱ Stretch: Write the small files into one zip archive and time reading it

### Session 4: Processes, threads and the global interpreter lock

#### [day1#s4] Processes, threads and the global interpreter lock

*Session 4*

- Distinguish a process from a thread by memory and scheduling
- Explain the global interpreter lock and when it matters
- Read a speed-up and an efficiency from a measurement table

#### [day1#process-vs-thread] A process has its own memory; threads share their process's memory

*Two ways to run work at once*

|  | Process | Thread |
| --- | --- | --- |
| memory | its own; data is copied between processes | shared with the other threads |
| start-up | a new interpreter: tens of milliseconds | cheap |
| a crash | stays inside the process | takes the process down |
| in Python | runs Python in parallel | takes turns on Python code |

#### [day1#gil] In standard Python, only one thread runs Python code at a time

*The global interpreter lock*

- CPython keeps a **global interpreter lock**: a thread must hold it to execute Python bytecode
- The lock is released while a thread waits for input or output, and by some extensions during heavy work such as hashing or compression
- Since Python 3.13 a separate free-threaded build can run without it; this course uses the standard build

> **So.** Threads help a Python program that waits or calls code that releases the lock. Processes help a Python program that computes.

#### [day1#threads-that-help] Four threads hashed 3.7 times faster; on a Python loop they gave 1.2

*A parallel example*

| Item | Value |
| --- | --- |
| Hashing, 1 thread | 0.23 s |
| Hashing, 4 threads | 0.06 s |
| Python loop, 1 thread | 3.09 s |
| Python loop, 4 threads | 2.53 s |

Eight 32 MiB buffers hashed, and eight pure Python loops; the build laptop; `labs/_tools/slide_examples.py day1`.

#### [day1#pools] A pool hands chunks of work to workers and collects the results

*The tool*

```python
# file: liftlab/jobs.py
from concurrent.futures import ProcessPoolExecutor

def run_processes(notes, workers, chunk=500):
    with ProcessPoolExecutor(max_workers=workers) as ex:
        parts = ex.map(tag_chunk, chunks(notes, chunk))
        return [r for part in parts for r in part]
```

- Swap the class for `ThreadPoolExecutor` and the same code runs threads
- Each chunk is copied to a worker process and each result copied back: the overhead grows with what you send

#### [day1#speedup-terms] Speed-up compares with the serial run; efficiency compares with the ideal

*Reading the table*

```python
# file: definitions
speed_up   = serial_s / wall_s
efficiency = speed_up / workers
busy_cores = processor_s / wall_s
```

- Efficiency 1.0: every worker did a full share
- Below 1: start-up, copying, a serial part, unequal cores, other programs
- A part that cannot be split caps the speed-up however many workers you add

> **Example.** Serial 12 s, 4 workers 4 s: speed-up 3, efficiency 0.75.

#### [day1#parallel-costs] Parallel work buys time, not money

*The bill*

A machine with twice the cores costs twice the rate. With efficiency below 1, the faster run on the bigger machine costs more per night.

> **Choose by the window.** Pay for speed only when the job must finish inside a time window; otherwise run the cheapest configuration that fits.

#### [day1#check-parallel] What explains this measurement table?

*Checkpoint*

**Question:** A pure Python job that scores parts against suppliers: serial 20 s. 4 threads: 21 s, busy cores 1.0. 4 processes: 7 s, busy cores 3.6, peak memory three times the serial run. What explains it?

- A. The machine has only one working core
- B. The processes leaked memory
- C. The lock serialises the threads; the processes run in parallel with copying and start-up overhead
- D. The job waits on input and output

#### [day1#lab-1-4] Threads against processes

Lab 1.4 · 35 min

Profile a batch job, then compare threads and processes (part 4 of 4: compare). Build the measurement table that explains the speed-up and the cost of a night

[D1_4.html](https://sdaiaacademy.github.io/fnd-prg-105/labs/D1_4.html)

- [ ] Estimate the speed-up of 4 threads and 4 processes, AI off (5 min)
- [ ] Run serially and with threads (8 min)
- [ ] Run with processes (8 min)
- [ ] Build the measurement table and explain the speed-up (9 min)
- [ ] Choose the nightly configuration by time and cost (5 min)
- [ ] ✱ Stretch: Change the chunk size of the process pool and see what the overhead costs

#### [day1#wrap-up] Three things to keep

*Day 1*

- **Estimate, then measure.** Write the number first; the gap is what you learn from.
- **Name the limit.** Processor, memory, storage or network, with the counter that shows it.
- **Price it.** Time multiplied by rate. Faster is not always cheaper.

#### [day1#next] Thirty minutes of guided study

*Before Day 2*

- Finish any lab that did not pass its check; `uv run lab.py check 1.4` must say PASS
- Read `data/model_cards.json`: two small model shapes for tomorrow
- Revise powers of two: KiB, MiB, GiB, and 2, 4 and 8 bytes per number

## Day 2: Models in memory, and waiting well

Model weights, number formats, asynchronous waiting and the limit of a workload

#### [day2#title] Models in memory, and waiting well

*SDAIA Academy · Computer Systems and Cloud Essentials for AI Work*

Day 2: Model weights, number formats, asynchronous waiting and the limit of a workload

Data & AI Foundations Track · 4 teaching days + capstone day · 4 sessions · 4 labs · FND-PRG-105

#### [day2#agenda] Models in memory, and waiting well

*Today*

- **Session 1 · Model memory from parameter count and number format**: Counting a model's parameters from its shapes and turning them into bytes
- **Session 2 · Loading weights: what the process really holds**: File size, resident memory, memory mapping and the copy that doubles a model
- **Session 3 · Asynchronous input and output**: Waiting for a network without blocking: the event loop and a limit on concurrency
- **Session 4 · What limits a workload**: Reading a monitor to name the resource that runs out first

#### [day2#review-day1] Which run would you put on the nightly schedule?

*Review of Day 1*

**Question:** A pure Python export runs 8 minutes serially on an s1. With 4 processes on an s4 it runs 3 minutes. Nobody needs it before the next morning. Which do you schedule, by the training price sheet?

- A. 4 processes on the s4: 3 minutes against 8
- B. 4 threads on the s4: four workers for the price of one machine
- C. Serially on the s1: about 0.013 SAR against 0.020 SAR
- D. Either: about 0.013 SAR each way

### Session 1: Model memory from parameter count and number format

#### [day2#s1] Model memory from parameter count and number format

*Session 1*

- Count the parameters of a small transformer from its card
- Convert parameters to bytes at fp32, fp16, int8 and 4-bit formats
- Say whether a model fits a machine's memory with room to run

#### [day2#weights-are-numbers] A model's weights are numbers: count them, then multiply by the bytes per number

*The first estimate*

1. **1 · Parameters** from the model's shapes
2. **2 · Bytes each** from the number format
3. **3 · Weights** parameters x bytes
4. **4 · Machine** weights plus working memory

> **Why first.** It takes a minute with a card and a calculator, and it tells you whether a machine can hold the model before you pay for one.

#### [day2#number-formats] The format decides the bytes per number, and what is lost

*Number formats*

| Format | Bytes | Used for |
| --- | --- | --- |
| fp32, 32-bit floating point | 4 | training, reference results |
| fp16 and bf16, 16-bit floating point | 2 | most inference; bf16 keeps fp32's range |
| int8, 8-bit integers with a scale | 1 | compressed inference |
| 4-bit, with a scale per block | about 0.5 | small machines, some quality lost |

> **Not free.** Fewer bits per number means less precision; how much quality a model keeps at 4 bits is measured per model, not assumed. Depth in DEV-INF-201.

#### [day2#count-model-p] Model P: 5,212,416 parameters, 9.94 MiB at fp16

*A worked example*

| Part of model P | Parameters |
| --- | --- |
| embedding 4,000 x 256 | 1,024,000 |
| each layer: 4 x 256 x 256 + 3 x 256 x 688 + 2 x 256 | 791,040 |
| 4 layers | 3,164,160 |
| final norm | 256 |
| output head 4,000 x 256 | 1,024,000 |
| total | 5,212,416 |

- fp32: x 4 bytes = 19.88 MiB
- fp16: x 2 bytes = 9.94 MiB
- int8: 4.97 MiB

Model P is a teaching shape, not one of the lab's cards; `labs/_tools/slide_examples.py day2`.

#### [day2#working-memory] A running model needs working memory and a runtime beside its weights

*More than the weights*

- Intermediate results of each step, and for text generation a cache of what was already read
- The runtime itself and the operating system
- The course's rule of thumb: weights x 1.2, plus 1 GiB

> **A rule of thumb, not a law.** Long inputs and many requests at once grow the working memory far beyond 20%. Measure it before you rely on it; DEV-INF-201 sizes it properly.

#### [day2#accelerator-memory] On an accelerator, the model must fit in the accelerator's own memory

*On an accelerator*

- **The rule.** Weights plus working memory must fit in the accelerator's memory, not the machine's. A model that does not fit is split, offloaded or not run.
- **On the price sheet.** g1: one accelerator with 16 GiB, 32 GiB of machine memory, 4.00 SAR an hour, Region A only.

> **Ask first.** Does the job need an accelerator at all? A small model over 1,200 short notes may finish on processors before an accelerator machine has started.

#### [day2#check-model-memory] How much memory do the weights need?

*Checkpoint*

**Question:** A model card says 1.5 billion parameters, stored at fp16. Roughly how much memory do the weights alone take?

- A. About 2.8 GiB
- B. About 5.6 GiB
- C. About 1.4 GiB
- D. About 1.5 GB

#### [day2#lab-2-1] Estimate two models at two formats

Lab 2.1 · 35 min

Estimate, then measure, the memory to load small models at two number formats (part 1 of 2: estimate). Count two synthetic models' parameters and size them at fp32 and fp16

[D2_1.html](https://sdaiaacademy.github.io/fnd-prg-105/labs/D2_1.html)

- [ ] Count model S's parameters by hand, AI off (10 min)
- [ ] Write the parameter counter and compare (10 min)
- [ ] Convert to memory at four formats (5 min)
- [ ] Check which machine holds each model (5 min)
- [ ] Price the cheapest machine for each (5 min)
- [ ] ✱ Stretch: Count what tying the input and output embeddings saves

### Session 2: Loading weights: what the process really holds

#### [day2#s2] Loading weights: what the process really holds

*Session 2*

- Measure the resident memory a load adds
- Explain memory mapping and why untouched pages cost nothing yet
- Find a hidden conversion that doubles memory

#### [day2#file-size-first] The file's size is the first estimate of what the weights take in memory

*From estimate to measurement*

- A weight file is a short header and then the numbers, in the format they are stored in
- Loaded as stored, the weights take about the file's size in resident memory
- Anything more is a copy, a conversion or working memory: each has a cause you can find

> **The measurement.** Resident memory just before and just after the load, in a fresh process, so that nothing else is mixed in.

#### [day2#conversion-copies] Converting on load builds a second array beside the first

*A parallel example*

| Item | Value |
| --- | --- |
| Price matrix file, float64 | 305 MiB |
| Added by loading it | 305 MiB |
| Added by astype(float32) | 153 MiB more |

The parts team's 2,000 by 20,000 price matrix. After the conversion the process holds both arrays until the first is released.

The build laptop; `labs/_tools/slide_examples.py day2`.

#### [day2#memory-map] A memory map makes a file look like an array and reads pages only when touched

*Memory maps*

```python
# file: python
import numpy as np
w = np.load("prices.npy", mmap_mode="r")
# resident memory: +0.1 MiB
total = float(w.sum())
# now every page has been read
```

- Mapping is almost free; touching reads the pages from disk or the page cache
- Several processes mapping one file share the same pages
- Runtimes for small models use this to start quickly

#### [day2#peak-during-load] During a conversion both copies exist, so the peak is higher than the end

*Peak, not end*

1. **1 · Read** the stored copy arrives
2. **2 · Convert** the new copy is built: both are held
3. **3 · Release** the stored copy is freed

> **What goes wrong.** A machine sized for the end state fails at step 2. Size for the peak.

#### [day2#loading-is-storage] Loading weights is a storage workload first, then a memory one

*Time to load*

| Where the file is read from | What limits the load |
| --- | --- |
| a fresh machine's disk | the disk's throughput |
| object storage | the network and the store, per request and per byte |
| the page cache, a second time | copying in memory: fast |

> **For your measurements.** A load right after writing the file comes from the page cache. Report it as such; a cold start on a cloud machine is slower.

#### [day2#fresh-process] Measure each load in a fresh process

*Method*

- A process rarely gives freed memory back to the system at once, so a second load in the same process is measured against a memory that already grew
- A fresh process per measurement starts from the same baseline every time
- Record the file, the way of loading, the format in memory and the memory added

#### [day2#check-load] Why did loading this file add twice its size?

*Checkpoint*

**Question:** A 600 MiB file of int8 weights adds 1,200 MiB of resident memory when the team's script loads it. The file has no padding. What is the likely cause?

- A. The page cache holds a second copy of the whole weight file
- B. The script uses a memory map
- C. Working memory is always as large as the weights
- D. It converts the weights to a two-byte format on load

#### [day2#lab-2-2] Measure the load

Lab 2.2 · 35 min

Estimate, then measure, the memory to load small models at two number formats (part 2 of 2: measure). Load locally written weights four ways, find the hidden conversion and compare with your estimate

[D2_2.html](https://sdaiaacademy.github.io/fnd-prg-105/labs/D2_2.html)

- [ ] Predict the memory of loading model S at fp16, AI off (5 min)
- [ ] Write the weight files (5 min)
- [ ] Measure four ways of loading (10 min)
- [ ] Fix the loader's conversion and measure again (8 min)
- [ ] Price the machine each loader needs (7 min)
- [ ] ✱ Stretch: Measure peak memory during the load, not only after it

### Session 3: Asynchronous input and output

#### [day2#s3] Asynchronous input and output

*Session 3*

- Explain why waiting on a network leaves the processor idle
- Overlap many waits with an event loop and a semaphore
- Pick a concurrency limit a server can bear

#### [day2#waiting-is-idle] A program waiting for an answer leaves its processor idle

*Input and output*

A call to another machine is mostly waiting: for the request to travel, for the other side to work, for the answer to return. The processor has nothing to do meanwhile.

The invoice export of Day 1's checkpoint: 300 seconds of wall time, 7.5 of processor.

**0.025** busy cores while waiting on 3,000 calls

#### [day2#blocking] A blocking call holds the program until its answer arrives

*Blocking calls*

**Call 1** send, wait, receive → **Call 2** send, wait, receive → **Call 3** send, wait, receive

Total time is the sum of the waits. A hundred waits of 0.1 s took 10.06 s.

The build laptop; `labs/_tools/slide_examples.py day2`.

#### [day2#event-loop] An event loop runs other tasks while one waits: a hundred waits in 0.13 s

*The event loop*

```python
# file: python
import asyncio

async def lookup(i):
    await asyncio.sleep(0.1)     # gives the loop back while waiting
    return i

async def all_at_once():
    return await asyncio.gather(*(lookup(i) for i in range(100)))

asyncio.run(all_at_once())       # 0.13 s, against 10.06 s one after another
```

#### [day2#semaphore] A semaphore caps how many calls are in flight at once

*A limit on calls in flight*

```python
# file: python
gate = asyncio.Semaphore(10)

async def careful_lookup(i):
    async with gate:              # at most 10 tasks inside at once
        await asyncio.sleep(0.1)
    return i
```

- Without a limit, a thousand tasks open a thousand connections at once
- With a limit, the waits overlap and the server sees a steady load

#### [day2#choose-concurrency] Choose the tool by what the program waits for

*Choosing*

| The program mostly | Use | Because |
| --- | --- | --- |
| computes in Python | processes | each has its own interpreter lock |
| waits on many calls | asyncio, or threads | the waits overlap; a waiting thread releases the lock |
| calls a library that releases the lock | threads | shared memory, real parallelism |
| does one thing at a time, quickly | nothing | the overhead would cost more |

#### [day2#limit-is-a-promise] A concurrency limit is a promise to the people who run the server

*Responsibility*

- Every call in flight is work on someone else's machine
- Agree the limit with the API's owner, and stay under it
- Day 3 meets servers that enforce their limit with refusals

> **What goes wrong.** A client that opens hundreds of connections looks like an attack, and may be blocked for everyone in the company.

#### [day2#overlap-saves-time] Overlapping waits saves machine time, not calls

*The bill*

A priced API charges per call, whatever your concurrency. Overlap shortens the run, so the machine costs less; the calls cost the same.

> **So.** To cut a per-call bill, make fewer calls: cache answers that do not change, and ask for many items in one call when the API allows it.

#### [day2#check-async] What will make this refresh faster?

*Checkpoint*

**Question:** A script checks 1,000 building alarms through a status service. Each call waits about 0.2 s for its answer; the run takes 205 s with 0.04 busy cores. The service allows 25 calls in flight. What helps most?

- A. A machine with more cores
- B. Asynchronous calls with a limit of 25
- C. One process per call
- D. Asynchronous calls with no limit on how many are open

#### [day2#lab-2-3] Overlap the waiting

Lab 2.3 · 30 min

Addition to the catalog's lab list. Fetch 200 prices one after another, then with asyncio and a limit, and price a night of each

[D2_3.html](https://sdaiaacademy.github.io/fnd-prg-105/labs/D2_3.html)

- [ ] Estimate both times, AI off (4 min)
- [ ] Start the mock API in a second terminal (3 min)
- [ ] Run the sequential fetch (5 min)
- [ ] Write the asynchronous fetch with a limit (10 min)
- [ ] Compare limits and price a night (8 min)
- [ ] ✱ Stretch: Do the same with a pool of 20 threads and compare memory

### Session 4: What limits a workload

#### [day2#s4] What limits a workload

*Session 4*

- Name the evidence that points to each limit
- Treat loading model weights as storage, then memory
- Defend a limit with numbers, not a feeling

#### [day2#four-signatures] Each limit leaves its own signature in the counters

*Reading a monitor*

| Limit | Busy cores | Other evidence |
| --- | --- | --- |
| processor | near the number of workers | time grows with the work, not with the data's size on disk |
| memory | near the workers, yet slow | large resident memory; time per item far above the in-order time |
| storage | well below one | many files or bytes read; time per file or per MiB |
| network | well below one | calls in the log; time per call near the other side's latency |

#### [day2#busy-cores-separate] Busy cores separate computing from waiting

*The first question*

- **Near one per worker.** The program computes or reaches memory. Look next at the time per item.
- **Well below one.** The program waits: on files, on a disk, on another machine. Look next at what it waits for.

#### [day2#time-per-item] Time per item separates waiting on memory from arithmetic

*The second question*

Day 1's rows-and-columns example: the same additions, 0.020 s by rows and 0.416 s by columns. Both kept a core busy; only the time per number showed the waiting on memory.

> **Habit.** Compare the time per item with the same work in order. A large ratio is memory; a small one is arithmetic.

#### [day2#weights-two-limits] Loading weights meets storage first, and memory decides whether it fits at all

*Model weights*

- Time to load follows the read speed of where the file is: disk, object storage or page cache
- Whether the load succeeds follows the memory: weights in their format, plus any copy
- Name the limit you are asked about: speed of loading, or ability to load

#### [day2#limit-with-number] Write the limit with the number that shows it

*Writing it down*

- **Weak.** "The invoice export is slow because of the network."
- **Strong.** "Network: 0.025 busy cores over 300 s, 3,000 calls in the log at about 0.1 s each; 4 MiB read."

> **Why it matters.** A sentence with its number can be checked by someone else and compared after a change. That is the evidence the outcome asks for.

#### [day2#check-workload] What limits the route planner's nightly pass?

*Checkpoint*

**Question:** For 5 million planned visits, the route planner follows links from building to lift to part through a 9 GiB index loaded at the start. Busy cores 1.0; each hop takes about 110 ns, a pass in stored order 3 ns a record. No disk reads after the start. What limits it?

- A. The processor's arithmetic on each record
- B. Storage
- C. Memory: each hop waits on main memory
- D. The network

#### [day2#lab-2-4] Name the limit of four workloads

Lab 2.4 · 35 min

Addition to the catalog's lab list. Name the limit of four workloads from their cards, then confirm each with a monitor and a cost

[D2_4.html](https://sdaiaacademy.github.io/fnd-prg-105/labs/D2_4.html)

- [ ] Name each limit from the cards, AI off (8 min)
- [ ] Run the four small workloads under the monitor (12 min)
- [ ] Write each limit with its evidence (10 min)
- [ ] Price a night of each (5 min)
- [ ] ✱ Stretch: Make one workload change its limit, and show it

#### [day2#wrap-up] Three things to keep

*Day 2*

- **Parameters x bytes.** Then working memory and a runtime: estimate before you load.
- **Peak, copies, maps.** What a process holds is a choice: keep the stored format.
- **Name the limit with a number.** Busy cores first, then time per item, then what it waits for.

#### [day2#next] Thirty minutes of guided study

*Before Day 3*

- Finish any lab whose check does not say PASS
- Run `uv run python -m liftlab.mockapi --profile flaky` and read its first lines: the failures tomorrow's client must survive
- Read `data/trace_3_2.txt` once, without labelling it yet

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

## Day 4: Containers and the cloud

An image, a region, a role and a bill: the batch job in a capped tenancy

#### [day4#title] Containers and the cloud

*SDAIA Academy · Computer Systems and Cloud Essentials for AI Work*

Day 4: An image, a region, a role and a bill: the batch job in a capped tenancy

Data & AI Foundations Track · 4 teaching days + capstone day · 4 sessions · 4 labs · FND-PRG-105

#### [day4#agenda] Containers and the cloud

*Today*

- **Session 1 · Pushing an image to a registry and running it remotely**: An image is the job and its environment; a registry is where the machine fetches it
- **Session 2 · Compute, object storage and managed services; regions and residency**: Where the job runs and where its data may live
- **Session 3 · Identity, roles and least privilege**: A role that can do exactly what the job needs, and nothing it does not
- **Session 4 · Cost basics, idle resources and teardown**: Pricing units, what idle things cost, budgets and the record that nothing is left

#### [day4#review-day3] What should the client do next?

*Review of Day 3*

**Question:** The client of the inspection-booking service gets `HTTP/1.1 429 Too Many Requests` with `Retry-After: 4` on its third attempt. Its own back-off would wait 0.8 s. What should it do?

- A. Wait 0.8 s, as its own back-off says
- B. Wait 4 s, then retry
- C. Stop and report it as a client error
- D. Open a second connection and retry there at once

### Session 1: Pushing an image to a registry and running it remotely

#### [day4#s1] Pushing an image to a registry and running it remotely

*Session 1*

- Complete a container file and keep secrets and data out of the image
- Tell a tag, which can move, from a digest, which cannot
- Push an image and run it on a remote machine under a role

#### [day4#image-what] An image is the job and everything it needs to run, frozen into layers

*What an image is*

1. **Base** an operating system and Python, from a version tag
2. **Dependencies** what the job imports
3. **Code** the job's own files

- A **container** is an image running: the same files on any machine with an engine
- The **container file** lists the steps; FND-PRG-102 wrote one, today we ship it

#### [day4#tag-digest] A tag is a name that can move; a digest is a fingerprint of the bytes

*Tag and digest*

| Context of the quote job | Digest, first 12 characters |
| --- | --- |
| `quote job, build 1` | `9a170f4d495c` |
| `quote job, build 1 ` (one more space) | `c0cf7e780ed6` |

- Push again under `quotes:1` and the tag points to the new bytes
- The digest names exactly what ran: log it, and pin by it when it matters

SHA-256 of two strings; `labs/_tools/slide_examples.py day4`.

#### [day4#ignore] Everything in the build folder goes into the image unless an ignore file keeps it out

*What stays out*

- **Never in an image.** Secrets (`.env`, keys), data of any class above public, caches, test copies.
- **How.** A `.containerignore` (Docker reads `.dockerignore`) beside the container file, one pattern per line.

> **A pushed image is a copy.** Anyone who can pull it can read every file in it, and the registry keeps it until someone deletes it.

#### [day4#run-remote] The machine pulls the image from the registry and runs it under a role

*Running it remotely*

1. **1 · Build** the container file into an image
2. **2 · Push** to the tenancy's registry
3. **3 · Run** a machine pulls it and starts it with its role
4. **4 · Log** the digest, the exit code, the seconds

> **Takeaway.** The machine runs what was pushed, not what is in your folder now.

#### [day4#registry-cost] A registry bills by the GiB-month, for every image it keeps

*What an image costs*

| Image | A month in the registry, SAR |
| --- | --- |
| 50 MiB | 0.0195 |
| 500 MiB | 0.1953 |
| 2 GiB | 0.80 |

The course's training price sheet, 0.40 SAR per GiB-month; `labs/_tools/slide_examples.py day4`.

#### [day4#check-image] What do you tell the auditor?

*Checkpoint*

**Question:** The quote job ran last Tuesday from `quotes:1`. Since then the team pushed `quotes:1` twice more. An auditor asks which code produced Tuesday's letters. What answers it?

- A. The image tagged `quotes:1` in the registry today
- B. The job's folder on the developer's laptop
- C. The newest image built before Tuesday
- D. The digest written in Tuesday's run log

#### [day4#lab-4-1] Package the job

Lab 4.1 · 35 min

A containerised cloud batch job with a least-privilege role, then teardown (part 1 of 4: image). Build the job's image, push it, run it on a machine and tear down with a record

[D4_1.html](https://sdaiaacademy.github.io/fnd-prg-105/labs/D4_1.html)

- [ ] Estimate the image's size and its monthly cost, AI off (5 min)
- [ ] Complete the container file and push the job as it is (8 min)
- [ ] Write the ignore file, push again and watch the tag move (8 min)
- [ ] Run the image on a machine; read the digest (7 min)
- [ ] Tear down, record and price (7 min)
- [ ] ✱ Stretch: Build the same container file with Podman or Docker and run tag_job.py --self-test inside it

### Session 2: Compute, object storage and managed services; regions and residency

#### [day4#s2] Compute, object storage and managed services; regions and residency

*Session 2*

- Contrast a virtual machine, object storage and a managed service
- Treat classification and residency as inputs to placement
- Split the duties of provider and customer

#### [day4#three-primitives] Compute, storage and managed services differ in what you look after

*Cloud primitives*

| Primitive | You get | You still look after |
| --- | --- | --- |
| Virtual machine | processors, memory, a disk, by the second | the system, its updates, turning it off |
| Object storage | buckets of objects, by the GiB-month | who may read, where it is, how long it stays |
| Managed service | a database, a queue, a model endpoint | your data in it, access, the bill |

#### [day4#object-storage] A bucket holds objects by key; a prefix is only the start of a key

*Object storage*

```text
# file: keys
quotes-a/open/Q-000102.json
quotes-a/open/Q-000103.json
quotes-a/letters/Q-000102.txt
```

- No folders: `open/` is a prefix that roles and lists can target
- Billed by the bytes kept per month and by the number of requests

#### [day4#regions] A region is where the data physically sits, and the price differs by region

*Regions*

| The inspection-photo archive, 40 GiB | SAR |
| --- | --- |
| a month in Region A (in the Kingdom) | 3.60 |
| a month in Region B (outside the Kingdom) | 3.06 |
| copying it out of its region once | 14.00 |

The course's training price sheet; `labs/_tools/slide_examples.py day4`.

#### [day4#classification] The data's class decides where a job may run, before the price does

*Classification as an input*

- The national Data Classification Policy has four levels: **Top Secret, Secret, Restricted, Public**
- Data that mixes levels takes the highest of them (its Principle 4)
- It is written for public entities

- **In the case.** The company, a private contractor, adopted the four names by its own rule: notes with building access codes are restricted and stay in Region A.

National Data Management Office: Data Classification Policy (in course sources). The company's rule is the course's own.

#### [day4#residency] Personal data outside the Kingdom is a question for the data protection officer first

*Residency*

- The Personal Data Protection Law and its Regulation on Personal Data Transfer Outside the Kingdom govern such transfers
- A pseudonym the company can link to a person, such as a technician code, may still be personal data
- Ask before the placement, not after the bill

Both texts are in the course sources; read them there, not in a summary.

#### [day4#shared-responsibility] The provider secures the cloud; the customer secures what it puts in it

*Shared responsibility*

- **The provider.** Buildings, hardware, the network between regions, the service software it runs.
- **The company.** Its data and its class, who may reach it, its keys, the region it chose, what it leaves running.

#### [day4#check-place] Where may this dataset go?

*Checkpoint*

**Question:** Under the lift company's rule, a file of 9,000 inspection results names one building per row; 300 rows also hold an access code. Region B is 15% cheaper. Where may it be stored?

- A. Region A, private bucket: it is restricted as a whole
- B. Region B for the 8,700 rows without a code
- C. Region B, since the saving is 15%
- D. Region A, in the public bucket that is shared with clients

#### [day4#lab-4-2] Place the data

Lab 4.2 · 35 min

A containerised cloud batch job with a least-privilege role, then teardown (part 2 of 4: placement). Place a synthetic restricted dataset in a permitted region, record why and tear down

[D4_2.html](https://sdaiaacademy.github.io/fnd-prg-105/labs/D4_2.html)

- [ ] Classify three datasets and pick regions, AI off (5 min)
- [ ] Read the placement rule and the starting plan (5 min)
- [ ] Run the plan, read the refusals and fix it (10 min)
- [ ] Record each placement and why (8 min)
- [ ] Price the placements, tear down and record (7 min)
- [ ] ✱ Stretch: Price a monthly copy of the public counts to Region B, transfer included

### Session 3: Identity, roles and least privilege

#### [day4#s3] Identity, roles and least privilege

*Session 3*

- Read a policy: principal, action, resource, effect
- Write a minimal policy and test it in simulation
- Protect keys and split duties between people and roles

#### [day4#principals] Every call is made by a principal, and a role says what that principal may do

*Identity*

1. **Principal** a person or a machine
2. **Role** given to the principal
3. **Policy** statements of effect, action, resource

A machine running the job takes the job's role: the job itself holds no key.

#### [day4#policy-anatomy] A statement allows or denies actions on resources

*A policy*

```json
// file: quote-role.json
{"statements": [
  {"effect": "allow", "actions": ["object:get", "object:list"], "resources": ["quotes-a/open/*"]},
  {"effect": "allow", "actions": ["object:put"], "resources": ["quotes-a/letters/*"]},
  {"effect": "deny",  "actions": ["object:delete"], "resources": ["quotes-a/*"]}
]}
```

#### [day4#evaluation] Deny by default; an explicit deny beats any allow

*How it is decided*

| Action | Resource | Decision |
| --- | --- | --- |
| object:get | quotes-a/open/Q-000102.json | allow |
| object:put | quotes-a/open/Q-000102.json | deny |
| object:put | quotes-a/letters/Q-000102.txt | allow |
| object:delete | quotes-a/letters/Q-000102.txt | deny |
| object:get | lift-notes-a/notes/part-000.jsonl | deny |

The quote job's role evaluated by the stand-in's rule; `labs/_tools/slide_examples.py day4`.

#### [day4#least-privilege] Grant the narrowest action on the narrowest resource that lets the job finish

*Least privilege*

- **Too wide.** `"actions": ["*"], "resources": ["*"]`: one bug or one stolen role reaches every bucket and every action.
- **Narrow.** One statement per need, on a prefix: what the job reads, what it writes, and nothing it never does.

> **The usual path.** A wide role "to get it working", never narrowed afterwards.

#### [day4#simulate] Simulate a policy against what must be allowed and what must be denied

*Test before attaching*

- Must allow: each need of the job, one test each
- Must deny: deleting input, other teams' buckets, changing roles
- Then run the job: a denial in the log names what is missing, or what the job should not do

#### [day4#keys-roles] Machines get roles; people's keys live in a secret store and are rotated

*Keys*

- No key in an image, a log or a chat
- A leaked key is rotated first, then the history cleaned (FND-PRG-102)
- The company's rule for assistants: only Public data goes into a generative AI tool

#### [day4#segregation] The one who writes a role is not the one who approves the data, and the job changes neither

*Segregation of duties*

| Role | Does | Never does |
| --- | --- | --- |
| Platform engineer | writes roles, creates buckets, runs retention | approves placements |
| Data protection officer | classifies, approves placements | writes roles |
| The job's role | reads input, writes output | deletes data, changes any role |
| Finance analyst | reads the meter, sets budgets | creates resources |

#### [day4#check-role] The job was denied. What now?

*Checkpoint*

**Question:** The quote job, under the role on the policy slide, ends with "denied: object:delete on quotes-a/open/Q-000102.json" after writing every letter. What is the right next step?

- A. Add object:delete on `quotes-a/*` to the role
- B. Run the job with the wide first-draft role
- C. Remove the delete from the job; old quotes go by a retention rule run under another role
- D. Delete the deny statement so the allow applies

#### [day4#lab-4-3] A role with only what the job needs

Lab 4.3 · 30 min

A containerised cloud batch job with a least-privilege role, then teardown (part 3 of 4: role). Write the minimal policy, run the job under it and tear down with a record

[D4_3.html](https://sdaiaacademy.github.io/fnd-prg-105/labs/D4_3.html)

- [ ] List the actions the job needs, AI off (4 min)
- [ ] Simulate the wide policy against the tests (4 min)
- [ ] Write the minimal policy and add the tests it must pass (10 min)
- [ ] Run the job with the role and read the denial (7 min)
- [ ] Tear down, record and price the runs (5 min)
- [ ] ✱ Stretch: Add an explicit deny that would survive a later wide allow

### Session 4: Cost basics, idle resources and teardown

#### [day4#s4] Cost basics, idle resources and teardown

*Session 4*

- Price compute, storage, transfer and tokens in their units
- Find and price idle resources
- Write a teardown record and a budget guard

#### [day4#pricing-units] Each resource is billed in its own unit

*Pricing units*

| Resource | Unit on the training price sheet |
| --- | --- |
| Compute | per hour, billed by the second, one-minute minimum |
| Disks and object storage | per GiB-month |
| Requests | per 1,000 puts or gets |
| Transfer out of a region | per GiB |
| A hosted model | per 1,000 tokens in, and per 1,000 out |

#### [day4#minimum] Under the minimum, a faster job costs the same

*Small jobs*

| An s2 run of | SAR |
| --- | --- |
| 90 s | 0.0050 |
| 20 s | 0.0033 |

The course's training price sheet, 0.20 SAR an hour and a 60 s minimum; `labs/_tools/slide_examples.py day4`.

#### [day4#idle] What is left running costs more than what runs

*Idle resources*

- **An accelerator machine forgotten.** A g1 left from a Thursday evening run to Sunday morning, 60 hours: **240.00 SAR**. A month: 2,920.00 SAR.
- **The usual leftovers.** Stopped jobs with machines still on, unattached disks, old images, buckets of exports nobody owns.

The course's training price sheet, g1 at 4.00 SAR an hour; `labs/_tools/slide_examples.py day4`.

#### [day4#budgets] An alert tells you, a cap stops the tenancy, a guard stops a run before it starts

*Budgets*

- **Alert.** A message at a share of the budget; nothing stops.
- **Cap.** The tenancy refuses new resources past it.
- **Guard.** Your job checks spent plus its estimate first.

> **Spent stays spent.** Deleting a resource stops its cost; it does not refund what it already cost.

#### [day4#teardown] A teardown record shows what was deleted, what it cost and that nothing remains

*Teardown*

```json
// file: teardown.json
{"deleted": [{"name": "quote-vm", "kind": "vm", "hours": 0.031, "cost_sar": 0.0062}, ...],
 "remaining": [],
 "total_cost_sar": 0.0071}
```

- Then look again: an empty inventory is the proof, not the command
- The course's pass rule asks for one for every cloud lab

#### [day4#tokens] A hosted model bills tokens; a model you run bills machine time

*Towards the capstone*

3,000 quotes summarised by a hosted model, 250 tokens in and 20 out each: **1.86 SAR** on the training price sheet.

The course's training price sheet; `labs/_tools/slide_examples.py day4`.

#### [day4#check-cost] Where does the money go?

*Checkpoint*

**Question:** The quote job runs 40 s a night on an s2 (one-minute minimum, 0.20 SAR an hour). Beside it, an s4 in Region A (0.40 SAR an hour) has been idle for a month. Which is the larger monthly cost?

- A. The quote job, because it runs every night
- B. The idle s4, by more than two thousand times
- C. Neither: an idle machine is not billed
- D. They are about the same once the minimum is counted

#### [day4#lab-4-4] Run, price and tear down

Lab 4.4 · 35 min

A containerised cloud batch job with a least-privilege role, then teardown (part 4 of 4: run and teardown). Find idle leftovers, run under a budget guard, tear down and start the capstone sizing

[D4_4.html](https://sdaiaacademy.github.io/fnd-prg-105/labs/D4_4.html)

- [ ] Estimate the night's cost and the leftovers' monthly cost, AI off (5 min)
- [ ] Find and price the idle leftovers (8 min)
- [ ] Run the night end to end under the budget guard (10 min)
- [ ] Tear down everything and record (7 min)
- [ ] Price the night from the meter and open your capstone sizing note (5 min)
- [ ] ✱ Stretch: Set the guard from the tenancy's cap and show it stopping a run

#### [day4#wrap-up] Three things to keep

*Day 4*

- **By digest.** An image holds only what the job needs; the run log names the digest that ran.
- **Class first.** The data's class decides the region and the bucket; the role allows only what the job does.
- **Nothing left.** Price what runs, find what idles, and end with an empty inventory and a record.

#### [day4#next] Two hours of guided preparation

*Before the capstone day*

- Finish any Day 4 lab whose check does not say PASS, with its teardown record
- Read `capstone/BRIEF.md`; measure a sample with `run_batch.py --limit 50` and draft `sizing_note.md`
- Commit the sizing note before any full run: the timestamps are inspected

## Capstone: Capstone: size, price and run a batch inference job

Ten-minute defences: six minutes of talk, four of questions, including a re-estimate for a model size the assessor chooses

#### [capstone#title] Capstone: size, price and run a batch inference job

*SDAIA Academy · Computer Systems and Cloud Essentials for AI Work*

Capstone: Ten-minute defences: six minutes of talk, four of questions, including a re-estimate for a model size the assessor chooses

Data & AI Foundations Track · 4 teaching days + capstone day · 6 min talk and demo · 4 min Q&A · FND-PRG-105

#### [capstone#agenda] How the day runs

*Capstone day*

- **The estimation check and the brief**: on paper and AI-off, then the opening: the budget, the rules, the rubric
- **Size, run and compare**: the run against your sizing note, peer review of the notes, the room's cost comparison
- **Defences, review and closing**: teardown verified, ten-minute defences in two panels, the trainer's review, the follow-up task

#### [capstone#estimation-check] The estimation check · 30 minutes

*Supervised, AI off*

Memory, time and cost, estimated on paper. A calculator is allowed; notes, assistants and the workspace are not.

#### [capstone#brief] Size, price and run a batch inference job, then defend it

*The brief*

- A small open-weight model over 1,200 unseen synthetic notes
- A budget of **5.00 SAR** on the training price sheet, rehearsals included
- The sizing note committed **before** the full run
- Quality of the tags is not assessed; time, memory and cost are

- **AI policy.** AI-full for capstone scripts, defended live. The re-estimate in the defence is AI-off. Only synthetic data goes into an assistant.

#### [capstone#rubric] The rubric

*How the sizing note and cost comparison are scored (30% of the course)*

| Item | Value |
| --- | --- |
| Sizing note written before the run | 25% |
| Run logs: timestamped, complete, matching the plan | 20% |
| Measured cost set against the estimate | 20% |
| The gap explained, each cause with its number | 20% |
| Placement and teardown | 15% |

> **A gap is not a failure.** An estimate that missed by a factor of three, with the cause found and measured, scores better than one that matched by luck.

#### [capstone#authenticity] The logs and the defence show the work is yours

*Authenticity*

Timestamped run logs are inspected; in the defence the participant re-estimates memory and cost for a model size the assessor chooses.

- A sizing note committed after the run, or a log that does not match the summary, is a finding
- The re-estimate is aloud, without an assistant: parameters, number format, memory, time, cost

#### [capstone#format] 10 minutes for each defence: six of talk, four of questions

*Format*

- **1 · The plan.** The sizing note: memory, time, cost, machine and region, and why.
- **2 · The run.** The logs and the measured cost against the estimate. Show the numbers, not the code.
- **3 · The gap.** Each difference and its cause, then placement and teardown.

> **Then four minutes of questions,** including the assessor's model size for a re-estimate aloud. During peer review earlier, everyone wrote one strength, one question and one suggestion on two sizing notes.

#### [capstone#running-order] Who defends when

*Running order*

| # | Participant | Model and machine |
| --- | --- | --- |
| 1 |  |  |
| 2 |  |  |
| 3 |  |  |
| 4 |  |  |
| 5 |  |  |
| 6 |  |  |
| 7 |  |  |
| 8 |  |  |

#### [capstone#final-prep] Teardown verified · 25 minutes

*Before the first defence*

Tear everything down, show an empty inventory and commit the record. Then rehearse your six minutes once.

#### [capstone#now-presenting] Talk

*Now defending*

##### Questions and the re-estimate

#### [capstone#review] What the defences showed

*Trainer review*

- **Strongest patterns.** What several sizing notes got right.
- **Common gaps.** What most estimates missed, and why.
- **One surprise.** Something nobody expected.

#### [capstone#follow-up] Repeat the run with one change and report its effect on time and cost

*The tracked follow-up task*

- One change: the number format, the machine size, the concurrency, the tokens or the model
- Predict first, then measure, in `follow_up.md`
- Same budget rules, same teardown record

#### [capstone#what-next] Keep going

*After the course*

- **Your repository stays yours:** keep the logs and the record with it
- **Next Academy courses:** DEV-OPS-201 Deploying AI Services: Containers, Serving and Monitoring; DEV-INF-201 Machine Learning Systems on One Machine; DEV-INF-302 AI Infrastructure and Capacity Planning

#### [capstone#thanks] Thank you

*SDAIA Academy*

Computer Systems and Cloud Essentials for AI Work
