
import os
import json
import boto3
from dotenv import load_dotenv

load_dotenv()

embedding_model = os.getenv("BEDROCK_EMBEDDED_MODEL")
chat_model = os.getenv("bedrock_chat_model")
missing_models = [
    name
    for name, value in (
        ("BEDROCK_EMBEDDED_MODEL", embedding_model),
        ("bedrock_chat_model", chat_model),
    )
    if not value
]
if missing_models:
    raise ValueError(
        "Missing Bedrock model configuration in .env: "
        + ", ".join(missing_models)
    )

client = boto3.client(
    "bedrock-runtime",
    region_name=os.getenv("AWS_REGION"),
    aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID"),
    aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY"),
)

# Test 1: Amazon Titan Embeddings
embedding_response = client.invoke_model(
    modelId=embedding_model,
    body=json.dumps({
        "inputText": "Hello Amazon Bedrock",
        "dimensions": 1024,
        "normalize": True
    }),
    contentType="application/json",
    accept="application/json"
)

embedding_data = json.loads(
    embedding_response["body"].read()
)

print("Embedding dimension:", len(embedding_data["embedding"]))

# Test 2: Amazon Nova Lite
chat_response = client.converse(
    modelId=chat_model,
    messages=[
        {
            "role": "user",
            "content": [
                {"text": "Explain RAG in one sentence."}
            ]
        }
    ],
    inferenceConfig={"maxTokens": 200}
)

print(
    "Nova Response:",
    chat_response["output"]["message"]["content"][0]["text"]
)