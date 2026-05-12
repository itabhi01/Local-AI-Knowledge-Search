import streamlit as st
import chromadb
from chromadb.utils import embedding_functions
import ollama
import os

# --- PAGE CONFIGURATION ---
st.set_page_config(page_title="Personal Offline AI", page_icon="🏠", layout="wide")

# --- INITIALIZE CHAT HISTORY ---
# This keeps your messages on screen even when the app reruns
if "messages" not in st.session_state:
    st.session_state.messages = []

# --- DATABASE & EMBEDDING SETUP ---
# We use the same local folder and model you've already set up
client_db = chromadb.PersistentClient(path="./my_vector_db")
model_func = embedding_functions.SentenceTransformerEmbeddingFunction(
    model_name="all-MiniLM-L6-v2",
    device="cpu"
)

try:
    collection = client_db.get_collection(name="my_docs", embedding_function=model_func)
except:
    st.error("⚠️ Database not found! Please run 'python scripts/ingest.py' first.")
    st.stop()

# --- SIDEBAR: SYSTEM STATUS ---
with st.sidebar:
    st.title("⚙️ System Dashboard")
    st.info(f"**Model:** gemma:2b (Offline)")
    
    # Option to clear chat
    if st.button("🗑️ Clear Chat History"):
        st.session_state.messages = []
        st.rerun()

    st.divider()
    st.subheader("📁 Upload New Docs")
    uploaded_file = st.sidebar.file_uploader("Add to source_docs", type=['txt', 'pdf'])
    if uploaded_file:
        if not os.path.exists("./source_docs"): os.makedirs("./source_docs")
        with open(f"./source_docs/{uploaded_file.name}", "wb") as f:
            f.write(uploaded_file.getbuffer())
        st.sidebar.success(f"Saved {uploaded_file.name}!")

# --- MAIN UI ---
st.title("🧠 Your Personal AI Scholar")
st.caption("Running 100% locally on your machine — No data leaves this device.")

# Display existing chat messages from history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# --- CHAT LOGIC ---
if query := st.chat_input("Ask me about your documents..."):
    # 1. Display user message in chat container
    st.session_state.messages.append({"role": "user", "content": query})
    with st.chat_message("user"):
        st.markdown(query)

    # 2. RETRIEVAL PHASE
    with st.spinner("Searching your documents..."):
        results = collection.query(query_texts=[query], n_results=3)
        context_text = "\n".join(results['documents'][0])
        sources = list(set([m['source'] for m in results['metadatas'][0]]))

    # 3. GENERATION PHASE (Offline with Gemma)
    with st.chat_message("assistant"):
        with st.spinner("Gemma is thinking..."):
            try:
                # We give the AI the context + the query
                prompt = f"""
                You are a helpful assistant. Answer the question using ONLY the context below.
                Context: {context_text}
                Question: {query}
                """
                
                response = ollama.chat(model='gemma:2b', messages=[
                    {'role': 'user', 'content': prompt}
                ])
                
                full_response = response['message']['content']
                
                # Append sources to the response for professionalism
                if sources:
                    full_response += f"\n\n---\n**Sources used:** {', '.join(sources)}"
                
                st.markdown(full_response)
                
                # Save assistant response to history
                st.session_state.messages.append({"role": "assistant", "content": full_response})
                
            except Exception as e:
                st.error(f"Local AI Error: {e}. Check if Ollama is running.")