import chromadb
from chromadb.utils import embedding_functions

client = chromadb.PersistentClient(path="./my_vector_db")
model_func = embedding_functions.SentenceTransformerEmbeddingFunction(model_name="all-MiniLM-L6-v2")
collection = client.get_collection(name="my_docs", embedding_function=model_func)

# This will tell us exactly how many pieces of text are stored
print(f"Total documents in database: {collection.count()}")