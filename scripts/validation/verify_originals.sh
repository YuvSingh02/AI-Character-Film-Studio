#!/usr/bin/env bash
# Verify the six original Mickmumpitz workflow files are byte-identical to
# the versions archived in Phase 0. Exits non-zero on any mismatch.
set -euo pipefail
cd "$(dirname "$0")/../../workflows/original"
sha256sum -c SHA256SUMS
