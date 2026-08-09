#!/bin/bash
# Launch a user-supplied Akashic-compatible MCP executable.
set -u

EXECUTABLE="${AKASHIC_MCP_EXECUTABLE:-}"

if [[ -z "$EXECUTABLE" ]]; then
    echo "akashic-mcp: set AKASHIC_MCP_EXECUTABLE to an executable path supplied by the user" >&2
    exit 1
fi

if [[ "$EXECUTABLE" != /* ]]; then
    echo "akashic-mcp: AKASHIC_MCP_EXECUTABLE must be an absolute path" >&2
    exit 1
fi

if [[ ! -f "$EXECUTABLE" || ! -x "$EXECUTABLE" ]]; then
    echo "akashic-mcp: AKASHIC_MCP_EXECUTABLE is not an executable file" >&2
    exit 1
fi

exec "$EXECUTABLE" "$@"
