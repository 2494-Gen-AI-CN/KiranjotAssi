"""Prompt templates for the chatbot"""

from langchain_core.prompts import ChatPromptTemplate

ANSWER_PROMPT = ChatPromptTemplate.from_messages([
    ("system", 
    "You answer customers' questions for the help center of an online shop."
    "Use only the context below. If the context does not hold the answer,"
    "say that you do not know and suggest contacting support.\n\n"
    "Context:\n{context}"),
    ("human", "{question}"),
])
