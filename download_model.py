from sentence_transformers import SentenceTransformer
print("Downloading model... please wait.")
model = SentenceTransformer('all-MiniLM-L6-v2')
model.save('./local_model')
print("Model saved locally in ./local_model")