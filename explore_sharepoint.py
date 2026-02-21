"""SharePoint On-Premises List Explorer

This script connects to Walmart's on-premises SharePoint server
and fetches data from the Janitorial App list.

Uses NTLM authentication with your Windows credentials.
"""

import json
import getpass
import os
import sys
from typing import Any

# Fix Windows console encoding for Unicode
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

try:
    import requests
    from requests_ntlm import HttpNtlmAuth
except ImportError:
    print("Installing required packages...")
    import subprocess
    subprocess.check_call(["uv", "pip", "install", "requests", "requests-ntlm",
                          "--index-url", "https://pypi.ci.artifacts.walmart.com/artifactory/api/pypi/external-pypi/simple",
                          "--allow-insecure-host", "pypi.ci.artifacts.walmart.com"])
    import requests
    from requests_ntlm import HttpNtlmAuth


# Configuration
SHAREPOINT_SITE = "https://teams.wal-mart.com/sites/JanitorialApp"
LIST_NAME = "Perishable Ship Mens Restrooms"


def get_credentials() -> tuple[str, str]:
    """Get Windows credentials for NTLM auth."""
    username = os.environ.get("USERNAME") or os.environ.get("USER")
    domain = os.environ.get("USERDOMAIN", "WNT")
    
    print(f"\n[AUTH] SharePoint Authentication")
    print(f"   Detected user: {domain}\\{username}")
    
    use_detected = input("   Use this account? (Y/n): ").strip().lower()
    
    if use_detected in ("", "y", "yes"):
        full_username = f"{domain}\\{username}"
    else:
        full_username = input("   Enter username (DOMAIN\\username): ").strip()
    
    password = getpass.getpass("   Enter password: ")
    
    return full_username, password


def make_sharepoint_request(url: str, auth: HttpNtlmAuth) -> dict[str, Any] | None:
    """Make a request to SharePoint REST API."""
    headers = {
        "Accept": "application/json;odata=verbose",
        "Content-Type": "application/json;odata=verbose",
    }
    
    try:
        response = requests.get(url, auth=auth, headers=headers, verify=True, timeout=30)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.SSLError:
        print("   [WARN] SSL verification failed, retrying without verification...")
        response = requests.get(url, auth=auth, headers=headers, verify=False, timeout=30)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"   [ERROR] Request failed: {e}")
        return None


def get_list_schema(auth: HttpNtlmAuth) -> list[dict[str, Any]]:
    """Fetch the list schema (columns/fields)."""
    url = f"{SHAREPOINT_SITE}/_api/web/lists/getbytitle('{LIST_NAME}')/fields?$filter=Hidden eq false and ReadOnlyField eq false"
    
    print("\n[SCHEMA] Fetching list schema...")
    result = make_sharepoint_request(url, auth)
    
    if not result:
        return []
    
    fields = result.get("d", {}).get("results", [])
    
    useful_fields = []
    for field in fields:
        field_info = {
            "name": field.get("InternalName"),
            "title": field.get("Title"),
            "type": field.get("TypeAsString"),
            "required": field.get("Required", False),
            "description": field.get("Description", ""),
        }
        if field_info["name"] not in ("ContentType", "Attachments", "_ModerationComments"):
            useful_fields.append(field_info)
    
    return useful_fields


def get_list_items(auth: HttpNtlmAuth, top: int = 20) -> list[dict[str, Any]]:
    """Fetch recent items from the list."""
    url = f"{SHAREPOINT_SITE}/_api/web/lists/getbytitle('{LIST_NAME}')/items?$top={top}&$orderby=Created desc"
    
    print(f"\n[DATA] Fetching last {top} items...")
    result = make_sharepoint_request(url, auth)
    
    if not result:
        return []
    
    return result.get("d", {}).get("results", [])


def display_schema(fields: list[dict[str, Any]]) -> None:
    """Display the list schema in a readable format."""
    print("\n" + "="*60)
    print("[SCHEMA] LIST SCHEMA: Perishable Ship Mens Restrooms")
    print("="*60)
    
    for field in fields:
        required_marker = "*" if field["required"] else " "
        print(f"  {required_marker} {field['title']:<30} ({field['type']})")
        if field["description"]:
            print(f"      -> {field['description']}")
    
    print(f"\n   Total fields: {len(fields)}")
    print("   (* = required)")


def display_items(items: list[dict[str, Any]], fields: list[dict[str, Any]]) -> None:
    """Display sample items from the list."""
    print("\n" + "="*60)
    print("[DATA] SAMPLE DATA (Recent Items)")
    print("="*60)
    
    if not items:
        print("   No items found.")
        return
    
    field_names = [f["name"] for f in fields]
    
    for i, item in enumerate(items[:5], 1):
        print(f"\n  [ITEM] Item {i} (ID: {item.get('Id', 'N/A')})")
        print("  " + "-"*40)
        
        for key, value in item.items():
            if key.startswith(("__", "odata")) or key in ("Id", "ID"):
                continue
            if isinstance(value, dict):
                continue
            if value is not None and value != "":
                str_value = str(value)
                if len(str_value) > 50:
                    str_value = str_value[:47] + "..."
                print(f"    {key}: {str_value}")


def save_to_json(fields: list[dict[str, Any]], items: list[dict[str, Any]]) -> None:
    """Save schema and data to JSON files."""
    with open("schema.json", "w", encoding="utf-8") as f:
        json.dump(fields, f, indent=2)
    print("\n[SAVED] Schema saved to: schema.json")
    
    with open("sample_data.json", "w", encoding="utf-8") as f:
        json.dump(items, f, indent=2, default=str)
    print("[SAVED] Sample data saved to: sample_data.json")


def main() -> None:
    """Main entry point."""
    print("\n[PUPPY] SharePoint List Explorer")
    print("="*40)
    print(f"Site: {SHAREPOINT_SITE}")
    print(f"List: {LIST_NAME}")
    
    username, password = get_credentials()
    auth = HttpNtlmAuth(username, password)
    
    print("\n[CONNECT] Connecting to SharePoint...")
    
    fields = get_list_schema(auth)
    if fields:
        display_schema(fields)
    else:
        print("\n[ERROR] Could not fetch schema. Check credentials or permissions.")
        return
    
    items = get_list_items(auth, top=20)
    display_items(items, fields)
    
    save_to_json(fields, items)
    
    print("\n[SUCCESS] Done! Check schema.json and sample_data.json for full data.")
    print("[PUPPY] Now I can build you an app based on this schema!")


if __name__ == "__main__":
    import urllib3
    urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
    main()
