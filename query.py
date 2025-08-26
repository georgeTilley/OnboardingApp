import sqlite3
import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

# ---------------------------
# Config
# ---------------------------
DB_FILE = "repo_index.db"
INDEX_FILE = "repo_index.faiss"
EMBEDDING_MODEL = "all-MiniLM-L6-v2"

# ---------------------------
# Query function
# ---------------------------
def query_repo(question, top_k=3):
    # Reload model + index fresh each time
    model = SentenceTransformer(EMBEDDING_MODEL)
    index = faiss.read_index(INDEX_FILE)
    conn = sqlite3.connect(DB_FILE, check_same_thread=False)
    c = conn.cursor()

    # Embed the question
    q_vec = model.encode([question]).astype("float32")

    # Search in FAISS
    distances, indices = index.search(q_vec, top_k)
    print("Distances:", distances)
    print("Indices:", indices)

    results = []
    for file_id in indices[0]:
        if file_id == -1:
            continue

        c.execute("SELECT path, content FROM files WHERE id=?", (int(file_id),))
        row = c.fetchone()
        if row:
            path, content = row
            snippet = content[:500].replace("\n", " ")
            print(f"→ Found in {path}")
            results.append({"path": path, "snippet": snippet})
    conn.close()
    return results

# ---------------------------
# Try it
# ---------------------------

