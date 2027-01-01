#!/bin/sh
# Install the Unskim skill from a checksummed release or a local archive.
set -eu
umask 077

version=2.0.1
asset="Unskim-$version.zip"
release="https://github.com/fk-dev-engineer/unskim/releases/download/v$version"
install_home=${UNSKIM_INSTALL_HOME:-${HOME:?HOME must be set}}
dest="$install_home/.agents/skills/unskim"
fail() { printf 'Unskim: %s\n' "$*" >&2; exit 1; }

if [ -e "$dest" ] || [ -L "$dest" ]; then
    fail "An Unskim installation already exists at $dest. See the update instructions before replacing it."
fi
command -v unzip >/dev/null 2>&1 || fail "Install unzip with your system package manager, then retry."
if command -v shasum >/dev/null 2>&1; then
    sha_tool=shasum
elif command -v sha256sum >/dev/null 2>&1; then
    sha_tool=sha256sum
else
    fail "A SHA-256 utility is required (shasum or sha256sum)."
fi

tmp=$(mktemp -d "${TMPDIR:-/tmp}/unskim.XXXXXXXX") || fail "Could not create a temporary directory."
trap 'rm -rf "$tmp"' EXIT
trap 'exit 1' HUP INT TERM

case $# in
    0)
        command -v curl >/dev/null 2>&1 || fail "Install curl with your system package manager, then retry."
        for name in "$asset" "$asset.sha256"; do
            curl -fsSL --proto '=https' --proto-redir '=https' "$release/$name" -o "$tmp/$name"
        done
        ;;
    2)
        cp "$1" "$tmp/$asset"
        cp "$2" "$tmp/$asset.sha256"
        ;;
    *) fail "Run with no arguments, or supply a local ZIP and its SHA-256 file." ;;
esac

expected=$(awk 'NR == 1 { print tolower($1); exit }' "$tmp/$asset.sha256")
case $sha_tool in
    shasum) hash=$(shasum -a 256 "$tmp/$asset") ;;
    sha256sum) hash=$(sha256sum "$tmp/$asset") ;;
esac
[ "${#expected}" -eq 64 ] && [ "$expected" = "${hash%% *}" ] || fail "ZIP checksum does not match."

# Only copy known runtime files. Never unpack project files or arbitrary paths.
stage="$tmp/runtime"
mkdir -p "$stage/agents" "$stage/references" "$stage/scripts"
for path in SKILL.md VERSION LICENSE requirements.txt requirements-transcription.txt \
    agents/openai.yaml scripts/watch.py scripts/window.py scripts/check_install.py \
    references/retrieval.md references/windows.md references/reasoning.md references/teaching.md
do
    unzip -p "$tmp/$asset" "unskim/$path" > "$stage/$path" || fail "Missing or unreadable archive file: $path"
    [ -s "$stage/$path" ] || fail "Empty archive file: $path"
done
# The currently published 2.0.1 asset predates the acquisition module.
if grep -q '^  acquisition: "1"$' "$stage/SKILL.md"; then
    unzip -p "$tmp/$asset" unskim/scripts/acquire.py > "$stage/scripts/acquire.py" || fail "Missing acquisition module."
    [ -s "$stage/scripts/acquire.py" ] || fail "Empty acquisition module."
fi
if grep -q '^  tiktok_embed: "1"$' "$stage/SKILL.md"; then
    unzip -p "$tmp/$asset" unskim/scripts/tiktok-embed.cjs > "$stage/scripts/tiktok-embed.cjs" || fail "Missing TikTok adapter."
    [ -s "$stage/scripts/tiktok-embed.cjs" ] || fail "Empty TikTok adapter."
fi
[ "$(cat "$stage/VERSION")" = "$version" ] || fail "Unexpected release version."
grep -q '^name: unskim$' "$stage/SKILL.md" || fail "Unexpected skill identifier."
mkdir -p "$install_home/.agents/skills"
mkdir "$dest" || fail "Could not create a fresh installation at $dest."
cp -R "$stage/." "$dest/" || fail "Copy incomplete. Inspect the new directory before retrying."
printf 'Installed Unskim %s at %s\nOpen a fresh Codex session and select $unskim.\n' "$version" "$dest"
