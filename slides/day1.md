---
course: "Computer Systems and Cloud Essentials for AI Work"
code: "FND-PRG-105"
version: "2027.1.0"
deck: "day1"
day: 1
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/fnd-prg-105/slides/day1.html"
---

# Computer Systems and Cloud Essentials for AI Work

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
