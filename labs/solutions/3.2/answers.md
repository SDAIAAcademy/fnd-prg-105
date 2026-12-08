# Lab 3.2 · five questions on the trace

1. The capture tool and the client hide the key so that a trace can be shared without handing
   out the key; anyone holding it could call the API as the company. The real key lives in the
   environment of the machine that runs the client (a .env file outside git, or the tenancy's
   secret store), never in the code, the log or a trace.
2. At line 19 the verification would fail because the certificate had expired, and the client
   would stop before sending the request: no key and no data would leave. It should report the
   error, not switch verification off.
3. 4xx (429, a client error: the client sent too many requests and should slow down) and 2xx
   (200, success). A 5xx would have meant the server failed and a retry might succeed later.
4. The server said how long to wait with Retry-After: 2. The server knows its own limit, so its
   number replaces the client's back-off rule for this response.
5. Not in the same way. GET is safe and idempotent: repeating it changes nothing. A POST that
   creates an order may have succeeded before the answer was lost, and a blind retry could order
   twice; retry it only with an idempotency key the server honours, or check first whether the
   order exists.
