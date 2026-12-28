"""Read-only local review of Git history, index and non-ignored working files."""
from collections import Counter
from pathlib import Path
import os
import re
import subprocess

LIMIT = 5 * 1024 * 1024
KEEP = {b"data/raw/.gitkeep", b"data/processed/.gitkeep"}
FILE = re.compile(
    rb"(?i)(?:^|/)(?:\.env(?!\.example$)(?:\..*)?|\.npmrc|\.netrc|\.pypirc|id_(?:rsa|ed25519)|"
    rb"(?:kaggle|credentials|service[-_]?account).*\.json|(?:node_modules|dist|\.venv|artifacts|"
    rb"knowledge/(?:raw|index)|data)/.*)$|"
    rb"\.(?:pem|key|p12|pfx|zip|tar|gz|7z|rar|csv|tsv|xls[x]?|parquet|sqlite3?|db|pkl|pickle|"
    rb"joblib|onnx|safetensors|bin|pt|pth|h5|gguf|npy|npz|faiss|index)$")
SENSITIVE = re.compile(
    rb"(?i)-----BEGIN (?:[A-Z0-9 ]+ )?PRIVATE KEY-----|"
    rb"(?:gh[pousr]_|github_pat_|sk-|xox[baprs]-)[a-z0-9_-]{18,}|(?:AKIA|ASIA)[A-Z0-9]{16}|"
    rb"[a-z][a-z0-9+.-]*://[^/\s:@]+:[^/\s@]{3,}@|authorization[\x22']?\s*[:=]\s*[\x22']?bearer\s+[\w.-]{8,}|"
    rb"(?:api[-_]?key|access[-_]?key|secret|password|passwd|token)[\x22']?[ \t]*[:=][ \t]*[\x22']?[a-z0-9_./+=~-]{8,}(?![a-z0-9_./+=~\[(\-])")


def git(*args, stdin=None):
    return subprocess.run(
        ["git", "--no-optional-locks", "--no-replace-objects", *args],
        env=dict(os.environ, GIT_NO_LAZY_FETCH="1", GIT_TERMINAL_PROMPT="0"),
        check=True, input=stdin, stdout=subprocess.PIPE, stderr=subprocess.PIPE).stdout


def paths(raw):
    return {p for p in raw.split(b"\0") if p}


def flagged(name):
    return name not in KEEP and bool(FILE.search(name))


def inspect_content(raw, counts, where):
    if len(raw) > LIMIT:
        counts[where + " oversized"] += 1
    elif SENSITIVE.search(raw.replace(b"\0", b"")):
        counts[where + " possible credential"] += 1


def scan_objects(ids, counts):
    # Inspect size before reading. Tree names are checked separately across history.
    meta = git("cat-file", "--batch-check", stdin=b"".join(i + b"\n" for i in sorted(ids)))
    scanned = 0
    if len(meta.splitlines()) != len(ids):
        raise ValueError
    batch, size = [], 0

    def flush():
        raw = git("cat-file", "--batch", stdin=b"".join(i + b"\n" for i, _ in batch))
        start = 0
        for oid, length in batch:
            end = raw.index(b"\n", start)
            if raw[start:end].split()[0] != oid or raw[end+1+length:end+2+length] != b"\n":
                raise ValueError
            inspect_content(raw[end+1:end+1+length], counts, "Git")
            start = end + 2 + length
        if start != len(raw):
            raise ValueError

    for line in meta.splitlines():
        oid, kind, length = line.split()
        if kind == b"tree":
            continue
        if kind not in (b"blob", b"tag", b"commit"):
            raise ValueError
        length = int(length)
        if length > LIMIT:
            counts["Git oversized"] += 1
            continue
        batch.append((oid, length))
        size += length
        scanned += 1
        if size >= LIMIT or len(batch) >= 500:
            flush()
            batch, size = [], 0
    if batch:
        flush()
    return scanned


def review():
    if git("rev-parse", "--show-prefix").strip() or git("rev-parse", "--is-shallow-repository").strip() != b"false":
        raise ValueError
    counts = Counter()
    names = paths(git("log", "--all", "--full-history", "-m", "--no-renames", "--format=", "--name-only", "-z"))
    objects = set(git("rev-list", "--all", "--objects", "--no-object-names").splitlines())
    if not objects or not names:
        raise ValueError
    index = set()
    for entry in paths(git("ls-files", "--stage", "-z")):
        meta, name = entry.split(b"\t", 1)
        mode, oid, stage = meta.split()
        if mode not in (b"100644", b"100755") or stage != b"0":
            raise ValueError
        objects.add(oid)
        index.add(name)
    counts["tracked ignored"] = len(paths(git("ls-files", "--cached", "--ignored", "--exclude-standard", "-z")))
    counts["placeholder mismatch"] = int({p for p in index if p.startswith(b"data/")} != KEEP)
    work = index | paths(git("ls-files", "--others", "--exclude-standard", "-z"))
    counts["restricted paths"] = sum(map(flagged, names | work))
    scanned = scan_objects(objects, counts)
    for item in work:
        p = Path(os.fsdecode(item))
        if p.is_symlink() or not p.resolve().is_relative_to(Path.cwd()):
            counts["unsupported links"] += 1
        elif p.is_file():
            if p.stat().st_size > LIMIT:
                counts["local oversized"] += 1
            else:
                inspect_content(p.read_bytes(), counts, "local")
        elif not p.exists():
            counts["missing indexed files"] += 1
        else:
            counts["unsupported entries"] += 1
    git("diff", "--no-ext-diff", "--no-textconv", "--check")
    git("diff", "--cached", "--no-ext-diff", "--no-textconv", "--check")
    print(f"Reviewed {scanned} Git objects, {len(names)} historical paths and {len(work)} working paths.")
    for reason, count in sorted(counts.items()):
        if count:
            print("REVIEW", reason, count)
    if any(counts.values()):
        raise ValueError
    print("PASS local Git screen. Pattern checks cannot rule out every credential.")


if __name__ == "__main__":
    try:
        review()
    except (OSError, ValueError, subprocess.SubprocessError):
        raise SystemExit("STOP: incomplete scan or findings. Review privately. No sensitive content printed.")
