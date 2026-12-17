"""A help-centre chatbot that answers customers through AWS Bedrock"""

from langchain_aws import ChatBedrockConverse
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnableLambda, RunnablePassthrough
from prompts import ANSWER_PROMPT, CLEAN_PROMPT, ROUTE_PROMPT
from retrieval import make_retriever, make_rewriter, multi_query_retrieve
from schemas import CitedAnswer, Route
from audit import audit_record, mask_contact, write_log
from config import CHAT_MODEL_ID, REGION, MEMORY_MODE
from memory import build_graph, chat_turn

OTHER_REPLY = CitedAnswer(answer="I can only help with questions about the shop.",
                          sources=[], answered=False)

def make_model():
    """Build the chat model: Nova Lite on Bedrock, through LangChain"""
    return ChatBedrockConverse(model=CHAT_MODEL_ID, region_name=REGION,
                               temperature=0.2, max_tokens=400)
    
def make_chain():
    """Fill the answer prompt, send it to the model and return the reply as a string."""
    return ANSWER_PROMPT | make_model() | StrOutputParser()

def format_docs(docs): 
    """Join documents into one context: each one's id in brackets, then it's text."""
    return "\n\n".join(f"[{doc.metadata['source']}] {doc.page_content}" for doc in docs)
    
def make_rag_chain():
    """Take a dict with a question; add the docs found, their context and a cited answer."""
    model = make_model()
    retriever = make_retriever()
    rewriter = make_rewriter(model)
    
    find = RunnableLambda(lambda x: multi_query_retrieve(x["question"], retriever, rewriter))
    
    return (
        RunnablePassthrough.assign(docs=find)
        .assign(context=lambda x: format_docs(x["docs"]))
        .assign(answer=ANSWER_PROMPT | model.with_structured_output(CitedAnswer))
    )

def make_clean_chain(): 
    """"Rewrite a customer's message as one clear question and return it as a string."""
    return CLEAN_PROMPT | make_model() | StrOutputParser()

def make_router():
    """Label a question help_centre or other and return it as a Route"""
    return ROUTE_PROMPT | make_model().with_structured_output(Route)

def make_full_chain():
    """Take a dict with a message; add the clean question, then the docs, context and answer."""
    
    rag = make_rag_chain()
    other = RunnablePassthrough.assign(docs=lambda x: [], answer=lambda x: OTHER_REPLY)
    branch = RunnableLambda(lambda x: rag if x["route"].destination == "help_centre" else other)
    
    return (RunnablePassthrough.assign(message = lambda x: mask_contact(x["message"]))
            .assign(question=make_clean_chain())
            .assign(route=make_router())
            | branch)

def unknown_sources(result):
    """Return the cited ids that are NOT among the ids of the documents retrieved."""
    retrieved = {doc.metadata["source"] for doc in result["docs"]}
    return [s for s in result["answer"].sources if s not in retrieved]
    
def ask(question, context):
    """Answer one question from the given context and return the answer's text"""
    return make_chain().invoke({"context": context, "question": question})

def main():
    """Chat at the Customer prompt, remembering the conversation, until an empty line."""
    # chain = make_full_chain()

    graph = build_graph(make_full_chain(), make_model(), MEMORY_MODE)

    while True:
        message = input("Customer: ").strip()
        if not message:
            break
        # result = chain.invoke({"message": message})
        # write_log(audit_record(result))
        
        state = chat_turn(graph, "terminal", message)
        print("Assistant", state["messages"][-1].content)
        print("Sources:", ", ".join(state["sources"]) or "none")
        
        # if unknown_sources(result):
        #     print("Warning: cited ids that were not retrieved", unknown_sources(result))
    
if __name__ == "__main__":
    main()
