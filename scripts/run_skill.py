#!/usr/bin/env python3
"""Python runner and input validator for sec-authentication-passkeys-mfa."""

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

SKILL_SPEC: Dict[str, Any] = json.loads(r"""{
  "id": "153",
  "slug": "sec-authentication-passkeys-mfa",
  "title": "Modern Passwordless Auth with WebAuthn Passkeys and TOTP MFA",
  "description": "Designs and implements phishing-resistant authentication using FIDO2/WebAuthn passkeys, TOTP multi-factor authentication, secure recovery codes, and brute-force-resistant session flows.",
  "category": "Cybersecurity & AppSec",
  "language": "en",
  "nd30Compliant": false,
  "inputsRequired": [
    {
      "field": "Relying Party Origin & ID",
      "detail": "Exact domain (rpId) and allowed HTTPS origins for WebAuthn ceremonies."
    },
    {
      "field": "User & Credential Schema",
      "detail": "Database tables or identity provider model for users, credentials, and MFA factors."
    },
    {
      "field": "Session Architecture",
      "detail": "Cookie-based sessions or short-lived access/refresh tokens with revocation support."
    },
    {
      "field": "Recovery Policy",
      "detail": "Requirements for backup MFA factors, recovery codes, and support-assisted reset."
    }
  ],
  "workflowSteps": [
    {
      "stepTitle": "Implement WebAuthn Registration Ceremony",
      "actions": [
        "Generate a cryptographically random 32-byte challenge stored server-side with a short TTL (60-120 seconds) bound to the user session.",
        "Verify clientDataJSON.type, origin, challenge, rpIdHash, userPresence/userVerification flags, and store credentialId, publicKey, and signCount."
      ]
    },
    {
      "stepTitle": "Implement WebAuthn Authentication Ceremony",
      "actions": [
        "Issue a fresh single-use challenge and verify the assertion signature against the stored COSE public key.",
        "Check and update signCount to detect cloned authenticators when non-zero counters regress."
      ]
    },
    {
      "stepTitle": "Add TOTP MFA and Recovery Codes",
      "actions": [
        "Generate 160-bit random TOTP secrets (RFC 6238, SHA-1/SHA-256, 6 digits, 30s step), encrypt with KMS/AEAD at rest, and allow +/- 1 time-step skew.",
        "Generate 8-10 high-entropy single-use recovery codes, store only salted Argon2id/SHA-256 hashes, and mark used codes atomically."
      ]
    },
    {
      "stepTitle": "Enforce Step-Up Auth and Rate Limiting",
      "actions": [
        "Require fresh MFA/passkey verification before sensitive actions (email change, API key creation, payout, MFA disable).",
        "Apply per-account and per-IP rate limiting with exponential backoff on failed TOTP and login attempts."
      ]
    },
    {
      "stepTitle": "Verify Edge Cases and Session Binding",
      "actions": [
        "Rotate session identifiers immediately upon authentication and MFA elevation to prevent session fixation.",
        "Test cross-origin rejection, expired challenge rejection, and recovery-code exhaustion flows."
      ]
    }
  ],
  "rules": [
    "Challenge Entropy: Minimum 16 bytes (recommended 32 bytes) from a CSPRNG, single-use, deleted immediately after verification.",
    "TOTP Replay Guard: Reject reuse of the same TOTP code within its valid 30-second window (store last accepted time-step per user).",
    "Session Elevation Rule: Rotate session ID on login and record auth_time and amr (Authentication Methods References) claims."
  ],
  "pitfalls": [
    "Allowing wildcard or unvalidated Origin headers during WebAuthn verification, breaking phishing resistance.",
    "Not invalidating WebAuthn challenges after first use, enabling replay attacks within the TTL.",
    "Returning different error messages for unknown email vs. wrong password/code, enabling user enumeration."
  ],
  "checklist": [
    "Server-side WebAuthn registration and assertion verification endpoints with strict rpId/origin checks.",
    "Encrypted TOTP enrollment/verification module with replay-window tracking and hashed single-use recovery codes.",
    "Step-up authentication middleware for sensitive account mutations.",
    "Automated test suite covering challenge replay, wrong origin, invalid TOTP, and recovery code consumption."
  ]
}""")


def build_template() -> Dict[str, str]:
    """Create starter JSON keyed by every required field."""
    return {item["field"]: "" for item in SKILL_SPEC["inputsRequired"]}


def validate_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Validate input JSON against required fields."""
    missing: List[str] = []
    present: List[str] = []
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        val = payload.get(field)
        if val is None or (isinstance(val, str) and not val.strip()):
            missing.append(field)
        else:
            present.append(field)
    total = len(SKILL_SPEC["inputsRequired"])
    score = round((len(present) / total) * 100, 1) if total else 100.0
    return {
        "skill": SKILL_SPEC["slug"],
        "ready": len(missing) == 0,
        "readinessPercent": score,
        "presentFields": present,
        "missingFields": missing,
    }


def render_runbook(payload: Dict[str, Any]) -> str:
    """Render structured Markdown runbook from supplied inputs."""
    lines = [
        f"# Runbook: [{SKILL_SPEC['id']}] {SKILL_SPEC['title']}",
        f"- Category: {SKILL_SPEC['category']}",
        "",
        "## Provided Inputs",
    ]
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        lines.append(f"- **{field}**: {payload.get(field, '<missing>')}")
    lines.append("")
    lines.append("## Workflow Steps")
    for idx, step in enumerate(SKILL_SPEC["workflowSteps"], start=1):
        lines.append(f"{idx}. **{step['stepTitle']}**")
        for act in step["actions"]:
            lines.append(f"   - {act}")
    lines.append("")
    lines.append("## Checklist")
    for chk in SKILL_SPEC["checklist"]:
        lines.append(f"- [ ] {chk}")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=f"Runner for {SKILL_SPEC['slug']}")
    parser.add_argument("--info", action="store_true")
    parser.add_argument("--checklist", action="store_true")
    parser.add_argument("--template", metavar="FILE")
    parser.add_argument("--validate", metavar="FILE")
    parser.add_argument("--runbook", metavar="FILE")
    args = parser.parse_args()

    if args.template:
        out_path = Path(args.template)
        out_path.write_text(json.dumps(build_template(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Wrote starter input template to {out_path}")
        return 0
    if args.validate:
        data = json.loads(Path(args.validate).read_text(encoding="utf-8"))
        report = validate_payload(data)
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0 if report["ready"] else 2
    if args.runbook:
        data = json.loads(Path(args.runbook).read_text(encoding="utf-8"))
        print(render_runbook(data))
        return 0
    if args.checklist:
        for idx, chk in enumerate(SKILL_SPEC["checklist"], start=1):
            print(f"{idx}. [ ] {chk}")
        return 0

    print(json.dumps({
        "id": SKILL_SPEC["id"],
        "slug": SKILL_SPEC["slug"],
        "title": SKILL_SPEC["title"],
        "category": SKILL_SPEC["category"],
        "requiredInputCount": len(SKILL_SPEC["inputsRequired"]),
        "workflowStepCount": len(SKILL_SPEC["workflowSteps"]),
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
