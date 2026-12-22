"""Run a file-list consumer only when stdin contains nonempty NUL-delimited paths."""
import subprocess
import sys


def read_paths(payload):
    if not payload:
        return []
    if not payload.endswith(b"\0"):
        raise ValueError("file list must end with NUL")
    paths = payload[:-1].split(b"\0")
    if b"" in paths:
        raise ValueError("file list contains an empty path")
    return paths


def main():
    args = sys.argv[1:]
    if len(args) < 2 or args[0] != "--":
        print("usage: python nul_file_gate.py -- executable [args ...]", file=sys.stderr)
        return 2
    payload = sys.stdin.buffer.read()
    try:
        if not read_paths(payload):
            print("nul-file-gate: skipped (empty file list)", file=sys.stderr)
            return 0
        return subprocess.run(args[1:], input=payload, shell=False).returncode
    except (OSError, ValueError) as exc:
        print(f"nul-file-gate: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
