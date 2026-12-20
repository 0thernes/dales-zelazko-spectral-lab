"""Compare this prerelease with the named Git tag. No network or extraction."""

from __future__ import annotations

import hashlib
import io
from pathlib import Path
import subprocess
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[1]
TAG = "v0.6.0"
COMMIT = "e9c3c38e861718c1fa22f4007ef301a4164e37d5"
ASSETS = {
    "dales-zelazko-spectral-lab-v0.6.0-inventory.tsv": "9b9b82d2583ad0e9a8a52f68c508aaef6f6613f74d805ef2c7e07810eddcd6da",
    "dales-zelazko-spectral-lab-v0.6.0.pdf": "6ad6e5a3fbc9d81795d4c441d5128826916c24fe67a56b54891143d51ebfccc8",
    "higher-syzygies-v0.6.0.pdf": "1e7e18cb302c4bc6501e3750f7a99f9949301c02b7e1eec1b7a5b8bb4af86d98",
    "monotone-ising-crossover-v0.6.0.pdf": "ec6813aebb0be8d26fe85132ea629bb5ff665ba45063505960d8d39dd2905718",
    "two-finite-size-corrections-v0.6.0.pdf": "4e80a964938a1d0dff8294252d1ab18c97ba1fd6161f2b7449217e50fcaaace7",
    "two-generators-and-continuum-many-relations-v0.6.0.pdf": "2dc7b9b5f8cdceefbc0cf21777520912d8e6b8def66d0c0d5411a9b660313cf8"
}
PAPERS = {
    "dales-zelazko-spectral-lab-v0.6.0.pdf": "paper/main.pdf",
    "higher-syzygies-v0.6.0.pdf": "paper/higher-syzygies.pdf",
    "monotone-ising-crossover-v0.6.0.pdf": "paper/critical-gap.pdf",
    "two-finite-size-corrections-v0.6.0.pdf": "paper/secular-series.pdf",
    "two-generators-and-continuum-many-relations-v0.6.0.pdf": "paper/coherence.pdf"
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def git(*args):
    return subprocess.check_output(["git", "--no-replace-objects", *args], cwd=ROOT)


def inventory(data, *, strip_root=False):
    result = {}
    roots = set()
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        for item in archive.infolist():
            if item.is_dir():
                continue
            name = item.filename
            if strip_root:
                top, sep, name = name.partition("/")
                require(top and sep, "Missing outer directory")
                roots.add(top)
            require(name and name not in result, "Empty or duplicate member")
            result[name] = archive.read(item)
    if strip_root:
        require(len(roots) == 1, "Expected one enclosing directory")
    return result


def verify(folder):
    ref = "refs/tags/" + TAG + "^{}"
    require(git("rev-parse", "--verify", ref).decode().strip() == COMMIT, "Unexpected tag")
    tagged = inventory(git("archive", "--format=zip", COMMIT))
    require(len(tagged) == 162, "Unexpected source inventory")
    downloads = {}
    for name, digest in ASSETS.items():
        path = folder / name
        require(path.is_file() and path.stat().st_size < 10_000_000, "Missing or large " + name)
        data = path.read_bytes()
        require(hashlib.sha256(data).hexdigest() == digest, "Digest mismatch for " + name)
        downloads[name] = data
    for asset, source in PAPERS.items():
        require(downloads[asset] == tagged[source], "Different PDF for " + source)
        print(f"{asset} matches {source}")
    table = downloads["dales-zelazko-spectral-lab-v0.6.0-inventory.tsv"]
    require(table == tagged["records/file-index.tsv"], "Inventory differs from the tag")
    rows = table.decode("utf-8").splitlines()
    require(rows[0].split("\t") == ["path", "bytes", "text_lines", "sha256"], "TSV header")
    seen = set()
    for row in rows[1:]:
        path, size, _, digest = row.split("\t")
        require(path in tagged and path not in seen, "Unexpected inventory path " + path)
        data = tagged[path]
        require(len(data) == int(size) and hashlib.sha256(data).hexdigest() == digest, path)
        seen.add(path)
    require(seen == set(tagged) - {"records/file-index.tsv"}, "Incomplete inventory")
    print(f"Verified the lengths and SHA-256 digests of {len(seen)} source files")
    print(f"Verified {len(downloads)} assets for {TAG} at {COMMIT}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Supply the directory containing the prerelease files.")
    verify(Path(sys.argv[1]))
