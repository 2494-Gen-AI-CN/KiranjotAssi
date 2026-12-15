"""A help-centre chatbot that answers customers through Amazon Bedrock."""
from langchain_aws import ChatBedrockConverse
from config import CHAT_MODEL_ID, REGION


def make_model():
    """Build the chat model: Nova Lite on Bedrock, through LangChain."""
    return ChatBedrockConverse(model=CHAT_MODEL_ID, region_name=REGION,
                               temperature=0.2, max_tokens=400)
 

def ask(question):
    """Send one question to the chat model and return the text of its reply."""
    reply = make_model().invoke(question)
    return reply.text

def main():
    """Ask one question and print the answer."""
    print(ask("How do I reset my password?"))

if __name__ == "__main__":
    main()




