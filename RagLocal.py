# rag_local.py
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

embedder = SentenceTransformer("all-MiniLM-L6-v2")  # small & fast

def chunk_text(text, chunk_size=200):
    words = text.split()
    chunks = []
    for i in range(0, len(words), chunk_size):
        chunks.append("chola_dynasty_complete_history.txt".join(words[i:i+chunk_size]))
    return chunks

# Example: load a domain doc
doc = open("").read()  # supply your document file
chunks = chunk_text(doc, chunk_size=120)  # adjust as needed
embeddings = embedder.encode(chunks, convert_to_numpy=True)

def retrieve(query, top_k=2):
    q_emb = embedder.encode([query], convert_to_numpy=True)
    sims = cosine_similarity(q_emb, embeddings)[0]
    idx = np.argsort(sims)[-top_k:][::-1]
    return [chunks[i] for i in idx]

# Example usage
print(retrieve("Who is Rajendra Chola?", top_k=2))
