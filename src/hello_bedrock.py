"""First Bedrock call: embed one sentence, ask one question, print token usage and cost."""
import json
import boto3

REGION = "eu-central-1"                      # Frankfurt
EMBED_MODEL = "amazon.titan-embed-text-v2:0"
CHAT_MODEL = "eu.amazon.nova-lite-v1:0"      # EU inference profile: requests stay in EU regions

# Prices in USD per 1M tokens. Check the Bedrock pricing page for eu-central-1 and update these.
EMBED_PRICE_IN = 0.02
CHAT_PRICE_IN, CHAT_PRICE_OUT = 0.078, 0.312

client = boto3.client("bedrock-runtime", region_name=REGION)


def embed(text: str) -> tuple[list[float], int]:
    body = json.dumps({"inputText": text, "dimensions": 512, "normalize": True})
    resp = client.invoke_model(modelId=EMBED_MODEL, body=body)
    data = json.loads(resp["body"].read())
    return data["embedding"], data["inputTextTokenCount"]


def ask(question: str) -> tuple[str, int, int]:
    resp = client.converse(
        modelId=CHAT_MODEL,
        messages=[{"role": "user", "content": [{"text": question}]}],
        inferenceConfig={"maxTokens": 200, "temperature": 0},
    )
    answer = resp["output"]["message"]["content"][0]["text"]
    usage = resp["usage"]
    return answer, usage["inputTokens"], usage["outputTokens"]


if __name__ == "__main__":
    vector, embed_tokens = embed("Machine guards must prevent contact with moving parts.")
    print(f"Embedding: {len(vector)} numbers, first three {vector[:3]}, {embed_tokens} tokens")

    answer, tok_in, tok_out = ask("In one sentence, what is lockout/tagout in manufacturing?")
    print(f"Answer: {answer}")
    print(f"Chat tokens: {tok_in} in, {tok_out} out")

    cost = (embed_tokens * EMBED_PRICE_IN + tok_in * CHAT_PRICE_IN + tok_out * CHAT_PRICE_OUT) / 1_000_000
    print(f"Estimated cost of this run: ${cost:.8f}")
