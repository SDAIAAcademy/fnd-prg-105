---
course: "Computer Systems and Cloud Essentials for AI Work"
code: "FND-PRG-105"
version: "2027.1.0"
deck: "day2"
day: 2
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/fnd-prg-105/slides/day2.html"
---

# Computer Systems and Cloud Essentials for AI Work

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
