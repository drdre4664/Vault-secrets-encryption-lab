# Encryption Concepts & Enterprise Patterns

## Encryption as a Service (EaaS)
Applications encrypt data by calling Vault's API rather than managing keys themselves.
The application never sees the encryption key — only the ciphertext.

**Enterprise equivalents:** Thales CipherTrust, AWS KMS, Azure Key Vault

**Why it matters:** If an application is compromised, the attacker gets ciphertexts
but cannot decrypt them without Vault access. Keys are centrally managed and rotated.

---

## Tokenization vs Encryption

| | Tokenization | Encryption |
|---|---|---|
| Output format | Short token (TOK-XXXX) | Long ciphertext |
| Reversible | Yes (with Vault) | Yes (with key) |
| Format preserving | Can be | Not typically |
| PCI-DSS scope | Reduces scope | Does not reduce scope |
| Use case | PAN, SSN storage | Data at rest/transit |

---

## Key Rotation
Vault supports zero-downtime key rotation:
1. New key version is created
2. New encryptions use the latest version
3. Old ciphertexts can still be decrypted with older key versions
4. Rewrap operation re-encrypts old data with new key version

**Why it matters:** Regulatory requirements (PCI-DSS, SOC2) mandate periodic key rotation.

---

## Dynamic Secrets
Instead of storing static database credentials, Vault generates unique,
short-lived credentials per request:

1. Application requests credentials from Vault
2. Vault creates a new database user with limited permissions
3. Credentials expire automatically after the lease period
4. If credentials are compromised, they expire quickly

**Why it matters:** Eliminates credential sprawl and reduces blast radius of breaches.

---

## PKI / Certificate Management
Vault acts as an internal Certificate Authority:
- Issues TLS certificates for services
- Manages certificate lifecycle (issue, renew, revoke)
- Enables mutual TLS (mTLS) between services
- Certificates can have short TTLs (hours/days) for security

**Enterprise equivalents:** DigiCert, Venafi, Microsoft CA

---

## Audit Logging
Every Vault operation is logged:
- Who accessed what secret
- When it was accessed
- From which IP address
- Whether it was successful

This provides a complete audit trail for compliance (SOX, PCI-DSS, HIPAA).
