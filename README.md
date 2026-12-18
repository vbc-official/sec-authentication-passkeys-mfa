# Modern Passwordless Auth with WebAuthn Passkeys and TOTP MFA (Xác thực không mật khẩu hiện đại với WebAuthn Passkeys và TOTP MFA)

> **Category / Danh mục:** Cybersecurity & AppSec | **Repository:** `vbc-official/sec-authentication-passkeys-mfa` | **License:** MIT

- **EN:** Designs and implements phishing-resistant authentication using FIDO2/WebAuthn passkeys, TOTP multi-factor authentication, secure recovery codes, and brute-force-resistant session flows.
- **VI:** **Xác thực không mật khẩu hiện đại với WebAuthn Passkeys và TOTP MFA** - Thiết kế và triển khai xác thực chống phishing bằng FIDO2/WebAuthn passkeys, xác thực đa yếu tố TOTP, mã khôi phục an toàn và quản lý phiên chống brute-force.

---

## 1. Overview & Core Capabilities / Tổng quan & Chức năng

This bilingual SEO skill equips AI agents and practitioners with a complete, repeatable execution workflow for **Modern Passwordless Auth with WebAuthn Passkeys and TOTP MFA** (**Xác thực không mật khẩu hiện đại với WebAuthn Passkeys và TOTP MFA**):
1. **Input Schema Enforcement / Kiểm tra đầu vào:** Validates 4 required input fields before execution begins.
2. **Structured 5-Step Workflow / Quy trình 5 bước chuẩn:** Guides execution from discovery and standards checks through final deliverable generation.
3. **Guardrails & Quality Gate / Kiểm soát chất lượng:** Enforces domain rules, highlights common failure modes, and provides a 4-item verification checklist.

## 2. When to Use & Sample Prompts / Khi nào sử dụng & Câu lệnh mẫu

- Building passwordless sign-in or upgrading legacy password-only authentication to passkeys and MFA.
- Hardening high-privilege admin portals, financial workflows, or SaaS customer accounts against credential phishing.
- Implementing MFA enrollment, step-up authentication, and account recovery flows.

**Sample Prompts (EN / VI):**
- *"Use `sec-authentication-passkeys-mfa` to execute Modern Passwordless Auth with WebAuthn Passkeys and TOTP MFA for my current project."*
- *"Áp dụng skill `sec-authentication-passkeys-mfa` (Xác thực không mật khẩu hiện đại với WebAuthn Passkeys và TOTP MFA) cho dự án hiện tại và xuất checklist nghiệm thu."*
- *"Generate the required input template and verification checklist for Modern Passwordless Auth with WebAuthn Passkeys and TOTP MFA."*

## 3. Core Principles & Standards / Nguyên tắc & Tiêu chuẩn

- Prefer FIDO2/WebAuthn passkeys as primary or MFA credentials because they are origin-bound and immune to credential phishing.
- Never store raw TOTP secrets or recovery codes in plaintext; encrypt TOTP seeds at rest and hash single-use recovery codes.
- Enforce cryptographic challenge freshness, strict Relying Party ID (rpId) matching, and replay protection on every assertion.

## 4. Required Inputs / Dữ liệu đầu vào

| Input Field | Requirement & Format |
| :--- | :--- |
| **Relying Party Origin & ID** | Exact domain (rpId) and allowed HTTPS origins for WebAuthn ceremonies. |
| **User & Credential Schema** | Database tables or identity provider model for users, credentials, and MFA factors. |
| **Session Architecture** | Cookie-based sessions or short-lived access/refresh tokens with revocation support. |
| **Recovery Policy** | Requirements for backup MFA factors, recovery codes, and support-assisted reset. |

**Sample JSON Payload (`input.json`):**
```json
{
  "Relying Party Origin & ID": "<Exact domain (rpId) and allowed HTTPS origins fo>",
  "User & Credential Schema": "<Database tables or identity provider model for u>",
  "Session Architecture": "<Cookie-based sessions or short-lived access/refr>",
  "Recovery Policy": "<Requirements for backup MFA factors, recovery co>"
}
```

## 5. Step-by-Step Workflow / Quy trình thực hiện từng bước

