import os
from langchain_community.document_loaders import DirectoryLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma

# Directory paths
DATA_DIR = "./data"
CHROMA_DB_DIR = "./chroma_db"

def index_documents():
    print(f"Loading documents from {DATA_DIR}...")
    
    # Check if data directory exists
    if not os.path.exists(DATA_DIR):
        print(f"Error: Data directory '{DATA_DIR}' does not exist.")
        return

    # Load all text files in the data directory
    loader = DirectoryLoader(DATA_DIR, glob="**/*.txt", loader_cls=TextLoader)
    documents = loader.load()
    
    if not documents:
        print("No documents found to index.")
        return
        
    print(f"Loaded {len(documents)} document(s).")
    
    # Split documents into chunks
    print("Splitting documents into chunks...")
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50,
        length_function=len,
    )
    chunks = text_splitter.split_documents(documents)
    print(f"Created {len(chunks)} chunks.")
    
    # Initialize HuggingFace embeddings (Runs locally, free, no API key needed)
    print("Initializing HuggingFace embeddings model (this might take a moment to download the first time)...")
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    
    # Store chunks in ChromaDB
    print(f"Indexing chunks into ChromaDB at {CHROMA_DB_DIR}...")
    vectorstore = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=CHROMA_DB_DIR
    )
    
    print("Indexing complete! The database is ready to use.")

if __name__ == "__main__":
    index_documents()
