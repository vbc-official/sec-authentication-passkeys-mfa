---
name: sec-authentication-passkeys-mfa
description: >-
  Use when: Building passwordless sign-in or upgrading legacy password-only authentication to passkeys and MFA. Designs and implements phishing-resistant authentication using FIDO2/WebAuthn passkeys, TOTP multi-factor authentication, secure recovery codes, and brute-force-resistant session flows. Produces: Server-side WebAuthn registration and assertion verification endpoints with strict rpId/origin checks. | Kích hoạt khi cần: Xác thực không mật khẩu hiện đại với WebAuthn Passkeys và TOTP MFA - Thiết kế và triển khai xác thực chống phishing bằng FIDO2/WebAuthn passkeys, xác thực đa yếu tố TOTP, mã khôi phục an toàn và quản lý phiên chống brute-force..
---

# Modern Passwordless Auth with WebAuthn Passkeys and TOTP MFA (Xác thực không mật khẩu hiện đại với WebAuthn Passkeys và TOTP MFA)

> **Language Rule / Quy tắc ngôn ngữ:** Respond in the user's language (English or Vietnamese) or bilingually when requested.
> **Category / Danh mục:** Cybersecurity & AppSec | **Repository:** `vbc-official/sec-authentication-passkeys-mfa`
> **VI Summary:** Thiết kế và triển khai xác thực chống phishing bằng FIDO2/WebAuthn passkeys, xác thực đa yếu tố TOTP, mã khôi phục an toàn và quản lý phiên chống brute-force.

## 1. When to Use / Khi nào kích hoạt
- Building passwordless sign-in or upgrading legacy password-only authentication to passkeys and MFA.
- Hardening high-privilege admin portals, financial workflows, or SaaS customer accounts against credential phishing.
- Implementing MFA enrollment, step-up authentication, and account recovery flows.

## 2. Core Principles & Standards / Nguyên tắc & Tiêu chuẩn
- Prefer FIDO2/WebAuthn passkeys as primary or MFA credentials because they are origin-bound and immune to credential phishing.
- Never store raw TOTP secrets or recovery codes in plaintext; encrypt TOTP seeds at rest and hash single-use recovery codes.
- Enforce cryptographic challenge freshness, strict Relying Party ID (rpId) matching, and replay protection on every assertion.

## 3. Required Inputs / Dữ liệu đầu vào
| Input Field | Requirement & Format |
| :--- | :--- |
| **Relying Party Origin & ID** | Exact domain (rpId) and allowed HTTPS origins for WebAuthn ceremonies. |
| **User & Credential Schema** | Database tables or identity provider model for users, credentials, and MFA factors. |
| **Session Architecture** | Cookie-based sessions or short-lived access/refresh tokens with revocation support. |
| **Recovery Policy** | Requirements for backup MFA factors, recovery codes, and support-assisted reset. |

## 4. Step-by-Step Workflow / Quy trình thực hiện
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

## 5. Rules, Formulas & Guardrails / Quy tắc kiểm soát
- Challenge Entropy: Minimum 16 bytes (recommended 32 bytes) from a CSPRNG, single-use, deleted immediately after verification.
- TOTP Replay Guard: Reject reuse of the same TOTP code within its valid 30-second window (store last accepted time-step per user).
- Session Elevation Rule: Rotate session ID on login and record auth_time and amr (Authentication Methods References) claims.

## 6. Common Pitfalls & Verification Checklist / Lỗi thường gặp & Checklist nghiệm thu
### Common Pitfalls to Avoid
- [!] Allowing wildcard or unvalidated Origin headers during WebAuthn verification, breaking phishing resistance.
- [!] Not invalidating WebAuthn challenges after first use, enabling replay attacks within the TTL.
- [!] Returning different error messages for unknown email vs. wrong password/code, enabling user enumeration.

### Verification Checklist
- [ ] Server-side WebAuthn registration and assertion verification endpoints with strict rpId/origin checks.
- [ ] Encrypted TOTP enrollment/verification module with replay-window tracking and hashed single-use recovery codes.
- [ ] Step-up authentication middleware for sensitive account mutations.
- [ ] Automated test suite covering challenge replay, wrong origin, invalid TOTP, and recovery code consumption.
