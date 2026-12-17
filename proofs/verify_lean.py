#!/usr/bin/env python3
"""Verify AgenticCostMath.lean against Compiler Explorer's real Lean 4.29.1 kernel."""
import json, os, pathlib, ssl, sys, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent
LEAN_FILE = ROOT / "AgenticCostMath.lean"
URL = "https://godbolt.org/api/compiler/lean_4_29_1/compile"

def main() -> int:
    src = LEAN_FILE.read_text(encoding="utf-8")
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
    print(f"EXIT={code} SORRY={has_sorry}")
    for l in stdout:
        print("OUT:", l)
    for l in stderr:
        print("ERR:", l)
    return 0 if (code == 0 and not has_sorry) else 1

if __name__ == "__main__":
    sys.exit(main())
