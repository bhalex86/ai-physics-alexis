#!/usr/bin/env bash
# Lock or unlock the answer key and the result folders for the Claude Desktop trials.
#
#   bash hw8/answer_key_lock_alexis.sh lock     # before the trials
#   bash hw8/answer_key_lock_alexis.sh status   # check
#   bash hw8/answer_key_lock_alexis.sh unlock   # after all 60 rows are recorded
#
# lock:   puts the three answer-key files into a password-protected zip outside the
#         repository (asks for a password), deletes the readable copies, and makes the
#         result folders unreadable (chmod 000), so Claude Desktop cannot read any answer.
# unlock: unzips the key back into hw8/ (asks for the password) and restores permissions.
#
# Settings (environment variables):
#   CATS_PROJECT_DIR  data folder used by cats-tilt      (default ~/CATS_fresh)
#   KEY_ZIP           where the locked zip goes           (default ~/answer_key_locked.zip)
#   EXTRA_LOCK        other folders to lock, space-separated (default: none)
#
# While locked, `git status` shows the key files as deleted. Do not commit until unlocked.
set -euo pipefail

HW8="$(cd "$(dirname "$0")" && pwd)"
REPO="$(dirname "$HW8")"
PROJ="${CATS_PROJECT_DIR:-$HOME/CATS_fresh}"
PROJ="${PROJ/#\~/$HOME}"
ZIP="${KEY_ZIP:-$HOME/answer_key_locked.zip}"
KEYS=(ground_truth_alexis.json physics_check_alexis.csv planted_failures_alexis.json)
DIRS=("$REPO/results" "$REPO/cache" "$REPO/logs" "$PROJ/cache")
FILES=("$REPO/stageAB_results.csv" "$PROJ/arepo_estimates_run_alexis.jsonl")
read -r -a EXTRA <<< "${EXTRA_LOCK:-}"

lock() {
  cd "$HW8"
  for f in "${KEYS[@]}"; do [ -f "$f" ] || { echo "missing hw8/$f: is it already locked?"; exit 1; }; done
  if [ -e "$ZIP" ]; then echo "$ZIP already exists: unlock first, or move it away"; exit 1; fi
  echo "Choose a password for the answer key (you will need it to unlock):"
  zip -e "$ZIP" "${KEYS[@]}"
  # delete the readable copies only if every file is in the zip
  for f in "${KEYS[@]}"; do unzip -l "$ZIP" | grep -q " $f\$" || { echo "zip check failed for $f; nothing deleted"; exit 1; }; done
  rm -f "${KEYS[@]}"
  for d in "${DIRS[@]}" ${EXTRA[@]+"${EXTRA[@]}"}; do if [ -e "$d" ]; then chmod 000 "$d"; fi; done
  for f in "${FILES[@]}"; do if [ -e "$f" ]; then chmod 000 "$f"; fi; done
  echo "LOCKED: key in $ZIP, readable copies deleted, result folders unreadable"
  status
}

unlock() {
  [ -f "$ZIP" ] || { echo "$ZIP not found"; exit 1; }
  echo "Enter the answer-key password:"
  unzip -o "$ZIP" -d "$HW8"
  for d in "${DIRS[@]}" ${EXTRA[@]+"${EXTRA[@]}"}; do if [ -e "$d" ]; then chmod 755 "$d"; fi; done
  for f in "${FILES[@]}"; do if [ -e "$f" ]; then chmod 644 "$f"; fi; done
  echo "UNLOCKED: key back in hw8/, folders readable. The zip is kept at $ZIP; delete it when you no longer need it."
  status
}

status() {
  for f in "${KEYS[@]}"; do
    if [ -f "$HW8/$f" ]; then echo "  readable  hw8/$f"; else echo "  absent    hw8/$f"; fi
  done
  for d in "${DIRS[@]}" "${FILES[@]}" ${EXTRA[@]+"${EXTRA[@]}"}; do
    [ -e "$d" ] || continue
    if [ -r "$d" ]; then echo "  readable  $d"; else echo "  LOCKED    $d"; fi
  done
  if [ -f "$ZIP" ]; then echo "  zip       $ZIP"; else echo "  no zip    $ZIP"; fi
}

case "${1:-}" in
  lock) lock ;;
  unlock) unlock ;;
  status) status ;;
  *) echo "usage: bash hw8/answer_key_lock_alexis.sh lock|unlock|status"; exit 2 ;;
esac
