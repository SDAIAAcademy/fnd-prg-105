# Lab 4.3 · what the role allows

The wide policy allowed every action on every resource. Against the tests it failed all five
deny cases: it let the job delete and overwrite the night's input notes, read and list the
finance team's quotes, and change its own role. The four things the job needs passed, which is
why a wide role looks fine until the day something goes wrong.

The minimal policy has two statements. One allows object:list and object:get on
lift-notes-a/notes/*, the input and nothing else. The other allows object:put on
lift-notes-a/tagged/* and lift-notes-a/summary/*, the job's two outputs. Nothing else is
allowed, so delete, the finance bucket and role actions are denied by default.

The first run under it was denied object:delete on lift-notes-a/notes/part-000.jsonl, after the
job had written its outputs. The fix was in the job: a tagging job has no reason to delete its
own input, and granting delete would let one bug erase the night's notes. Old input is removed
by the data owner's retention rule, run by the platform engineer under a different role, so the
job that reads the data is never the one that deletes it.

Priced one by one, each run carries the one-minute minimum on an s2, 0.0033 SAR, so 0.0067 SAR
for the two. The tenancy bills the machine, not the runs: it lived under a minute from creation
to deletion, so the meter shows 0.0033 SAR. Pricing runs separately overstates a short night,
and a machine left running between nights would be billed for every hour it waited.
