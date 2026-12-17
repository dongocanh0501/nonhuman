#!/usr/bin/env python3
"""Verify all Lean 4 proof modules against Compiler Explorer's real Lean 4.29.1 kernel."""
import concurrent.futures
import json
import os
import pathlib
import ssl
import sys
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent
LEAN_FILES = [ROOT / "AgenticCostMath.lean", ROOT / "SubagentCostMath.lean"]
URL = "https://godbolt.org/api/compiler/lean_4_29_1/compile"


def verify_one(lean_file: pathlib.Path) -> tuple[str, int, bool, list[str], list[str]]:
    src = lean_file.read_text(encoding="utf-8")
    payload = json.dumps({
        "source": src,
        "options": {"userArguments": "", "compilerOptions": {}, "executeParameters": {}},
    }).encode("utf-8")
    req = urllib.request.Request(
        URL,
        data=payload,
        headers={"Accept": "application/json", "Content-Type": "application/json"},
    )
    ca = os.environ.get("SSL_CERT_FILE") or os.environ.get("CURL_CA_BUNDLE") or os.environ.get("GIT_SSL_CAINFO")
    ctx = ssl.create_default_context(cafile=ca) if ca else ssl.create_default_context()
    with urllib.request.urlopen(req, timeout=90, context=ctx) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    code = data.get("code", -1)
    stdout = [l["text"] for l in data.get("stdout", [])]
    stderr = [l["text"] for l in data.get("stderr", [])]
    has_sorry = any("sorry" in l.lower() for l in stdout + stderr)
    return lean_file.name, code, has_sorry, stdout, stderr


def main() -> int:
    targets = [pathlib.Path(a) for a in sys.argv[1:]] if len(sys.argv) > 1 else LEAN_FILES
    ok = True
    with concurrent.futures.ThreadPoolExecutor(max_workers=len(targets)) as pool:
        results = list(pool.map(verify_one, targets))
    for name, code, has_sorry, stdout, stderr in results:
        print(f"=== {name}: EXIT={code} SORRY={has_sorry} ===")
        for l in stdout:
            print("OUT:", l)
        for l in stderr:
            print("ERR:", l)
        if code != 0 or has_sorry:
            ok = False
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
