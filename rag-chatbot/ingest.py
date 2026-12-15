"""Load the help centre and the forum, embed them and rebuild their Chroma collections."""
import time
from langchain_community.document_loaders import CSVLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

from config import FORUM_COLLECTION, HELP_COLLECTION
from store import open_store


def load_help_centre():
    """Load the help-centre articles: one Document per article."""
    loader = CSVLoader("data/help_centre.csv", source_column="id", encoding="utf-8",
                       content_columns=["title", "text"],
                       metadata_columns=["title", "category", "product", "updated"])
    return loader.load()

def load_forum():
    """Load the forum posts and split each one into chunks of at most 500 characters."""
    loader = CSVLoader("data/forum_posts.csv", source_column="id", encoding="utf-8",
                       content_columns=["text"], metadata_columns=["topic", "orgs"])
    splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50,
                                              add_start_index=True)
    return splitter.split_documents(loader.load())

def rebuild(name, docs, ids):
    """Empty one collection, add the documents under the given ids and print the count."""
    store = open_store(name)
    store.reset_collection()
    store.add_documents(docs, ids=ids)
    print(name, len(store.get(include=[])["ids"]))

def main():
    """Rebuild the help-centre and forum collections and print how long it took."""
    start = time.perf_counter()
    help_docs = load_help_centre()
    rebuild(HELP_COLLECTION, help_docs, [d.metadata["source"] for d in help_docs])
    chunks = load_forum()
    ids = [f"{c.metadata['source']}-{c.metadata['start_index']}" for c in chunks]
    rebuild(FORUM_COLLECTION, chunks, ids)
    print(f"done in {time.perf_counter() - start:.0f} s")

 

 

if __name__ == "__main__":

    main()








