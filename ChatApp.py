# ChatApp.py
"""
Streamlit app: Custom Domain Chatbot using Google Gemini + TF-IDF RAG
- No HuggingFace / Sentence-Transformers required
- Simple TF-IDF retrieval is used for grounding (robust and offline)
- Put your domain file (e.g., chola_dynasty_complete_history.txt) in the same folder,
  or upload a text file using the Upload control in the sidebar.
"""

import os
import streamlit as st
from google import genai
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

# --------------------------
# App config
# --------------------------
st.set_page_config(page_title="My Gemini Domain Chatbot", layout="centered")
st.title("🧠 Custom Domain Chatbot — Gemini + TF-IDF RAG")
st.caption("Reliable demo: no external model downloads. Use the sidebar to upload your domain file.")

# --------------------------
# Gemini client setup
# --------------------------
api_key = os.environ.get("GEMINI_API_KEY")
if not api_key:
    st.sidebar.error("GEMINI_API_KEY not found. Set GEMINI_API_KEY as environment variable and restart.")
    st.stop()

# Create the Gemini client (sdk will pick the api_key)
try:
    client = genai.Client(api_key=api_key)
except Exception as e:
    st.sidebar.error("Failed to initialize Gemini client. Check your API key and network.")
    st.sidebar.exception(e)
    st.stop()

# --------------------------
# Sidebar: upload domain file or choose default
# --------------------------
st.sidebar.header("Domain document (context)")
uploaded_file = st.sidebar.file_uploader("Upload a .txt domain file (optional)", type=["txt"])
use_default_file = False

if uploaded_file is not None:
    try:
        domain_text = uploaded_file.read().decode("utf-8")
        st.sidebar.success("File loaded.")
    except Exception as e:
        st.sidebar.error("Failed to read uploaded file; ensure it's a UTF-8 encoded .txt file.")
        st.sidebar.exception(e)
        st.stop()
else:
    # Attempt to read default file in working directory
    default_path = "chola_dynasty_complete_history.txt"
    if os.path.exists(default_path):
        try:
            with open(default_path, "r", encoding="utf-8") as f:
                domain_text = f.read()
            st.sidebar.info(f"Loaded default file: {default_path}")
        except Exception as e:
            st.sidebar.error(f"Could not read {default_path}.")
            st.sidebar.exception(e)
            domain_text = ""
    else:
        domain_text = ""
        st.sidebar.info("No domain file found. You may upload a file or paste text below.")

# Allow manual paste/edit as well
st.sidebar.markdown("**Or paste domain text below (optional):**")
manual_text = st.sidebar.text_area("Paste domain text here", height=150)
if manual_text.strip():
    domain_text = manual_text

# If still empty, use a short built-in fallback snippet
if not domain_text.strip():
    domain_text = (
        "Rajendra Chola: Rajendra Chola I (reigned 1014–1044 CE) was a Chola emperor known for naval power, "
        "expansions into Sri Lanka and Southeast Asia, and administrative reforms. Key topics: wars, temples, "
        "inscriptions, administration."
    )
    st.sidebar.warning("Using fallback domain snippet (no uploaded/default file found).")

# --------------------------
# Document chunking + TF-IDF index creation (cached)
# --------------------------
@st.cache_data(show_spinner=False)
def chunk_document_and_build_index(text, chunk_size_words=120, max_features=20000):
    words = text.split()
    chunks = []
    for i in range(0, len(words), chunk_size_words):
        chunk = " ".join(words[i:i + chunk_size_words])
        chunks.append(chunk)
    # Create TF-IDF vectors
    vectorizer = TfidfVectorizer(stop_words="english", max_features=max_features)
    if len(chunks) == 0:
        chunk_vectors = np.zeros((0, 0))
    else:
        chunk_vectors = vectorizer.fit_transform(chunks).toarray()
    return chunks, chunk_vectors, vectorizer

chunks, chunk_vectors, vectorizer = chunk_document_and_build_index(domain_text)

