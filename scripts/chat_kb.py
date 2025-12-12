import os
import boto3

# ----- config -----
REGION = os.getenv("AWS_REGION", "us-west-2")
KB_ID = os.getenv("BEDROCK_KB_ID")  # your KB id F4TXZ8NLNB etc.
MODEL_ID = "anthropic.claude-3-haiku-20240307-v1:0"

# NOTE: use *bedrock-agent-runtime* for Knowledge Bases
kb_client = boto3.client("bedrock-agent-runtime", region_name=REGION)


def query_kb(question: str) -> str:
    response = kb_client.retrieve_and_generate(
        input={"text": question},
        retrieveAndGenerateConfiguration={
            "type": "KNOWLEDGE_BASE",
            "knowledgeBaseConfiguration": {
                "knowledgeBaseId": KB_ID,
                "modelArn": f"arn:aws:bedrock:{REGION}::foundation-model/{MODEL_ID}",
            },
        },
    )

    return response["output"]["text"]


def main():
    print("Type 'exit' to quit.\n")

    while True:
        q = input("\n? Your question: ").strip()
        if q.lower() == "exit":
            break
        if not q:
            continue

        try:
            answer = query_kb(q)
            print("\n> Answer:\n", answer)
        except Exception as e:
            print("\n[Error]", e)


if __name__ == "__main__":
    main()
