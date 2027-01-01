#!/usr/bin/env bash
# Setup script for the Whisper Digest weekly cron (systemd user timer).
# Run once after deployment to enable the Friday 8 AM local time weekly synthesis.
#
# Prerequisites:
#   - systemd --user working in WSL2 (requires systemctl --user is functional)
#   - an overnight thinker is recorded (for LLM mode): `voidloom thinker status`; the model's own
#     credential lives in $HOME/.voidloom/thinker/ (docs/OVERNIGHT_THINKER_SETUP.md), never in an env file
#   - $HOME/.voidloom/sleep-loop-env exists (reuses the sleep loop's env)
#   - whisper_network.py deployed to $HOME/.claude/memory/organs/
#   - migration_009 applied (run claude_memory.py init)
#
# Usage:
#   bash setup-whisper-digest-cron.sh

set -euo pipefail
# Nothing that lies in the current folder may be run: PATH and PYTHONPATH lose their empty and relative parts, which mean
# "here", before the first program is looked up by name (1.3.3; the same rule as voidloom/voidloom and organs/own_path.py).
_full_parts() { local _p _i="$IFS"; _kept=""; IFS=":"; set -f; for _p in $1; do case "$_p" in /*) _kept="${_kept:+${_kept}:}${_p}" ;; esac; done; set +f; IFS="$_i"; }
_full_parts "${PATH:-}"; export PATH="${_kept:-/usr/bin:/bin}"
_full_parts "${PYTHONPATH:-}"; if [ -n "$_kept" ]; then export PYTHONPATH="$_kept"; else unset PYTHONPATH; fi

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SYSTEMD_USER_DIR="${XDG_CONFIG_HOME:-$HOME/.config}/systemd/user"

echo "=== Whisper Digest Weekly Cron Setup ==="
echo ""

# 1. Create systemd user directory if needed.
mkdir -p "$SYSTEMD_USER_DIR"

# 2. Copy service + timer files.
cp "${SCRIPT_DIR}/wizard-library-whisper-digest.service" "$SYSTEMD_USER_DIR/"
cp "${SCRIPT_DIR}/wizard-library-whisper-digest.timer" "$SYSTEMD_USER_DIR/"
echo "[OK] Service and timer files installed to ${SYSTEMD_USER_DIR}/"

# 3. Reload systemd daemon.
systemctl --user daemon-reload
echo "[OK] systemd user daemon reloaded"

# 4. Enable and start the timer.
systemctl --user enable wizard-library-whisper-digest.timer
systemctl --user start wizard-library-whisper-digest.timer
echo "[OK] Timer enabled and started"

# 5. Verify.
echo ""
echo "=== Timer Status ==="
systemctl --user status wizard-library-whisper-digest.timer --no-pager || true
echo ""
echo "=== Next Trigger ==="
systemctl --user list-timers wizard-library-whisper-digest.timer --no-pager || true
echo ""
echo "=== Setup Complete ==="
echo "The whisper digest will run every Friday at 8:00 AM local time."
echo "Manual trigger: systemctl --user start wizard-library-whisper-digest.service"
echo "View logs: journalctl --user -u wizard-library-whisper-digest.service --since today"
