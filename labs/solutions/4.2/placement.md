# Lab 4.2 · placement record

One section per dataset. Write the class, the region and the bucket, and the reason in your own
words, citing the rule's number. Name the role that approves the placement.

## restricted_extract.jsonl

Class restricted, Region A, bucket lift-notes-a (private). Its notes hold building access codes,
so rule 2 makes it at least restricted and rule 4 keeps it in Region A and out of any public
bucket. The first plan put it in Region B to save 15% on storage; the stand-in refused it.
Approved by the data protection officer; the platform engineer created the bucket.

## tagged_sample.jsonl

Class restricted, Region A, bucket lift-notes-a (private). Each record names one building and
carries a pseudonymous note id, so rule 2 applies even though the codes are hidden. The first
plan called it public and put it in a public bucket: the stand-in accepted that, because a tool
enforces the class it is given and cannot judge the class. Approved by the data protection
officer.

## counts_by_category.json

Class public, Region B, bucket lift-share-b, kept private for now. It counts notes by fault
category and names no building and no technician, so rule 3 allows public, and Region B is the
cheaper region. It stays private until the data protection officer approves publishing it.
