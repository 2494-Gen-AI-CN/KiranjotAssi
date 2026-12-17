"""Prompt templates for the help-centre chatbot."""

from langchain_core.prompts import ChatPromptTemplate
from pathlib import Path
from langchain_core.load import dumps, loads

ANSWER_PROMPT = ChatPromptTemplate.from_messages([
    ("system",
     "You answer customers' questions for the help centre of an online shop. "
     "Use only the context below. If the context does not hold the answer, "
     "say that you do not know and suggest contacting support.\n\n"
     "Context:\n{context}"),
    ("human", "{question}"),
])

KEYWORDS_PROMPT = ChatPromptTemplate.from_messages([
    ("system", "List search keywords for a help-centre search. {format_instructions}"),
    ("human", "{question}"),
])

REWRITE_PROMPT = ChatPromptTemplate.from_messages([
    ("system", "Rewrite the customer's question three different ways for a help-centre search. "
        "Write one question per line and nothing else."),
    ("human", "{question}")
])

CLEAN_PROMPT = ChatPromptTemplate.from_messages([
    ("system", "Rewrite the customer's message as one short, clear question about the online "
               "shop. Keep every detail that matters. Reply with the question only. "
               "Use the conversation so far to work out what the message refers to."),
    ("human", "Conversation so far:\n{history}\n\nNew message: {message}"),
])

ROUTE_PROMPT = ChatPromptTemplate.from_messages([
    ("system", "Decide where an online shop's help centre should send this question."),
    ("human", "{question}")
])

SUMMARY_PROMPT = ChatPromptTemplate.from_messages([
    ("system", "Summarise this conversation between a customer and an online shop's help "
               "centre in at most three sentences. Keep order numbers and what was "
               "already answered."),
    ("human", "Earlier summary: {summary}\n\nConversation:\n{history}\n\nWrite the summary now."),
])


def save_prompt(prompt, path):
    """Save a prompt to a JSON file."""
    Path(path).write_text(dumps(prompt, pretty=True), encoding="utf-8")
    
def load_prompt(path):
    """Load a prompt back from a JSON file that save_prompt wrote."""
    return loads(Path(path).read_text(encoding="utf-8"), allowed_objects="core") 