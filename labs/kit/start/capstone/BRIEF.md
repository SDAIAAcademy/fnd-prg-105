# Capstone brief · size, price and run a batch inference job

The operations lead of the lift maintenance company asks whether a small open-weight model,
run in the company's capped training tenancy, could tag the technicians' visit notes in place of
the keyword job. Before anyone runs it, the finance analyst wants a price, and the data
protection officer wants to know where the notes will be. Your task: size, price and run a
batch inference job with a small open-weight model over synthetic text, and defend it in ten
minutes.

## What you are given

- 1,200 unseen synthetic visit notes: `data/notes_capstone.jsonl` in the workspace. They hold
  building codes, so under the company's rule (lab 4.2) they are restricted.
- A budget of 5.00 SAR on the training price sheet (`data/price_sheet.json`), for everything:
  machines, storage and any rehearsal runs.
- `run_batch.py`: a runner that sends each note to a local model runtime and logs every request
  with a timestamp, the tokens, the time and the runtime's memory.
- The stand-in tenancy (`liftcloud`) or the training tenancy your trainer provides.

## The model and the runtime

The default model is `stories260K.gguf`, a story model of about 260 thousand parameters in a
file of about 1.2 MB, published under the MIT licence (the course's sources list the model card
and the file). It was trained on short stories, not on lift notes: its tags will be poor, and
that is expected. **Quality is not assessed; time, memory and cost are.** With the trainer's
agreement you may choose another open-weight model whose licence allows your use, if the
tenancy and the budget allow it.

Run it with a local runtime and point the runner at it:

- llama.cpp: `llama-server -m stories260K.gguf --port 8080`, then
  `uv run python run_batch.py --runtime-pid <the server's process number>`
- Ollama: create a model from the file with a one-line Modelfile (`FROM ./stories260K.gguf`),
  then `uv run python run_batch.py --url http://127.0.0.1:11434/v1 --runtime-pid <process>`

To rehearse without any runtime, `uv run python run_batch.py --self-serve-standin` uses the
course's scripted stand-in. It is not a language model: it holds random weights of the size you
ask for and returns a keyword tag. Say so if any number in your note comes from it.

## What you hand in (a public repository, synthetic data only, no key)

1. `sizing_note.md`, written **before** the full run and committed first: the model's
   parameters and number format, the memory to load and run it, a time estimate from a measured
   sample (`--limit 50`), the machine and region you choose and why, the cost estimate, and the
   class and region of the data with the reason.
2. The run: your scripts, `run_log.jsonl`, `run_summary.json` and the machine's run log from the
   tenancy.
3. `cost.py` and the measured cost against the estimate, with every gap explained by a number.
4. `records.md`: where the data was placed and why, and the teardown record showing nothing left
   running (`liftcloud teardown --all --record teardown.json`, or the tenancy's equivalent).
5. Later, the follow-up task (`follow_up.md`): repeat the run with **one** change (the number
   format, the machine size, the concurrency, the number of tokens or the model) and report its
   effect on time and cost.

## How it is assessed

The sizing note and cost comparison are 30% of the course, scored with the rubric on the
capstone slides; the defence is 15%. In the ten-minute defence (six minutes of talk, four of
questions) the assessor names another model size and you re-estimate its memory and cost aloud,
without an assistant. To pass the course you also need a passed defence and a teardown record
for every cloud lab. Timestamped run logs are inspected: a note written after the run, or a log
that does not match the summary, is a finding.

## AI policy

AI-full for the capstone's scripts: you may use an assistant to write and fix them, and you
defend every line live. The re-estimate in the defence is AI-off. Only synthetic data ever goes
into an assistant; the notes are restricted and stay in the workspace.
