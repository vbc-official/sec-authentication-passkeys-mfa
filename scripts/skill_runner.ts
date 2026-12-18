import fs from "node:fs";
import path from "node:path";

export interface SkillInputSpec {
  field: string;
  detail: string;
}

export interface WorkflowStepSpec {
  stepTitle: string;
  actions: string[];
}

export interface SkillSpecification {
  id: string;
  slug: string;
  title: string;
  description: string;
  category: string;
  language: string;
  inputsRequired: SkillInputSpec[];
  workflowSteps: WorkflowStepSpec[];
  rules: string[];
  pitfalls: string[];
  checklist: string[];
}

export interface ValidationSummary {
  slug: string;
  ready: boolean;
  readinessPercent: number;
  presentFields: string[];
  missingFields: string[];
}

export const SKILL_SPEC: SkillSpecification = {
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
};

export function createInputTemplate(): Record<string, string> {
  const template: Record<string, string> = {};
  for (const item of SKILL_SPEC.inputsRequired) {
    template[item.field] = "";
  }
  return template;
}

export function validateSkillInput(payload: Record<string, unknown>): ValidationSummary {
  const presentFields: string[] = [];
  const missingFields: string[] = [];
  for (const item of SKILL_SPEC.inputsRequired) {
    const raw = payload[item.field];
    const hasValue = raw !== undefined && raw !== null && String(raw).trim().length > 0;
    if (hasValue) presentFields.push(item.field);
    else missingFields.push(item.field);
  }
  const total = SKILL_SPEC.inputsRequired.length;
  const readinessPercent = total > 0 ? Math.round((presentFields.length / total) * 1000) / 10 : 100;
  return { slug: SKILL_SPEC.slug, ready: missingFields.length === 0, readinessPercent, presentFields, missingFields };
}

function runCli(): void {
  const args = process.argv.slice(2);
  if (args.includes("--checklist")) {
    console.log(SKILL_SPEC.checklist.map((item, idx) => `${idx + 1}. [ ] ${item}`).join("\n"));
    return;
  }
  const tplIdx = args.indexOf("--template");
  if (tplIdx !== -1 && args[tplIdx + 1]) {
    const outPath = path.resolve(args[tplIdx + 1]);
    fs.writeFileSync(outPath, JSON.stringify(createInputTemplate(), null, 2) + "\n", "utf8");
    console.log("Wrote template:", outPath);
    return;
  }
  const valIdx = args.indexOf("--validate");
  if (valIdx !== -1 && args[valIdx + 1]) {
    const parsed = JSON.parse(fs.readFileSync(path.resolve(args[valIdx + 1]), "utf8")) as Record<string, unknown>;
    const result = validateSkillInput(parsed);
    console.log(JSON.stringify(result, null, 2));
    if (!result.ready) process.exitCode = 2;
    return;
  }
  console.log(JSON.stringify({
    id: SKILL_SPEC.id,
    slug: SKILL_SPEC.slug,
    title: SKILL_SPEC.title,
    category: SKILL_SPEC.category,
    inputs: SKILL_SPEC.inputsRequired.map((x) => x.field),
  }, null, 2));
}

if (process.argv[1] && process.argv[1].endsWith("skill_runner.ts")) {
  runCli();
}
