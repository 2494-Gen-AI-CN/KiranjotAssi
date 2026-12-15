"""Open the Chroma collections of the help-centre chatbot."""
from langchain_aws import BedrockEmbeddings
from langchain_chroma import Chroma
from config import CHROMA_DIR, EMBED_MODEL_ID, REGION

def make_embeddings():
    """Build the embedding model: Titan Text Embeddings V2 on Bedrock."""
    return BedrockEmbeddings(model_id=EMBED_MODEL_ID, region_name=REGION, normalize=True)

def open_store(name):
    """Open one Chroma collection on disk, with Titan embeddings and cosine distance."""
    return Chroma(
        collection_name=name,
        embedding_function=make_embeddings(),
        persist_directory=CHROMA_DIR,
        collection_configuration={"hnsw": {"space": "cosine"}},
    )




