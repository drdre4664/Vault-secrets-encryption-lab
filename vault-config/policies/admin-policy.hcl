# Admin Policy
# Grants full administrative access to Vault
# Should only be assigned to security administrators

path "*" {
  capabilities = ["create", "read", "update", "delete", "list", "sudo"]
}
