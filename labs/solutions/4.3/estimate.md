# Lab 4.3 · what the job needs, written before you open a policy (AI off)

Read job/tag_job.py from top to bottom. For each kind of call it makes to object storage, write
the action and the narrowest resource it touches (bucket/prefix*). Replace each ?.

- object:list on: lift-notes-a/notes/*
- object:get on: lift-notes-a/notes/*
- object:put on: lift-notes-a/tagged/* and lift-notes-a/summary/*
- any other action the job takes: object:delete on lift-notes-a/notes/*, added at the end; it should not need it
