"""Verify existing raw files, or populate missing ones from the assigned local ZIP."""
import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path, PurePosixPath
import stat
from zipfile import BadZipFile, ZipFile

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
MANIFEST = ROOT / "docs" / "dataset_manifest.json"


def require(test, message):
    if not test:
        raise ValueError(message)


def load_manifest():
    info = json.loads(MANIFEST.read_text(encoding="utf-8"))
    paths = [r["path"] for r in info["files"]]
    require(len(set(paths)) == len(paths) == 12, "Expected 12 distinct raw paths")
    for name in paths:
        parts = PurePosixPath(name).parts
        require(len(parts) == 3 and parts[0] == "Pakistan Super League Datasets"
                and ".." not in parts and "\\" not in name and ":" not in name
                and name.endswith(".csv"), f"Unexpected path: {name}")
    return info


def plain_path(path):
    if path.is_symlink() or path.is_junction():
        raise ValueError(f"Unexpected link or junction: {path}")


def check_files(root, records, allow_missing=False):
    """Return the missing paths only if everything already present is intact."""
    plain_path(root.parent)
    plain_path(root)
    keep = root / ".gitkeep"
    plain_path(keep)
    require(keep.is_file(), "Restore the raw .gitkeep placeholder from the project.")
    expected = {record["path"]: record["sha256"] for record in records}
    for p in root.rglob("*"):
        plain_path(p)
        if p != keep and not p.is_dir():
            require(p.relative_to(root).as_posix() in expected, f"Unexpected raw file: {p}")
    missing = []
    for name, digest in expected.items():
        path = root / name
        if not path.exists():
            missing.append(name)
        else:
            require(path.is_file() and sha256(path.read_bytes()).hexdigest() == digest,
                    f"Conflicting file preserved: {name}")
    if missing and not allow_missing:
        raise ValueError(f"Missing {len(missing)} file(s), including {missing[0]}")
    return missing


def install(root, archive, info):
    """Check all members and conflicts first. Exclusive creation prevents replacement."""
    source = archive.read_bytes()
    require(sha256(source).hexdigest() == info["archive_sha256"], "Archive SHA-256 mismatch")
    names = [r["path"] for r in info["files"]]
    with ZipFile(BytesIO(source)) as package:
        require(sorted(package.namelist()) == sorted(names), "Unexpected ZIP member list")
        blobs = {}
        for record in info["files"]:
            name = record["path"]
            member = package.getinfo(name)
            require(not stat.S_ISLNK(member.external_attr >> 16), f"Link rejected: {name}")
            data = package.read(name)
            require(sha256(data).hexdigest() == record["sha256"], f"Bad member: {name}")
            blobs[name] = data
    missing = check_files(root, info["files"], allow_missing=True)
    for name in missing:
        dest = root / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        with dest.open("xb") as output:
            output.write(blobs[name])
    check_files(root, info["files"])
    return len(missing)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, help="Original ZIP, only needed to extract missing files")
    args = parser.parse_args()
    info = load_manifest()
    if args.archive:
        print(f"New CSVs extracted: {install(RAW, args.archive, info)}")
    else:
        check_files(RAW, info["files"])
    print("PASS: 12/12 raw files match the assigned archive. Placeholder present.")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, BadZipFile) as exc:
        raise SystemExit(f"Dataset check stopped: {exc}") from exc
