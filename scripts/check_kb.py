#!/usr/bin/env python3
"""
Quick sanity check for the Bedrock Knowledge Base.

- Uses BEDROCK_KB_ID from environment
- Region comes from AWS_REGION (default: us-west-2)
- Prints basic info about the KB and its data sources
"""

import os
import sys
import json

import boto3
from botocore.exceptions import BotoCoreError, ClientError


def main() -> None:
    kb_id = os.environ.get("BEDROCK_KB_ID")
    if not kb_id:
        print("ERROR: BEDROCK_KB_ID environment variable is not set.", file=sys.stderr)
        print("Export it first, e.g.:", file=sys.stderr)
        print('  export BEDROCK_KB_ID="AMG1PEAWVP"', file=sys.stderr)
        sys.exit(1)

    region = os.environ.get("AWS_REGION", "us-west-2")

    print(f"Using region: {region}")
    print(f"Checking knowledge base ID: {kb_id}")
    print("-" * 60)

    client = boto3.client("bedrock-agent", region_name=region)

    try:
        kb_resp = client.get_knowledge_base(knowledgeBaseId=kb_id)
    except (BotoCoreError, ClientError) as e:
        print("❌ Failed to get knowledge base:", file=sys.stderr)
        print(e, file=sys.stderr)
        sys.exit(1)

    kb = kb_resp.get("knowledgeBase", {})
    print("✅ Knowledge Base details:")
    print(json.dumps(kb, indent=2, default=str))
    print("-" * 60)

    # List data sources attached to this KB (if any)
    try:
        ds_resp = client.list_data_sources(knowledgeBaseId=kb_id, maxResults=25)
        data_sources = ds_resp.get("dataSourceSummaries", [])
        print(f"Attached data sources ({len(data_sources)}):")
        print(json.dumps(data_sources, indent=2, default=str))
    except (BotoCoreError, ClientError) as e:
        print("⚠️  Could not list data sources:", file=sys.stderr)
        print(e, file=sys.stderr)

    print("-" * 60)
    print("Done.")


if __name__ == "__main__":
    main()
