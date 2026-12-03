"""Read verified checkpoint text on demand, with its exact provenance."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import re


def scoped_file(root, name):
    relative = PurePosixPath(name)
    if (not relative.parts or relative.is_absolute() or name != relative.as_posix()
            or ".." in relative.parts or any(char in name for char in ":\\*?")
            or any(ord(char) < 32 for char in name)):
        raise ValueError(f"invalid checkpoint path: {name!r}")
    path = root.joinpath(*relative.parts).resolve(strict=True)
    if not path.is_relative_to(root) or not path.is_file():
        raise ValueError(f"file outside checkpoint or not regular: {name!r}")
    return path


def read_manifest(data):
    files = {}
    for line in data.decode("utf-8-sig").splitlines():
        entry = re.fullmatch(r"([0-9a-fA-F]{64})  (.+)", line)
        if not entry:
            raise ValueError("manifest must contain SHA-256 and a relative path on each line")
        digest, name = entry.groups()
        if name in files:
            raise ValueError(f"duplicate manifest path: {name!r}")
        files[name] = digest.lower()
    if not files:
        raise ValueError("empty manifest")
    return files


def verified_context(root, manifest_name, expected_sha256, selected):
    """Treat the independently pinned receipt as the cache key for the input closure."""
    root = root.resolve(strict=True)
    manifest_bytes = scoped_file(root, manifest_name).read_bytes()
    manifest_sha = hashlib.sha256(manifest_bytes).hexdigest()
    if manifest_sha != expected_sha256.lower():
        raise ValueError("manifest changed or receipt does not match")

    entries = read_manifest(manifest_bytes)
    requested = set(selected)
    if not requested <= entries.keys() or len(selected) != len(requested):
        raise ValueError("requested sources must be distinct, exact paths in the verified manifest")

    documents = {}
    for name, expected in entries.items():
        path = scoped_file(root, name)
        if name in requested:
            data = path.read_bytes()
            actual = hashlib.sha256(data).hexdigest()
        else:
            with path.open("rb") as stream:
                actual = hashlib.file_digest(stream, "sha256").hexdigest()
        if actual != expected:
            raise ValueError(f"checkpoint changed: {name!r}")
        if name in requested:
            documents[name] = {"sha256": actual, "text": data.decode("utf-8-sig")}

    result = {"manifest_sha256": manifest_sha, "verified_files": len(entries)}
    if selected:
        result["documents"] = {name: documents[name] for name in selected}
    else:
        result["available_sources"] = list(entries)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="approved extracted checkpoint directory")
    parser.add_argument("--manifest", default="MANIFEST.sha256")
    parser.add_argument("--expect", required=True, metavar="SHA256",
                        help="manifest digest from an independent receipt or trusted baseline")
    parser.add_argument("--read", action="append", default=[], metavar="PATH",
                        help="return the exact UTF-8 text of a required file; repeat for other files")
    args = parser.parse_args()
    try:
        context = verified_context(args.root, args.manifest, args.expect, args.read)
    except (OSError, ValueError) as error:
        parser.exit(2, f"Contexto verificado indisponível: {error}\n")
    print(json.dumps(context, ensure_ascii=True, separators=(",", ":")))


if __name__ == "__main__":
    main()
