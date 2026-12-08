#!/usr/bin/env bash
# With no arguments, check the committed PDF. To produce release bytes, pass
# --output followed by a destination path. Both operations build in scratch.
set -euo pipefail
if [[ $# -eq 0 ]]; then
  output=
elif [[ $# -eq 2 && $1 == --output && -n $2 ]]; then
  output=$(realpath -m -- "$2")
else
  echo "Usage: bash tools/check-paper.sh [--output PATH]" >&2
  exit 2
fi
if [[ $(uname -s) != Linux || $(uname -m) != x86_64 ]]; then
  echo "The canonical PDF uses the x86_64 Linux Tectonic release." >&2
  exit 2
fi

root=$(cd "$(dirname "$0")/.." && pwd)
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
release=https://github.com/tectonic-typesetting/tectonic/releases/download/tectonic%400.17.0
bundle=https://data1b.fullyjustified.net/tlextras-2022.0r0.tar
curl_opts=(--fail --location --silent --show-error --retry 3 --connect-timeout 20)

# Upstream Tectonic 0.17.0 asset 490852003. Verify the official archive and
# the extracted executable separately, before executing the latter.
curl "${curl_opts[@]}" "$release/tectonic-0.17.0-x86_64-unknown-linux-musl.tar.gz" -o "$work/engine.tar.gz"
verify() {
  printf '%s  %s\n' "$1" "$2" | sha256sum --check --status
}
verify 8533d07f9ccbd7a65824b9e0459041bca34af1eb33daba48f59215593753a3b7 "$work/engine.tar.gz"
tar -xOzf "$work/engine.tar.gz" tectonic > "$work/tectonic"
verify a98aa59ad5c1df39a6c9e56cbfc5088f2b11d6c179c0130b97998e4bd46a46da "$work/tectonic"
chmod +x "$work/tectonic"

# Pin the versioned archive index and its embedded Tectonic bundle identifier.
# Read only the 64-byte range that the verified index assigns to SHA256SUM.
curl "${curl_opts[@]}" "$bundle.index.gz" -o "$work/index.gz"
verify 979a52178eb353c803dde1f66efe43ff7ae2ab908000323d4fef29e98e382ebd "$work/index.gz"
gzip -dc "$work/index.gz" | awk '$1=="SHA256SUM"{print $2,$3}' > "$work/range"
read -r offset length < "$work/range"
[[ $length == 64 ]]
bundle_id=$(curl "${curl_opts[@]}" --max-filesize 64 \
  --range "$offset-$((offset + length - 1))" "$bundle")
[[ $bundle_id == 6ffe055852f8faf66c0acbe1a7fb27f87b869a90bad1204f3bf4d9683f597c7c ]]

export SOURCE_DATE_EPOCH=1796688000 TZ=UTC LC_ALL=C
mkdir "$work/source" "$work/output"
cp -a "$root/paper/." "$work/source/"
rm -f -- "$work/source/main.pdf"
(
  cd "$work/source"
  "$work/tectonic" --untrusted -Z deterministic-mode --bundle "$bundle" \
    --outdir "$work/output" main.tex
)
actual="$work/output/main.pdf"
sha256sum "$actual"
if [[ -n $output ]]; then
  cp -- "$actual" "$output"
  printf 'Wrote canonical PDF to %s\n' "$output"
elif ! cmp -s -- "$actual" "$root/paper/main.pdf"; then
  echo "The committed paper/main.pdf differs from the canonical build." >&2
  sha256sum "$root/paper/main.pdf" >&2
  exit 1
else
  echo "The committed paper/main.pdf matches the rebuilt bytes."
fi
