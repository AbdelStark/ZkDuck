#!/usr/bin/env python3
"""Spike S1, on the duck: check FlashProve's stored example with the bundled arm64 verifier.

    python3 run.py [--json]

Prints the machine inventory (spike S0), then runs check.py on the honest proof (all cores, then
one core) and on a copy with one byte flipped. Each run gets a fresh cache, its wall time and the
peak RSS of the check and its children. Ends AS EXPECTED (exit 0) if the honest proof passes and
the changed one is refused. Writes nothing outside a temporary folder. Standard library only.
"""

import json
import os
import platform
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
FP = HERE / "fp"
STORED = FP / "examples/stored"


def inventory():
    meminfo = dict(line.split(":", 1) for line in Path("/proc/meminfo").read_text().splitlines())
    cpuinfo = Path("/proc/cpuinfo").read_text()
    try:
        os_name = next(
            line.split("=", 1)[1].strip('"') for line in Path("/etc/os-release").read_text().splitlines() if line.startswith("PRETTY_NAME=")
        )
    except (OSError, StopIteration):
        os_name = "unknown"
    disk = shutil.disk_usage(HERE)
    return {
        "machine": platform.machine(),
        "kernel": platform.release(),
        "os": os_name,
        "cpus": os.cpu_count(),
        "aes": " aes" in cpuinfo,
        "mem_total": meminfo["MemTotal"].strip(),
        "mem_available": meminfo["MemAvailable"].strip(),
        "python": platform.python_version(),
        "bundle_dir": str(HERE),
        "disk_free_mb": disk.free // 2**20,
    }


def check(given, cores=None):
    """Run check.py once on a fresh cache; return exit code, last line, seconds, peak RSS in MB."""
    with tempfile.TemporaryDirectory() as cache:
        args: list[str | Path] = [sys.executable, "-I", "check.py", STORED / "kit", STORED / "ids", given, "--requests", STORED / "requests", "--toy"]
        pin = (lambda: os.sched_setaffinity(0, cores)) if cores else None
        start = time.monotonic()
        proc = subprocess.Popen(
            args, cwd=FP, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, env=os.environ | {"XDG_CACHE_HOME": cache}, preexec_fn=pin
        )
        assert proc.stdout
        out = proc.stdout.read()
        _, status, usage = os.wait4(proc.pid, 0)  # usage covers the check and every child it waited on
        seconds = time.monotonic() - start
    lines = out.strip().splitlines() or [""]
    return {
        "exit": os.waitstatus_to_exitcode(status),
        "last_line": lines[-1],
        "seconds": round(seconds, 3),
        "peak_rss_mb": round(usage.ru_maxrss / 1024, 1),
    }


def main():
    as_json = "--json" in sys.argv
    report = {"inventory": inventory(), "runs": {}}
    with tempfile.TemporaryDirectory() as work:
        changed = Path(work, "changed")
        shutil.copytree(STORED / "given", changed)
        proof = bytearray((changed / "proof").read_bytes())
        proof[len(proof) // 2] ^= 1  # the same change as FlashProve's own start.py example
        (changed / "proof").write_bytes(proof)
        runs = {
            "honest, all cores": (STORED / "given", None, 0),
            "honest, one core": (STORED / "given", {0}, 0),
            "one byte changed": (changed, None, 1),
        }
        for name, (given, cores, wanted) in runs.items():
            report["runs"][name] = check(given, cores) | {"wanted_exit": wanted}
    good = all(r["exit"] == r["wanted_exit"] for r in report["runs"].values())
    report["verdict"] = "AS EXPECTED" if good else "FAILED"
    if as_json:
        print(json.dumps(report, indent=2))
    else:
        for key, value in report["inventory"].items():
            print(f"{key:>14}: {value}")
        for name, r in report["runs"].items():
            print(f"\n{name}: exit {r['exit']} (wanted {r['wanted_exit']}), {r['seconds']} s, peak {r['peak_rss_mb']} MB\n  {r['last_line']}")
        print("\n" + report["verdict"])
    sys.exit(0 if good else 1)


if __name__ == "__main__":
    main()
