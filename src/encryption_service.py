#!/usr/bin/env python3
"""
Encryption as a Service
Demonstrates Vault Transit Engine — encrypting and decrypting data
without the application ever managing encryption keys.
This mirrors enterprise solutions like Thales CipherTrust and AWS KMS.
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


def encrypt_data(plaintext, key_name="app-key"):
    encoded = base64.b64encode(plaintext.encode()).decode()
    result = vault_request("POST", f"transit/encrypt/{key_name}", {
        "plaintext": encoded
    })
    if "error" not in result:
        ciphertext = result["data"]["ciphertext"]
        print(f"  [+] Encrypted successfully")
        print(f"  Ciphertext: {ciphertext[:50]}...")
        return ciphertext
    else:
        print(f"  [!] Encryption error: {result['error']}")
        return None


def decrypt_data(ciphertext, key_name="app-key"):
    result = vault_request("POST", f"transit/decrypt/{key_name}", {
        "ciphertext": ciphertext
    })
    if "error" not in result:
        decoded = base64.b64decode(result["data"]["plaintext"]).decode()
        print(f"  [+] Decrypted successfully")
        return decoded
    else:
        print(f"  [!] Decryption error: {result['error']}")
        return None


def rotate_encryption_key(key_name="app-key"):
    result = vault_request("POST", f"transit/keys/{key_name}/rotate")
    if "error" not in result:
        print(f"  [+] Encryption key '{key_name}' rotated successfully")
        print(f"  Old ciphertexts can still be decrypted")
        print(f"  New encryptions use the latest key version")
    else:
        print(f"  [!] Key rotation error: {result['error']}")


def rewrap_ciphertext(ciphertext, key_name="app-key"):
    result = vault_request("POST", f"transit/rewrap/{key_name}", {
        "ciphertext": ciphertext
    })
    if "error" not in result:
        new_ciphertext = result["data"]["ciphertext"]
        print(f"  [+] Ciphertext rewrapped to latest key version")
        return new_ciphertext
    else:
        print(f"  [!] Rewrap error: {result['error']}")
        return None


def run():
    print("\n" + "=" * 60)
    print(" ENCRYPTION SERVICE — Vault Transit Engine Demo")
    print(" (Equivalent to Thales CipherTrust / AWS KMS)")
    print("=" * 60 + "\n")

    sensitive_data = [
        ("Customer SSN", "123-45-6789"),
        ("Credit Card", "4532-1234-5678-9012"),
        ("Account Number", "ACC-987654321"),
        ("API Secret", "sk_live_abc123xyz789"),
    ]

    ciphertexts = {}

    # Encrypt sensitive data
    print("[1] Encrypting Sensitive Data (Encryption as a Service)")
    print("-" * 40)
    for label, value in sensitive_data:
        print(f"\n  Data Type : {label}")
        print(f"  Plaintext : {value}")
        ct = encrypt_data(value)
        if ct:
            ciphertexts[label] = ct
    print()

    # Decrypt data
    print("[2] Decrypting Data (Authorized Application)")
    print("-" * 40)
    for label, ct in ciphertexts.items():
        print(f"\n  Data Type  : {label}")
        decrypted = decrypt_data(ct)
        if decrypted:
            print(f"  Decrypted  : {decrypted}")
    print()

    # Rotate encryption key
    print("[3] Key Rotation (Zero-Downtime)")
    print("-" * 40)
    rotate_encryption_key("app-key")
    print()

    # Rewrap existing ciphertexts with new key
    print("[4] Rewrapping Existing Ciphertexts (Post-Rotation)")
    print("-" * 40)
    for label, ct in list(ciphertexts.items())[:2]:
        print(f"\n  Rewrapping: {label}")
        new_ct = rewrap_ciphertext(ct)
        if new_ct:
            ciphertexts[label] = new_ct

    print()
    print("=" * 60)
    print(" Encryption Service Demo Complete")
    print(" Key Takeaway: Application NEVER sees or manages keys")
    print(" Keys live only in Vault — apps only see ciphertext")
    print(" Key rotation happens without re-encrypting all data")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    run()
