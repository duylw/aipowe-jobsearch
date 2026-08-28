#!/usr/bin/env python3
"""
Job Aggregator - Solr Schema Bootstrap Script
Configures the Managed Schema on Apache Solr 9.x Core 'job_listings' via the Schema API.
"""

import sys
import os
import urllib.request
import json
from typing import Dict, Any, List

# Ensure backend root is in sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from app.core.config import settings

SOLR_SCHEMA_API = f"{settings.sync_solr_url}/schema"

SCHEMA_FIELDS = [
    # Core identifiers
    {"name": "company_id", "type": "string", "indexed": True, "stored": True},
    {"name": "category_id", "type": "pint", "indexed": True, "stored": True},
    {"name": "category_name", "type": "text_general", "indexed": True, "stored": True},
    {"name": "category_facet", "type": "string", "indexed": True, "stored": True},
    
    # Text Fields for Full-Text BM25 Search
    {"name": "title", "type": "text_general", "indexed": True, "stored": True},
    {"name": "description", "type": "text_general", "indexed": True, "stored": True},
    {"name": "requirements", "type": "text_general", "indexed": True, "stored": True},
    {"name": "company_name", "type": "text_general", "indexed": True, "stored": True},
    {"name": "company_facet", "type": "string", "indexed": True, "stored": True},
    {"name": "location", "type": "text_general", "indexed": True, "stored": True},
    {"name": "location_facet", "type": "string", "indexed": True, "stored": True},
    
    # Multi-valued Skills
    {"name": "skills", "type": "text_general", "indexed": True, "stored": True, "multiValued": True},
    {"name": "skills_facet", "type": "string", "indexed": True, "stored": True, "multiValued": True},
    
    # Filtering & Faceting Attributes
    {"name": "experience_level", "type": "string", "indexed": True, "stored": True},
    {"name": "employment_type", "type": "string", "indexed": True, "stored": True},
    {"name": "min_salary", "type": "pint", "indexed": True, "stored": True},
    {"name": "max_salary", "type": "pint", "indexed": True, "stored": True},
    {"name": "currency", "type": "string", "indexed": True, "stored": True},
    {"name": "is_remote", "type": "boolean", "indexed": True, "stored": True},
    {"name": "is_active", "type": "boolean", "indexed": True, "stored": True},
    {"name": "posted_at", "type": "pdate", "indexed": True, "stored": True},
    {"name": "created_at", "type": "pdate", "indexed": True, "stored": True}
]


def post_schema_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        SOLR_SCHEMA_API,
        data=data,
        headers={"Content-Type": "application/json", "User-Agent": "JobAggregatorBootstrap/1.0"},
        method="POST"
    )
    with urllib.request.urlopen(req, timeout=10) as resp:
        return json.loads(resp.read().decode("utf-8"))


def get_existing_fields() -> List[str]:
    url = f"{SOLR_SCHEMA_API}/fields"
    req = urllib.request.Request(url, headers={"User-Agent": "JobAggregatorBootstrap/1.0"})
    with urllib.request.urlopen(req, timeout=10) as resp:
        data = json.loads(resp.read().decode("utf-8"))
        return [f["name"] for f in data.get("fields", [])]


def setup_solr_schema():
    print("=" * 70)
    print(f"[*] Setting up Apache Solr Schema on Core: {settings.SOLR_CORE}")
    print(f"    Schema Endpoint: {SOLR_SCHEMA_API}")
    print("=" * 70)

    try:
        existing_fields = get_existing_fields()
        print(f"[*] Found {len(existing_fields)} existing fields in Solr schema.")

        fields_to_add = []
        fields_to_replace = []

        for field in SCHEMA_FIELDS:
            if field["name"] in existing_fields:
                fields_to_replace.append(field)
            else:
                fields_to_add.append(field)

        # 1. Add new fields
        if fields_to_add:
            print(f"[*] Adding {len(fields_to_add)} new fields...")
            for f in fields_to_add:
                res = post_schema_payload({"add-field": f})
                print(f"    [+] Added field: '{f['name']}' ({f['type']})")

        # 2. Replace existing fields
        if fields_to_replace:
            print(f"[*] Updating {len(fields_to_replace)} existing fields...")
            for f in fields_to_replace:
                res = post_schema_payload({"replace-field": f})
                print(f"    [~] Replaced field: '{f['name']}' ({f['type']})")

        print("=" * 70)
        print(">>> SOLR SCHEMA SETUP SUCCESSFUL! <<<")
        print("=" * 70)
    except Exception as e:
        print(f"[ERROR] Failed to setup Solr schema: {e}")
        sys.exit(1)


if __name__ == "__main__":
    setup_solr_schema()