### Step 1: Implement WebAuthn Registration Ceremony
  - Generate a cryptographically random 32-byte challenge stored server-side with a short TTL (60-120 seconds) bound to the user session.
  - Verify clientDataJSON.type, origin, challenge, rpIdHash, userPresence/userVerification flags, and store credentialId, publicKey, and signCount.

### Step 2: Implement WebAuthn Authentication Ceremony
  - Issue a fresh single-use challenge and verify the assertion signature against the stored COSE public key.
  - Check and update signCount to detect cloned authenticators when non-zero counters regress.

### Step 3: Add TOTP MFA and Recovery Codes
  - Generate 160-bit random TOTP secrets (RFC 6238, SHA-1/SHA-256, 6 digits, 30s step), encrypt with KMS/AEAD at rest, and allow +/- 1 time-step skew.
  - Generate 8-10 high-entropy single-use recovery codes, store only salted Argon2id/SHA-256 hashes, and mark used codes atomically.

### Step 4: Enforce Step-Up Auth and Rate Limiting
  - Require fresh MFA/passkey verification before sensitive actions (email change, API key creation, payout, MFA disable).
  - Apply per-account and per-IP rate limiting with exponential backoff on failed TOTP and login attempts.

### Step 5: Verify Edge Cases and Session Binding
  - Rotate session identifiers immediately upon authentication and MFA elevation to prevent session fixation.
  - Test cross-origin rejection, expired challenge rejection, and recovery-code exhaustion flows.

## 6. Rules, Formulas & Guardrails / Quy tắc & Định mức kiểm soát

- Challenge Entropy: Minimum 16 bytes (recommended 32 bytes) from a CSPRNG, single-use, deleted immediately after verification.
- TOTP Replay Guard: Reject reuse of the same TOTP code within its valid 30-second window (store last accepted time-step per user).
- Session Elevation Rule: Rotate session ID on login and record auth_time and amr (Authentication Methods References) claims.

## 7. Common Pitfalls & Verification Checklist / Lỗi thường gặp & Checklist nghiệm thu

### Common Pitfalls to Avoid
- [!] Allowing wildcard or unvalidated Origin headers during WebAuthn verification, breaking phishing resistance.
- [!] Not invalidating WebAuthn challenges after first use, enabling replay attacks within the TTL.
- [!] Returning different error messages for unknown email vs. wrong password/code, enabling user enumeration.

### Verification Checklist
- [ ] Server-side WebAuthn registration and assertion verification endpoints with strict rpId/origin checks.
- [ ] Encrypted TOTP enrollment/verification module with replay-window tracking and hashed single-use recovery codes.
- [ ] Step-up authentication middleware for sensitive account mutations.
- [ ] Automated test suite covering challenge replay, wrong origin, invalid TOTP, and recovery code consumption.

## 8. Installation & Repository Layout / Hướng dẫn Cài đặt & Cấu trúc Kho

### Quick Install / Cài đặt nhanh
```bash
git clone https://github.com/vbc-official/sec-authentication-passkeys-mfa.git
```

- **Antigravity Plugin:** Copy this repository into `%USERPROFILE%\.gemini\config\plugins\sec-authentication-passkeys-mfa` (Windows) or `~/.gemini/config/plugins/sec-authentication-passkeys-mfa` (macOS/Linux).
- **Standalone Skill (Antigravity / Claude Code / Codex / Cursor / Gemini CLI):** Copy `skills/sec-authentication-passkeys-mfa/` into `.agents/skills/sec-authentication-passkeys-mfa` or `.claude/skills/sec-authentication-passkeys-mfa`.

### Repository Layout / Cấu trúc tệp
```text
sec-authentication-passkeys-mfa/
├── SKILL.md                              # Bilingual EN/VI agent instruction specification
├── skills/sec-authentication-passkeys-mfa/SKILL.md         # Plugin-compatible skill path
├── plugin.json                           # Antigravity plugin manifest
├── README.md                             # Bilingual EN/VI user & SEO guide
└── assets/icon.svg
```

## License / Giấy phép

MIT License - Copyright (c) 2026 Vietnam Enterprise Community Development Co., Ltd. (VBC).
