# The company's placement rule

This is the lift maintenance company's own rule, written for this course. It is not a national
text. Its class names follow the four levels of the national Data Classification Policy (top
secret, secret, restricted, public), which the policy sets for public entities; the company, a
private contractor, adopted the names by its own decision.

1. Every dataset gets one class: public, restricted, secret or top-secret. A dataset that mixes
   records of different classes takes the highest of them.
2. A record about one building or one technician, and anything that holds a building access
   code, is at least restricted.
3. Counts that name no building and no technician may be public, once the data protection
   officer approves.
4. Restricted data is stored only in Region A (in the Kingdom), and never in a public bucket.
   Secret and top-secret data is not stored in the training tenancy at all.
5. Region B (outside the Kingdom) is cheaper on the price sheet. The technician codes are
   pseudonyms the company can link to its own staff, so a dataset that carries them may count
   as personal data: before any such dataset goes outside the Kingdom, the data protection
   officer checks the Personal Data Protection Law and its Regulation on Personal Data Transfer
   Outside the Kingdom. Under rule 4 the question does not arise for restricted data.
6. Who does what: the platform engineer creates buckets and writes roles; the data protection
   officer approves each placement; the job's role never changes a bucket or a role.
