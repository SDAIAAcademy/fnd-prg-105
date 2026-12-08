"""A scripted stand-in for a local model runtime, for rehearsing the capstone without one.

    uv run python -m liftlab.standin                          # 260 thousand parameters, f32
    uv run python -m liftlab.standin --params 50000000 --format f16

It is NOT a language model. It listens on 127.0.0.1 (port 8080 unless --port says otherwise) and
answers POST /v1/completions in the shape that llama.cpp's server and Ollama's
completions endpoint use, so that the capstone's runner works the same against it.
It holds a block of random weights of the size and number format you ask for, and for every
token it "generates" it multiplies a vector through all of them, so that memory grows with the
parameter count and time with the tokens, as they do in a real runtime. The text it returns is a
fault category picked by the course's own keyword tagger, not generated. Its token counts are
its own: about one token per four characters of the prompt.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import numpy as np

from .jobs import tag_note

FORMATS = {"f32": np.float32, "f16": np.float16}


class Model:
    def __init__(self, params: int, fmt: str, layers: int = 6):
        self.params, self.fmt, self.layers = params, fmt, layers
        self.dim = max(8, int(math.sqrt(params / layers)))
        rng = np.random.default_rng(105)
        self.weights = [(rng.standard_normal((self.dim, self.dim), dtype=np.float32) / math.sqrt(self.dim)).astype(FORMATS[fmt])
                        for _ in range(layers)]
        self.lock = threading.Lock()  # one request at a time, as a small runtime on a few cores does

    @property
    def name(self) -> str:
        return f"standin-{self.params // 1000}k-{self.fmt}"

    def step(self, x: np.ndarray) -> np.ndarray:
        for w in self.weights:
            x = np.tanh(w @ x)
        return x

    def complete(self, prompt: str, max_tokens: int) -> tuple[str, int, int]:
        note = prompt.split("Visit note:", 1)[-1].split("\n", 1)[0]
        answer = tag_note({"note_id": "-", "building": "-", "text": note})["category"]
        out_tokens = min(max_tokens, 1 + len(answer) // 4)
        in_tokens = max(1, len(prompt) // 4)
        x = np.ones(self.dim, dtype=self.weights[0].dtype)
        with self.lock:
            for _ in range(in_tokens // 8 + out_tokens):  # the prompt in batches, then one step per token
                x = self.step(x)
        return " " + answer, in_tokens, out_tokens


def make_handler(model: Model):
    class Handler(BaseHTTPRequestHandler):
        server_version = "liftlab-standin/1.0"
        protocol_version = "HTTP/1.1"

        def log_message(self, fmt, *args):
            pass

        def _send(self, code: int, obj: dict) -> None:
            body = json.dumps(obj).encode()
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            if self.path in ("/health", "/v1/health"):
                self._send(200, {"status": "ok"})
            elif self.path == "/v1/models":
                self._send(200, {"object": "list", "data": [{"id": model.name, "object": "model", "owned_by": "liftlab stand-in"}]})
            else:
                self._send(404, {"error": "not found"})

        def do_POST(self):
            if self.path != "/v1/completions":
                self._send(404, {"error": "the stand-in answers /v1/completions only"})
                return
            n = int(self.headers.get("Content-Length", 0))
            try:
                req = json.loads(self.rfile.read(n) or b"{}")
                text, pin, pout = model.complete(str(req["prompt"]), int(req.get("max_tokens", 8)))
            except (KeyError, ValueError) as e:
                self._send(400, {"error": f"bad request: {e}"})
                return
            self._send(200, {"id": f"cmpl-{time.time_ns()}", "object": "text_completion", "model": model.name,
                             "choices": [{"index": 0, "text": text, "finish_reason": "stop"}],
                             "usage": {"prompt_tokens": pin, "completion_tokens": pout, "total_tokens": pin + pout}})

    return Handler


def serve(params: int = 260_000, fmt: str = "f32", port: int = 8080) -> ThreadingHTTPServer:
    model = Model(params, fmt)
    srv = ThreadingHTTPServer(("127.0.0.1", port), make_handler(model))
    srv.daemon_threads = True
    return srv


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--params", type=int, default=260_000)
    ap.add_argument("--format", choices=list(FORMATS), default="f32")
    ap.add_argument("--port", type=int, default=8080)
    a = ap.parse_args()
    srv = serve(a.params, a.format, a.port)
    print(f"stand-in model {a.params:,} parameters at {a.format} on 127.0.0.1:{a.port}, process {os.getpid()}; "
          "Ctrl+C stops it", flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        srv.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
