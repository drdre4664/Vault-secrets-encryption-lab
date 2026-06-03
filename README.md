# HashiCorp Vault — Enterprise Secrets Management & Encryption Lab

## Overview
A production-grade secrets management and encryption lab built with HashiCorp Vault,
demonstrating enterprise security patterns used in regulated financial environments.
Covers secrets management, dynamic credentials, encryption as a service, tokenization,
and PKI certificate management — aligned to CIS benchmarks and financial industry standards.

## Architecture
```
┌─────────────────────────────────────────────────────────┐
│                    Applications                          │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────┐ │
│  │  Python App │  │  DB Client  │  │  PKI Consumer   │ │
│  └──────┬──────┘  └──────┬──────┘  └────────┬────────┘ │
└─────────┼────────────────┼─────────────────-┼───────────┘
          │                │                  │
          ▼                ▼                  ▼
┌─────────────────────────────────────────────────────────┐
│                  HashiCorp Vault                         │
│  ┌────────────┐ ┌──────────────┐ ┌───────────────────┐ │
│  │  KV Store  │ │Transit Engine│ │   PKI Engine      │ │
│  │ (Secrets)  │ │(Encrypt/Tok) │ │ (Certificates)    │ │
│  └────────────┘ └──────────────┘ └───────────────────┘ │
│  ┌────────────┐ ┌──────────────┐                        │
│  │  Database  │ │  Audit Log   │                        │
│  │  Secrets   │ │  (All Access)│                        │
│  └────────────┘ └──────────────┘                        │
└─────────────────────────────────────────────────────────┘
          │
          ▼
┌─────────────────┐
│   MySQL (DB)    │
│ Dynamic Creds   │
└─────────────────┘
```

## Enterprise Security Capabilities Demonstrated

| Capability | Implementation | Industry Equivalent |
|-----------|---------------|---------------------|
| Secrets Management | Vault KV Engine | CyberArk, AWS Secrets Manager |
| Encryption as a Service | Vault Transit Engine | Thales CipherTrust, AWS KMS |
| Tokenization | Transit + Python client | Voltage, Thales CTE |
| Dynamic Database Credentials | Vault Database Engine | PAM solutions |
| PKI / Certificate Management | Vault PKI Engine | Internal CA, DigiCert |
| Audit Logging | Vault Audit Device | SIEM integration |
| Policy-Based Access Control | Vault Policies (HCL) | RBAC, ABAC |

## Secrets Engines Used
- **KV (Key-Value)** — Store and retrieve application secrets
- **Transit** — Encrypt/decrypt data and tokenize sensitive values without storing them
- **PKI** — Issue and manage TLS certificates
- **Database** — Generate dynamic, short-lived database credentials

## Repository Structure
```
vault-secrets-encryption-lab/
├── docker-compose.yml          # Vault + MySQL stack
├── vault-config/
│   ├── vault.hcl               # Vault server configuration
│   └── policies/               # Access control policies
│       ├── app-policy.hcl
│       └── admin-policy.hcl
├── scripts/
│   ├── init-vault.sh           # Initialize and configure Vault
│   └── demo-all.sh             # Run full demonstration
├── src/
│   ├── secrets_manager.py      # KV secrets operations
│   ├── encryption_service.py   # Encrypt/decrypt via Transit engine
│   ├── tokenizer.py            # Tokenize sensitive data (PAN, SSN)
│   └── pki_client.py           # Certificate management
├── docs/
│   ├── architecture.md         # Detailed architecture decisions
│   ├── encryption-concepts.md  # Cryptography concepts explained
│   └── enterprise-patterns.md  # Real-world enterprise use cases
└── tests/
    └── test_vault_operations.py
```

## Quick Start
```bash
# Start Vault and MySQL
docker compose up -d

# Initialize and configure Vault
chmod +x scripts/init-vault.sh
./scripts/init-vault.sh

# Run full demonstration
python3 src/secrets_manager.py
python3 src/encryption_service.py
python3 src/tokenizer.py
```

## Key Concepts Covered
- **Seal/Unseal** — Vault starts sealed; requires unseal keys to decrypt master key
- **Root Token** — Initial superuser token, should be revoked after setup
- **Dynamic Secrets** — Vault creates unique, time-limited credentials per request
- **Encryption as a Service** — Apps encrypt data through Vault without managing keys
- **Tokenization** — Replace sensitive values with non-sensitive tokens that can be reversed
- **PKI** — Vault acts as internal Certificate Authority for mTLS

## Skills Demonstrated
- HashiCorp Vault administration and configuration
- Secrets management and rotation
- Encryption key management
- Tokenization of PII and PAN data
- PKI and certificate lifecycle management
- Python integration with Vault API
- Policy-based access control
- Audit logging and compliance
