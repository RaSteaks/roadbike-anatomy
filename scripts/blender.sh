#!/usr/bin/env bash
set -eu
exec "${BLENDER_BIN:-/Applications/Blender.app/Contents/MacOS/Blender}" "$@"
