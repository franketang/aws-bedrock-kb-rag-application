import boto3
import json
from botocore.exceptions import ClientError

# AWS clients
bedrock = boto3.client("bedrock-runtime", region_name="us-west-2")
bedrock_kb = boto3.client("bedrock-agent-runtime", region_name="us-west-2")

# Constants
MODEL_ID = "anthropic.claude-3-sonnet-20240229-v1:0"
KB_ID = "AN2A2UIZ9X"
MAX_CONTEXT_DOCS = 3


def valid_prompt(prompt: str) -> bool:
    if prompt is None:
        return False
    return len(str(prompt).strip()) > 0


def query_knowledge_base(query: str):
    try:
        response = bedrock_kb.retrieve(
            knowledgeBaseId=KB_ID,
            retrievalQuery={"text": query},
            retrievalConfiguration={
                "vectorSearchConfiguration": {
                    "numberOfResults": MAX_CONTEXT_DOCS
                }
            }
        )
        return response.get("retrievalResults", [])
    except Exception as e:
        print("KB ERROR:", e)
        return []


def generate_response(prompt: str, context_docs):
    try:
        context_text = "\n\n".join(
            doc.get("content", {}).get("text", "")
            for doc in (context_docs or [])
            if doc.get("content", {}).get("text")
        )

        body = {
            "anthropic_version": "bedrock-2023-05-31",
            "max_tokens": 400,
            "temperature": 0.2,
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": f"""
Use ONLY the following reference material.

--- CONTEXT START ---
{context_text}
--- CONTEXT END ---

Question: {prompt}
"""
                        }
                    ],
                }
            ],
        }

        response = bedrock.invoke_model(
            modelId=MODEL_ID,
            contentType="application/json",
            accept="application/json",
            body=json.dumps(body),
        )

        payload = json.loads(response["body"].read())
        return payload["content"][0]["text"].strip()

    except Exception as e:
        print("GENERATION ERROR:", e)
        return "Error generating response."
