# Lab 4.1 · what the image holds

The first push packed everything in job/: 13.66 MiB in eight files, nearly all of it the copy of
the 60,000 notes a colleague left in data/, plus the workspace's .env. The notes are restricted
(some hold building access codes) and the .env holds the key: anyone who can pull the image
could read both, and a registry keeps every pushed image until someone deletes it.

The second push, after .containerignore, was 0.05 MiB in seven files. The tag tagger:1 moved to
the new digest; the first image stayed in the registry, untagged, still billed (0.0053 SAR a
month on the price sheet) and still holding the key until deleted. The run log records the
digest the machine ran, sha256:418eca1fe1f3..., which names exactly those bytes; the tag only
says which image the tag pointed to at the moment of the run.

The run took 5.8 s and was billed the one-minute minimum on an s2: 0.0033 SAR. The meter for the
whole lab was 0.0036 SAR, because the bucket of notes and the images were billed too, and the
machine was billed from its creation to its deletion, not only while the job ran.
