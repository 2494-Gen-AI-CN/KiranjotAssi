"""Find help-centre documents for question, works with one query or several."""

from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnableLambda

from config import HELP_COLLECTION
from prompts import REWRITE_PROMPT
from store import open_store

def make_retriever(name=HELP_COLLECTION, k=3):
    """Build a retriever that returns the k closest documents of one collection."""
    return open_store(name).as_retriever(search_kwargs={"k": k})

def split_lines(text):
    """Split a reply into it's lines, trimmed, leaving out the empty strings."""
    return [line.strip() for line in text.splitlines() if line.strip()]

def make_rewriter(model):
    """Build a chain that rewrite a question three ways and returns the rewrites as a list."""
    return REWRITE_PROMPT | model | StrOutputParser() | RunnableLambda(split_lines)

def multi_query_retrieve(question, retreiver, rewriter):
    """Search with the question and it's rewrites, and keep each document once, in order"""
    queries = [question] + rewriter.invoke({"question": question})
    found = {}
    for docs in retreiver.batch(queries):
        for doc in docs:
            found.setdefault(doc.id, doc)
    
    return list(found.values())
    
    
    