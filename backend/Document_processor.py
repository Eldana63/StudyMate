
from llama_index.core import SimpleDirectoryReader
from llama_index.core.node_parser import SentenceSplitter
from llama_index.embeddings.huggingface import HuggingFaceEmbedding


# Load the embedding model
embed_model = HuggingFaceEmbedding(
    model_name="BAAI/bge-small-en-v1.5"
)


def process_document(file_path):

    documents = SimpleDirectoryReader(
        input_files=[file_path]
    ).load_data()

    print("PAGES/DOCUMENTS EXTRACTED:", len(documents))

    for doc in documents[:2]:
        print("EXTRACTED TEXT SAMPLE:")
        print(doc.text[:1000])

    splitter = SentenceSplitter(
        chunk_size=500,
        chunk_overlap=50
    )

    nodes = splitter.get_nodes_from_documents(documents)

    print("TOTAL CHUNKS CREATED:", len(nodes))

    for node in nodes:
        if node.text.strip():
            node.embedding = embed_model.get_text_embedding(node.text)

    return nodes