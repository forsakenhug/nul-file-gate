# NUL File Gate

A small wrapper for file-scoped jobs that must do nothing when their upstream list is empty. It reads Git-style NUL-delimited paths from stdin. If the list is empty, it skips the entire supplied command. Otherwise it passes the original bytes to the command without interpreting filenames, inserting them into arguments, or invoking a shell.

Requires Python 3. Example for Bash, from the repository that should run the hook:

```bash
set -o pipefail
git diff --name-only -z | python /path/to/nul_file_gate.py -- lefthook run check-files --files-from-stdin
```

Use a dedicated file-only hook such as `check-files`. If a hook mixes unrelated jobs with file-scoped jobs, do not wrap the whole hook: those unrelated jobs would also be skipped. The wrapper does not fix how Lefthook handles an empty file list internally.

Empty input exits 0 with a skip message on stderr. A nonempty input with an empty path or missing final NUL exits 2 and never starts the child. Valid input preserves the child's exit code. Buffering suits changed-file lists, not unbounded streams. In shells that text-convert binary pipelines, use a byte-preserving shell or binary stdin redirection.

Run `python -m unittest -v`. The tests use a local synthetic consumer, not Lefthook or a real hook.
