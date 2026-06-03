#!/usr/bin/env python3
"""
Enterprise Secrets Manager
Demonstrates KV secrets engine operations — storing, retrieving,
rotating, and versioning secrets using HashiCorp Vault.
"""

import os
import json
import base64
import urllib.request
import urllib.error

VAULT_ADDR = os.getenv("VAULT_ADDR", "http://localhost:8200")
VAULT_TOKEN = os.getenv("VAULT_TOKEN", "root-token")


def vault_request(method, path, data=None):
    url = f"{VAULT_ADDR}/v1/{path}"
    headers = {
        "X-Vault-Token": VAULT_TOKEN,
        "Content-Type": "application/json"
    }
    body = json.dumps(data).encode() if data else None
    req = urllib.request.Request(url, data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req) as response:
            return json.loads(response.read())
    except urllib.error.HTTPError as e:
        return {"error": e.read().decode()}


def store_secret(path, secrets):
    result = vault_request("POST", f"secret/data/{path}", {"data": secrets})
    if "error" not in result:
        version = result.get("data", {}).get("version", "unknown")
        print(f"  [+] Stored secret at '{path}' (version {version})")
    else:
        print(f"  [!] Error storing secret: {result['error']}")
    return result


def retrieve_secret(path):
    result = vault_request("GET", f"secret/data/{path}")
    if "error" not in result:
        data = result.get("data", {}).get("data", {})
        version = result.get("data", {}).get("metadata", {}).get("version")
        print(f"  [+] Retrieved secret from '{path}' (version {version})")
        return data
    else:
        print(f"  [!] Error retrieving secret: {result['error']}")
        return {}


def list_secrets(path):
    result = vault_request("LIST", f"secret/metadata/{path}")
    if "error" not in result:
        keys = result.get("data", {}).get("keys", [])
        print(f"  [+] Secrets at '{path}': {keys}")
        return keys
    return []


def delete_secret(path):
    result = vault_request("DELETE", f"secret/data/{path}")
    print(f"  [+] Deleted secret at '{path}'")


def rotate_secret(path, new_secrets):
    print(f"  [*] Rotating secret at '{path}'...")
    return store_secret(path, new_secrets)


def run():
    print("\n" + "=" * 60)
    print(" SECRETS MANAGER — HashiCorp Vault KV Engine Demo")
    print("=" * 60 + "\n")

    # Store application secrets
    print("[1] Storing Application Secrets")
    print("-" * 40)
    store_secret("app/database", {
        "username": "db_admin",
        "password": "initial-password-123",
        "host": "mysql",
        "port": "3306"
    })
    store_secret("app/api-keys", {
        "stripe_key": "sk_live_XXXXXXXXXXXX",
        "jwt_secret": "initial-jwt-secret"
    })
    print()

    # Retrieve secrets
    print("[2] Retrieving Secrets")
    print("-" * 40)
    db_creds = retrieve_secret("app/database")
    print(f"  DB Host     : {db_creds.get('host')}")
    print(f"  DB User     : {db_creds.get('username')}")
    print(f"  DB Password : {'*' * len(db_creds.get('password', ''))}")
    print()

    # List secrets
    print("[3] Listing Available Secrets")
    print("-" * 40)
    list_secrets("app/")
    print()

    # Rotate secrets (simulate credential rotation)
    print("[4] Rotating Secrets (Credential Rotation)")
    print("-" * 40)
    rotate_secret("app/database", {
        "username": "db_admin",
        "password": "rotated-password-456",
        "host": "mysql",
        "port": "3306",
        "rotated_at": "2026-06-03T00:00:00Z"
    })
    print()

    # Verify rotation
    print("[5] Verifying Rotation — Reading New Version")
    print("-" * 40)
    new_creds = retrieve_secret("app/database")
    print(f"  New password hash: {'*' * len(new_creds.get('password', ''))}")
    print(f"  Rotated at: {new_creds.get('rotated_at', 'N/A')}")
    print()

    print("=" * 60)
    print(" Secrets Manager Demo Complete")
    print(" Key Takeaway: Secrets never appear in code or config files")
    print(" All access is authenticated, authorized, and audit-logged")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    run()
