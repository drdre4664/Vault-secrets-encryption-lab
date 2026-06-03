#!/bin/bash
# Vault Initialization Script
# Configures all secret engines, policies, and demo data

set -e

export VAULT_ADDR="http://localhost:8200"
export VAULT_TOKEN="root-token"

echo "============================================"
echo " HashiCorp Vault - Enterprise Setup"
echo "============================================"
echo ""

# Wait for Vault to be ready
echo "[*] Waiting for Vault to be ready..."
until vault status > /dev/null 2>&1; do
  sleep 2
done
echo "[+] Vault is ready"
echo ""

# Enable KV Secrets Engine
echo "[*] Enabling KV secrets engine..."
vault secrets enable -path=secret kv-v2 2>/dev/null || echo "    KV engine already enabled"

# Store application secrets
echo "[*] Storing application secrets..."
vault kv put secret/app/database \
  username="db_admin" \
  password="super-secret-db-pass" \
  host="mysql" \
  port="3306" \
  database="appdb"

vault kv put secret/app/api-keys \
  stripe_key="sk_live_XXXXXXXXXXXX" \
  sendgrid_key="SG.XXXXXXXXXXXX" \
  jwt_secret="my-super-secret-jwt-key"

vault kv put secret/app/config \
  environment="production" \
  log_level="info" \
  allowed_origins="https://app.example.com"

echo "[+] Secrets stored"
echo ""

# Enable Transit Engine (Encryption as a Service)
echo "[*] Enabling Transit encryption engine..."
vault secrets enable transit 2>/dev/null || echo "    Transit engine already enabled"

# Create encryption keys
vault write -f transit/keys/app-key
vault write -f transit/keys/tokenization-key
vault write transit/keys/pci-key type=aes256-gcm96

echo "[+] Encryption keys created"
echo ""

# Enable PKI Engine
echo "[*] Enabling PKI engine..."
vault secrets enable pki 2>/dev/null || echo "    PKI engine already enabled"
vault secrets tune -max-lease-ttl=8760h pki

# Generate root CA
vault write -field=certificate pki/root/generate/internal \
  common_name="vault-lab-root-ca" \
  ttl=8760h > /dev/null

# Configure PKI URLs
vault write pki/config/urls \
  issuing_certificates="http://localhost:8200/v1/pki/ca" \
  crl_distribution_points="http://localhost:8200/v1/pki/crl"

# Create certificate role
vault write pki/roles/app-cert \
  allowed_domains="example.com,localhost" \
  allow_subdomains=true \
  max_ttl=72h

echo "[+] PKI engine configured"
echo ""

# Write policies
echo "[*] Writing access policies..."
vault policy write app-policy /vault/config/policies/app-policy.hcl 2>/dev/null || \
vault policy write app-policy vault-config/policies/app-policy.hcl 2>/dev/null || true

vault policy write admin-policy /vault/config/policies/admin-policy.hcl 2>/dev/null || \
vault policy write admin-policy vault-config/policies/admin-policy.hcl 2>/dev/null || true

echo "[+] Policies written"
echo ""

echo "============================================"
echo " Vault Setup Complete!"
echo "============================================"
echo ""
echo " Vault UI:    http://localhost:8200"
echo " Token:       root-token"
echo ""
echo " Run demos:"
echo "   python3 src/secrets_manager.py"
echo "   python3 src/encryption_service.py"
echo "   python3 src/tokenizer.py"
echo ""