# --------------------------
# Retrieval function
# --------------------------
def retrieve_context_tfidf(query, chunks, chunk_vectors, vectorizer, top_k=2):
    """
    Returns top_k chunks (joined) most relevant to the query using TF-IDF + cosine similarity.
    """
    if len(chunks) == 0:
        return ""
    try:
        q_vec = vectorizer.transform([query]).toarray()
        sims = cosine_similarity(q_vec, chunk_vectors)[0]
        top_idx = np.argsort(sims)[-top_k:][::-1]
        retrieved = "\n\n".join([chunks[i] for i in top_idx])
        return retrieved
    except Exception as e:
        # On any failure, return empty context but do not crash the app
        st.sidebar.error("Retrieval failed. Showing no context.")
        st.sidebar.exception(e)
        return ""

# --------------------------
# Gemini call wrapper
# --------------------------
def ask_gemini(system_prompt: str, user_query: str, context: str = "", model: str = "gemini-2.5-flash"):
    """
    Build a single prompt combining system instructions, optional context, and the user's query,
    then call Gemini via google-genai SDK and return the assistant's reply.
    """
    # Compose a simple, clear prompt
    prompt_parts = []
    if system_prompt:
        prompt_parts.append(f"SYSTEM: {system_prompt}")
    if context:
        prompt_parts.append(f"CONTEXT:\n{context}")
    prompt_parts.append(f"USER: {user_query}\nASSISTANT:")
    full_prompt = "\n\n".join(prompt_parts)

    try:
        resp = client.models.generate_content(model=model, contents=full_prompt)
        # SDK returns .text in many versions; fall back to str()
        reply = getattr(resp, "text", None) or str(resp)
        return reply
    except Exception as e:
        # Surface a friendly error to the user
        st.sidebar.error("Generation failed. See details.")
        st.sidebar.exception(e)
        return "Sorry — I could not get a response from Gemini. Check the API key and network."

# --------------------------
# UI Inputs (main area)
# --------------------------
st.subheader("Ask a question about the domain")

system_prompt = st.text_area(
    "System prompt (bot persona / role)",
    value="You are a historian and expert on the Chola dynasty. Answer concisely, cite the context when possible."
)

query = st.text_input("Your question", placeholder="e.g., What were Rajendra Chola's major naval campaigns?")

use_rag = st.checkbox("Use Retrieval (RAG) to ground answers", value=True)
top_k = st.number_input("Number of retrieved chunks to use (top_k)", min_value=1, max_value=5, value=2, step=1)

# Maintain simple multi-turn chat history in session_state
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []  # list of dicts: {"user":..., "assistant":...}

cols = st.columns([1, 1])
with cols[0]:
    ask_btn = st.button("Ask")
with cols[1]:
    reset_btn = st.button("Reset chat")

if reset_btn:
    st.session_state.chat_history = []
    st.success("Chat history reset.")

if ask_btn:
    if not query.strip():
        st.warning("Please enter a question.")
    else:
        # Retrieve context (if requested)
        context_block = retrieve_context_tfidf(query, chunks, chunk_vectors, vectorizer, top_k=top_k) if use_rag else ""
        # Send to Gemini
        answer = ask_gemini(system_prompt=system_prompt, user_query=query, context=context_block)
        # Save to history
        st.session_state.chat_history.append({"user": query, "assistant": answer, "context": context_block})

# --------------------------
# Display chat history
# --------------------------
if st.session_state.chat_history:
    st.markdown("## Conversation")
    for i, turn in enumerate(reversed(st.session_state.chat_history), 1):
        st.markdown(f"**You:** {turn['user']}")
        st.markdown(f"**Assistant:** {turn['assistant']}")
        if use_rag and turn.get("context"):
            with st.expander(f"Retrieved context (turn {len(st.session_state.chat_history) - i + 1})"):
                st.write(turn["context"])
        st.markdown("---")

# --------------------------
# Footer / tips
# --------------------------
st.markdown("### Notes & tips")
st.markdown(
    "- Upload a domain `.txt` file in the sidebar or paste the document text there.\n"
    "- TF-IDF retrieval is robust and offline — good for demos and workshops.\n"
    "- For sensitive topics (medical/legal), instruct the assistant to decline or give a disclaimer in the system prompt."
)
