#!/usr/bin/env python3
"""Generate the benchmark corpus: a ~50 MB application log (~460k lines).
Deterministic (seeded) so every contender sees identical bytes."""
import random, sys

random.seed(20261229)
LEVELS = [("DEBUG", 50), ("INFO", 35), ("WARN", 10), ("ERROR", 5)]
MSGS = [
    "request completed", "user %d logged in", "cache miss for key %d",
    "connection reset by peer", "timeout waiting for upstream shard %d",
    "retry attempt %d scheduled", "gc pause %dms", "queue depth now %d",
    "slow query took %dms", "TLS handshake failed: certificate expired",
    "disk usage at %d%%", "retry budget exhausted for job %d",
    "request id %d accepted", "worker %d heartbeat ok", "flapping link on port %d",
]
target = 50 * 1024 * 1024
out, size = [], 0
i = 0
while size < target:
    lvl = random.choices([l for l, _ in LEVELS], [w for _, w in LEVELS])[0]
    msg = random.choice(MSGS)
    if "%d" in msg:
        msg = msg % random.randint(1, 99999)
    line = f"2026-12-29T{random.randint(0,23):02d}:{random.randint(0,59):02d}:{random.randint(0,59):02d}.{random.randint(0,999):03d}Z {lvl} worker-{random.randint(0,63)} req={random.randint(100000,999999)} {msg} trace={random.getrandbits(60):015x}"
    out.append(line)
    size += len(line) + 1
    i += 1
open("log50mb.txt", "w").write("\n".join(out) + "\n")
print(size, "bytes -> log50mb.txt")
