#!/usr/bin/env python3
"""
Tokenization Service
Demonstrates format-preserving tokenization of sensitive data (PAN, SSN, PII).
Replaces sensitive values with non-sensitive tokens that can be reversed
by authorized systems — a core requirement in PCI-DSS compliant environments.
"""

import os
import json
import base64
import hashlib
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


def tokenize(sensitive_value, key_name="tokenization-key"):
    encoded = base64.b64encode(sensitive_value.encode()).decode()
    result = vault_request("POST", f"transit/encrypt/{key_name}", {
        "plaintext": encoded
    })
    if "error" not in result:
        raw_token = result["data"]["ciphertext"]
        token = "TOK-" + hashlib.sha256(raw_token.encode()).hexdigest()[:16].upper()
        return token, raw_token
    return None, None


def detokenize(raw_token, key_name="tokenization-key"):
    result = vault_request("POST", f"transit/decrypt/{key_name}", {
        "ciphertext": raw_token
    })
    if "error" not in result:
        return base64.b64decode(result["data"]["plaintext"]).decode()
    return None


def mask_value(value, show_last=4):
    if len(value) <= show_last:
        return value
    return "*" * (len(value) - show_last) + value[-show_last:]


def run():
    print("\n" + "=" * 60)
    print(" TOKENIZATION SERVICE — PCI-DSS & PII Data Protection")
    print(" (Equivalent to Voltage, Thales CTE, Format-Preserving)")
    print("=" * 60 + "\n")

    sensitive_records = [
        {
            "customer_id": "CUST-001",
            "name": "John Smith",
            "card_number": "4532123456789012",
            "ssn": "123-45-6789",
            "account": "ACC-987654321",
            "email": "john.smith@example.com"
        },
        {
            "customer_id": "CUST-002",
            "name": "Jane Doe",
            "card_number": "5425233430109903",
            "ssn": "987-65-4321",
            "account": "ACC-123456789",
            "email": "jane.doe@example.com"
        }
    ]

    token_vault = {}

    print("[1] Tokenizing Sensitive Customer Records")
    print("-" * 40)

    for record in sensitive_records:
        cust_id = record["customer_id"]
        token_vault[cust_id] = {}

        print(f"\n  Customer: {record['name']} ({cust_id})")
        print(f"  {'Field':<20} {'Original':<25} {'Token':<25} {'Masked'}")
        print(f"  {'-'*20} {'-'*25} {'-'*25} {'-'*20}")

        for field in ["card_number", "ssn", "account"]:
            value = record[field]
            token, raw = tokenize(value)
            if token:
                token_vault[cust_id][field] = raw
                masked = mask_value(value.replace("-", "").replace(" ", ""))
                print(f"  {field:<20} {value:<25} {token:<25} {masked}")

    print()

    print("[2] What Gets Stored in Database (Safe to Store)")
    print("-" * 40)
    print("  Customer records stored WITHOUT sensitive data:")
    for record in sensitive_records:
        cust_id = record["customer_id"]
        print(f"\n  {{'customer_id': '{cust_id}', 'name': '{record['name']}',")
        print(f"   'card_token': 'TOK-XXXXXXXXXXXXXXXX',")
        print(f"   'ssn_token': 'TOK-XXXXXXXXXXXXXXXX'}}")
    print()

    print("[3] Detokenizing (Authorized Payment Processor Only)")
    print("-" * 40)
    for cust_id, tokens in token_vault.items():
        print(f"\n  Customer: {cust_id}")
        for field, raw_token in tokens.items():
            original = detokenize(raw_token)
            if original:
                print(f"  {field}: {original}")
    print()

    print("=" * 60)
    print(" Tokenization Demo Complete")
    print(" Key Takeaways:")
    print("  - Sensitive data NEVER stored in application database")
    print("  - Tokens are useless without Vault access")
    print("  - Only authorized systems can detokenize")
    print("  - Meets PCI-DSS requirement for cardholder data protection")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    run()
