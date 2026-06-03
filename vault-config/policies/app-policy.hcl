# Application Policy
# Grants application access to read secrets, encrypt/decrypt data,
# and generate dynamic database credentials

# Read application secrets
path "secret/data/app/*" {
  capabilities = ["read", "list"]
}

# Encrypt and decrypt data via Transit engine
path "transit/encrypt/app-key" {
  capabilities = ["update"]
}

path "transit/decrypt/app-key" {
  capabilities = ["update"]
}

# Tokenize sensitive data
path "transit/encrypt/tokenization-key" {
  capabilities = ["update"]
}

path "transit/decrypt/tokenization-key" {
  capabilities = ["update"]
}

# Generate dynamic database credentials
path "database/creds/app-role" {
  capabilities = ["read"]
}

# Issue TLS certificates
path "pki/issue/app-cert" {
  capabilities = ["create", "update"]
}
