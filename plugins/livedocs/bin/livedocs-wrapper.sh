#!/bin/bash
# Version-aware auto-download wrapper for CheLiveDocsMCP.
#
# Design:
# - Reads desired version from runtime.json (plugin's intended binary version)
# - Compares against ~/bin/.CheLiveDocsMCP.version sidecar
# - Re-downloads when plugin has been updated but binary is stale
# - Atomic file swap (.tmp + mv) so partial downloads never break things
# - Falls back to releases/latest if runtime.json unreadable or pinned tag missing

set -u

REPO="PsychQuant/livedocs"
BINARY_NAME="CheLiveDocsMCP"
INSTALL_DIR="$HOME/bin"
BINARY="$INSTALL_DIR/$BINARY_NAME"
VERSION_FILE="$INSTALL_DIR/.${BINARY_NAME}.version"
RUNTIME_FILE="$INSTALL_DIR/.${BINARY_NAME}.runtime.json"

# Locate plugin root via wrapper's own path (more reliable than $CLAUDE_PLUGIN_ROOT
# which isn't guaranteed in MCP spawn env). Wrapper lives at PLUGIN_ROOT/bin/*.sh.
PLUGIN_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
RUNTIME_JSON="$PLUGIN_ROOT/runtime.json"

# Read the pinned binary release version from public runtime metadata.
DESIRED_VERSION=""
if [[ -f "$RUNTIME_JSON" ]]; then
    DESIRED_VERSION=$(grep -oE '"binaryVersion":[[:space:]]*"[^"]+"' "$RUNTIME_JSON" 2>/dev/null \
        | head -1 | cut -d'"' -f4 || true)
fi

# Read currently installed version from sidecar (empty string if file missing/unreadable).
INSTALLED_VERSION=""
[[ -f "$VERSION_FILE" ]] && INSTALLED_VERSION=$(tr -d '[:space:]' < "$VERSION_FILE" 2>/dev/null || true)

# Decide whether to download.
NEED_DOWNLOAD=false
REASON=""
if [[ ! -x "$BINARY" ]]; then
    NEED_DOWNLOAD=true
    REASON="binary not installed"
elif [[ -n "$DESIRED_VERSION" ]] && [[ "$INSTALLED_VERSION" != "$DESIRED_VERSION" ]]; then
    NEED_DOWNLOAD=true
    REASON="plugin wants v${DESIRED_VERSION}, installed is v${INSTALLED_VERSION:-unknown}"
fi

if $NEED_DOWNLOAD; then
    echo "$BINARY_NAME: $REASON — downloading from $REPO..." >&2
    mkdir -p "$INSTALL_DIR"

    # Try pinned tag first, then fall back to latest release. Capture the
    # matching .sha256 sidecar asset URL from the SAME release payload so the
    # download can be integrity-checked before it's installed.
    URL=""
    SHA_URL=""
    for API_URL in \
        "${DESIRED_VERSION:+https://api.github.com/repos/$REPO/releases/tags/v$DESIRED_VERSION}" \
        "https://api.github.com/repos/$REPO/releases/latest"
    do
        [[ -z "$API_URL" ]] && continue
        RELEASE_JSON=$(curl -sL --max-time 30 "$API_URL" 2>/dev/null)
        URL=$(echo "$RELEASE_JSON" \
            | grep '"browser_download_url"' | grep "/$BINARY_NAME\"" | head -1 \
            | sed 's/.*"\(https[^"]*\)".*/\1/')
        SHA_URL=$(echo "$RELEASE_JSON" \
            | grep '"browser_download_url"' | grep "/$BINARY_NAME.sha256\"" | head -1 \
            | sed 's/.*"\(https[^"]*\)".*/\1/')
        [[ -n "$URL" ]] && break
    done

    if [[ -z "$URL" ]]; then
        if [[ -x "$BINARY" ]]; then
            echo "$BINARY_NAME: WARNING — no download URL found, keeping existing binary" >&2
        else
            echo "$BINARY_NAME: ERROR — no download URL found at $REPO. Install manually: https://github.com/$REPO/releases" >&2
            exit 1
        fi
    else
        if curl -sL --max-time 300 "$URL" -o "${BINARY}.tmp" 2>/dev/null; then
            # Integrity check: verify the download against the published .sha256
            # sidecar before installing. A truncated / tampered / MITM'd binary
            # must never be chmod'd and exec'd. If the sidecar is unavailable we
            # skip verification (older releases predate it) but say so.
            SHA_OK=true
            if [[ -n "$SHA_URL" ]]; then
                EXPECTED=$(curl -sL --max-time 30 "$SHA_URL" 2>/dev/null | tr -d '[:space:]' | cut -d' ' -f1)
                if [[ -n "$EXPECTED" ]]; then
                    ACTUAL=$(shasum -a 256 "${BINARY}.tmp" 2>/dev/null | cut -d' ' -f1)
                    if [[ "$ACTUAL" != "$EXPECTED" ]]; then
                        SHA_OK=false
                        echo "$BINARY_NAME: ERROR — sha256 mismatch (expected ${EXPECTED:0:12}…, got ${ACTUAL:0:12}…); discarding download." >&2
                    fi
                else
                    echo "$BINARY_NAME: WARNING — could not read published sha256; installing without integrity check." >&2
                fi
            else
                echo "$BINARY_NAME: WARNING — no .sha256 asset in release; installing without integrity check." >&2
            fi

            if ! $SHA_OK; then
                rm -f "${BINARY}.tmp" 2>/dev/null
                if [[ -x "$BINARY" ]]; then
                    echo "$BINARY_NAME: keeping existing verified binary." >&2
                    exec "$BINARY" "$@"
                fi
                echo "$BINARY_NAME: ERROR — no verified binary available." >&2
                exit 1
            fi

            chmod +x "${BINARY}.tmp"
            mv "${BINARY}.tmp" "$BINARY"
            # Sidecar records the ACTUAL downloaded binary tag parsed from
            # the GitHub release URL, so version evidence remains honest.
            ACTUAL_VERSION=$(echo "$URL" | sed -nE 's|.*/releases/download/v?([^/]+)/.*|\1|p')
            echo "${ACTUAL_VERSION:-${DESIRED_VERSION:-unknown}}" > "$VERSION_FILE"
            echo "$BINARY_NAME: installed v${ACTUAL_VERSION:-${DESIRED_VERSION:-latest}}" >&2
        else
            rm -f "${BINARY}.tmp" 2>/dev/null
            if [[ -x "$BINARY" ]]; then
                echo "$BINARY_NAME: WARNING — download failed, keeping existing binary" >&2
            else
                echo "$BINARY_NAME: ERROR — download failed" >&2
                exit 1
            fi
        fi
    fi
fi

# Write runtime state (per #76 — let session-start hook detect mid-session staleness).
# Atomic write: .tmp + mv; failures silent (|| true) so they never block spawn.
{
    printf '{"pid":%d,"started_at":%d,"version_at_spawn":"%s"}\n' \
        "$$" "$(date +%s)" "${DESIRED_VERSION:-unknown}" \
        > "${RUNTIME_FILE}.tmp" \
        && mv "${RUNTIME_FILE}.tmp" "$RUNTIME_FILE"
} 2>/dev/null || true

exec "$BINARY" "$@"
