"""Remember a conversation: a small LangGraph graph around the help-centre chain."""

from langchain_core.messages import AIMessage, RemoveMessage, get_buffer_string
from langchain_core.messages.utils import trim_messages
from langchain_core.output_parsers import StrOutputParser
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import START, MessagesState, StateGraph

from audit import audit_record, mask_contact, write_log
from prompts import SUMMARY_PROMPT


class ChatState(MessagesState):
    """One conversation: its messages, the last clean question, a summary and the sources."""

    question: str
    summary: str
    sources: list[str]


def recall(messages, mode):
    """Pick the earlier messages the clean step reads: every one, or the last four."""
    if mode == "window":
        return trim_messages(messages, max_tokens=4, token_counter=len, start_on="human")
    return messages


def build_graph(chain, model, mode):
    """Build the chat graph around the chain, with an in-memory checkpointer."""

    def answer(state):
        """Answer the newest message, with the conversation so far as text."""
        history = get_buffer_string(recall(state["messages"][:-1], mode)) or "(none)"
        if state.get("summary"):
            history = f"Summary of earlier turns: {state['summary']}\n{history}"
        result = chain.invoke({"message": state["messages"][-1].content, "history": history})
        write_log(audit_record(result))
        return {"question": result["question"], "sources": result["answer"].sources,
                "messages": [AIMessage(result["answer"].answer)]}

    def summarise(state):
        """Past six messages, fold all but the last two into the summary and remove them."""
        if len(state["messages"]) <= 6:
            return {}
        
        older = state["messages"][:-2]
        text = (SUMMARY_PROMPT | model | StrOutputParser()).invoke(
            {"summary": state.get("summary") or "(none)", "history": get_buffer_string(older)}
        )
        
        return {"summary": text, "messages": [RemoveMessage(id=m.id) for m in older]}

    
    builder = StateGraph(ChatState)
    builder.add_node("answer", answer)
    builder.add_edge(START, "answer")
    
    if mode == "summary":
        builder.add_node("summarise", summarise)
        builder.add_edge("answer", "summarise")
    
    return builder.compile(checkpointer=InMemorySaver())


def chat_turn(graph, thread_id, message):
    """Mask one customer message, send it on one thread and return the new state."""
    config = {"configurable": {"thread_id": thread_id}}
    masked = {"role": "user", "content": mask_contact(message)}
    return graph.invoke({"messages": [masked]}, config)