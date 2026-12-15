"""Check that AWS and Bedrock work: one Converse call to the chat model."""

import boto3

from config import CHAT_MODEL_ID, REGION

def main():
    """Ask one question, print the reply, the token usage and the latency."""
    client = boto3.client("bedrock-runtime", region_name=REGION)
    
    response = client.converse(
        modelId=CHAT_MODEL_ID,
        system=[{"text": "You answer for an online shop's help centre in one sentence."}],
        messages=[{"role": "user", "content": [{"text": "How do I reset my password?"}]}],
        inferenceConfig={"maxTokens": 100, "temperature": 0.2},
    )
    
    print(response["output"]["message"]["content"][0]["text"])
    print(response["usage"])
    print(response["stopReason"], response["metrics"]["latencyMs"], "ms")
    
if __name__ == "__main__":
    main()



