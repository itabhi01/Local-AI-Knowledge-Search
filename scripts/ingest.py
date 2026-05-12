import os
import chromadb
from chromadb.utils import embedding_functions

# 1. Setup the Database Connection
# This creates/connects to the 'my_vector_db' folder
client = chromadb.PersistentClient(path="./my_vector_db")
# CORRECT SYNTAX
model_func = embedding_functions.SentenceTransformerEmbeddingFunction(
    model_name="all-MiniLM-L6-v2",
    device="cpu"
)
collection = client.get_or_create_collection(name="my_docs", embedding_function=model_func)

def process_files():
    doc_folder = "./source_docs"
    
    if not os.path.exists(doc_folder):
        print(f"❌ Folder '{doc_folder}' not found!")
        return

    for filename in os.listdir(doc_folder):
        # This handles files like "The Clock's Secret.txt" safely
        path = os.path.join(doc_folder, filename)
        text = ""
        
        # Logic for Text Files
        if filename.endswith(".txt"):
            with open(path, 'r', encoding='utf-8') as f:
                text = f.read()
        
        # Logic for PDF Files
        elif filename.endswith(".pdf"):
            try:
                import pypdf
                reader = pypdf.PdfReader(path)
                for page in reader.pages:
                    text += page.extract_text() + "\n"
            except ImportError:
                print("❌ pypdf not installed. Skipping PDF files.")

        if text:
            # GRANULAR CHUNKING: Split by sentence to make search more accurate
            # We split by '. ' to get individual sentences
            chunks = [c.strip() + "." for c in text.split('. ') if len(c.strip()) > 5]
            
            # Create unique IDs for each chunk
            ids = [f"{filename}_{i}" for i in range(len(chunks))]
            metadatas = [{"source": filename} for _ in range(len(chunks))]
            
            # Add to the Vector Database
            collection.add(
                documents=chunks,
                ids=ids,
                metadatas=metadatas
            )
            print(f"✅ Successfully indexed {len(chunks)} chunks from: {filename}")

if __name__ == "__main__":
    process_files()