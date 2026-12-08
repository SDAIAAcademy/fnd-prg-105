---
course: "Computer Systems and Cloud Essentials for AI Work"
code: "FND-PRG-105"
version: "2027.1.0"
deck: "day4"
day: 4
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/fnd-prg-105/slides/day4.html"
---

# Computer Systems and Cloud Essentials for AI Work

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
