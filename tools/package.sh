#!/usr/bin/env bash
# Package only the build output from this catalog revision.
set -euo pipefail
export LC_ALL=C
if [[ $# != 1 || -z "$1" ]]; then
  echo "Usage: $0 <new output directory>" >&2
  exit 1
fi
commit=$(git rev-parse HEAD)
test "$commit" = "${GITHUB_SHA:-$commit}"
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
folder="plugin-agent-catalog-$commit"
root="$work/$folder"
mkdir "$root" "$work/source"
# Build from tracked wrapper sources only, even with optional checkouts or ignored local files.
git archive --format=tar "$commit" -- LICENSE-APACHE LICENSE-MIT plugins tools/inventory.py |
  tar -xf - -C "$work/source"
(
  cd "$work/source"
  cp LICENSE-APACHE LICENSE-MIT "$root/"
  pa --json build-all --output-root "$root/plugins" > "$work/build.json"
  python3 tools/inventory.py "$root" "$work/build.json"
)
mkdir -- "$1"
tar --sort=name --mtime="@$(git show -s --format=%ct HEAD)" --owner=0 --group=0 --numeric-owner \
    --mode='u+rwX,go+rX,go-w' -cf - -C "$work" "$folder" | gzip -n > "$1/$folder.tar.gz"
cd -- "$1"
printf '%s\n' "$commit" > COMMIT_SHA
sha256sum COMMIT_SHA "$folder.tar.gz" > SHA256SUMS
sha256sum --check --strict SHA256SUMS
mkdir "$work/extracted"
tar -xzf "$folder.tar.gz" -C "$work/extracted"
diff -qr "$root" "$work/extracted/$folder"
