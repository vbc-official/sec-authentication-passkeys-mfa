#!/usr/bin/env bash
set -euo pipefail

SKILL_ID="153"
SKILL_SLUG="sec-authentication-passkeys-mfa"
REPO_URL="https://github.com/vbc-official/sec-authentication-passkeys-mfa.git"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

show_help() {
  cat <<EOF
Usage: bash scripts/quickstart.sh [--info | --inputs | --checklist | --template FILE | --validate FILE | --install DIR]
Skill: [${SKILL_ID}] ${SKILL_SLUG}
EOF
}

show_info() {
  printf 'Skill ID: %s\n' "${SKILL_ID}"
  printf 'Slug:     %s\n' "${SKILL_SLUG}"
  printf 'Repo:     %s\n' "${REPO_URL}"
}

show_inputs() {
  printf 'Required inputs for %s:\n' "${SKILL_SLUG}"
  printf '  - %s: %s\n' "Relying Party Origin & ID" "Exact domain (rpId) and allowed HTTPS origins for WebAuthn ceremonies."
  printf '  - %s: %s\n' "User & Credential Schema" "Database tables or identity provider model for users, credentials, and MFA factors."
  printf '  - %s: %s\n' "Session Architecture" "Cookie-based sessions or short-lived access/refresh tokens with revocation support."
  printf '  - %s: %s\n' "Recovery Policy" "Requirements for backup MFA factors, recovery codes, and support-assisted reset."
}

show_checklist() {
  printf 'Verification checklist for %s:\n' "${SKILL_SLUG}"
  printf '%s\n' "1. [ ] Server-side WebAuthn registration and assertion verification endpoints with strict rpId/origin checks."
  printf '%s\n' "2. [ ] Encrypted TOTP enrollment/verification module with replay-window tracking and hashed single-use recovery codes."
  printf '%s\n' "3. [ ] Step-up authentication middleware for sensitive account mutations."
  printf '%s\n' "4. [ ] Automated test suite covering challenge replay, wrong origin, invalid TOTP, and recovery code consumption."
}

MODE="${1:---info}"
case "${MODE}" in
  --help|-h) show_help ;;
  --info) show_info ;;
  --inputs) show_inputs ;;
  --checklist) show_checklist ;;
  --template)
    OUT_FILE="${2:-input-template.json}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --template "${OUT_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --template "${OUT_FILE}"; fi
    ;;
  --validate)
    IN_FILE="${2:?Missing input JSON file path}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --validate "${IN_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --validate "${IN_FILE}"; fi
    ;;
  --install)
    TARGET_DIR="${2:-.agents/skills/${SKILL_SLUG}}"
    git clone "${REPO_URL}" "${TARGET_DIR}"
    ;;
  *)
    show_help
    exit 1
    ;;
esac
