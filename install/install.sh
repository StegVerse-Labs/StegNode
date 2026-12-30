#!/bin/bash
# Install a StegNode participation install on this host.
#
# Usage: install/install.sh [target_dir]
#
# Generates the install from this repository checkout (the install's
# node is born from the GEN 05 transition table at generation time),
# then installs the demand-instantiated socket/service units and
# enables the socket. The faces answer on port 8833, the standing
# StegNode port. Re-running regenerates the install from the
# repository's current state; the faces derive from the filed record,
# so regeneration loses nothing.
set -euo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"
TARGET="${1:-/opt/stegnode-participation}"
PYTHON="$(command -v python3)"

"$PYTHON" "$REPO/install/generate_install.py" "$REPO" "$TARGET"

if command -v systemctl >/dev/null 2>&1; then
  for unit in stegnode-participation.socket stegnode-participation.service; do
    sed -e "s|__INSTALL_DIR__|$TARGET|g" -e "s|__PYTHON__|$PYTHON|g" \
      "$REPO/install/units/$unit" > "/etc/systemd/system/$unit"
  done
  systemctl daemon-reload
  systemctl enable --now stegnode-participation.socket
  echo "socket enabled: stegnode-participation on :8833 (demand-instantiated)"
else
  echo "no systemctl on this host; run the install directly:"
  echo "  $PYTHON $TARGET/serve.py --port 8833"
fi
