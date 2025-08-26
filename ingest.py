import os
import sqlite3
from pathlib import Path
from git import Repo
from sentence_transformers import SentenceTransformer
import faiss
import numpy as np

# ---------------------------
# Config
# ---------------------------
EMBEDDING_DIM = 384  # all-MiniLM-L6-v2 output dim
MODEL_NAME = "all-MiniLM-L6-v2"
IGNORE_DIRS = (
    "node_modules", "dist", "build", "__pycache__", ".git",
    "Library", "Temp", "Obj", "Build"  # Unity junk
)

VALID_EXTS = (
    # Source
    ".py", ".js", ".ts", ".jsx", ".tsx", ".java", ".go", ".rb",
    ".cpp", ".c", ".cs",

    # Config/docs
    ".json", ".yaml", ".yml", ".toml", ".ini", ".cfg", ".md",

    # Unity
    ".shader"
)

# ---------------------------
# Function: ingest a repo
# ---------------------------
def ingest_repo(repo_path: str, db_file="repo_index.db", index_file="repo_index.faiss"):
    """
    Clone or open a repo, embed contents, and store in SQLite + FAISS.
    Returns: number of files indexed
    """
    CLONE_DIR = "./repo_clone"

    # If it's a URL, clone; if it's a local path, copy into CLONE_DIR
    if repo_path.startswith("http"):
        if not Path(CLONE_DIR).exists():
            print(f"Cloning {repo_path}...")
            Repo.clone_from(repo_path, CLONE_DIR)
    else:
        CLONE_DIR = repo_path  # just use the given path

    conn = sqlite3.connect(db_file, check_same_thread=False, timeout=30)
    c = conn.cursor()
    c.execute("PRAGMA journal_mode=WAL;")

    c.execute("DROP TABLE IF EXISTS files")
    c.execute("""
    CREATE TABLE IF NOT EXISTS files (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        path TEXT,
        content TEXT
    )
    """)

    index = faiss.IndexIDMap(faiss.IndexFlatL2(EMBEDDING_DIM))
    model = SentenceTransformer(MODEL_NAME)

    count = 0

    def read_file(path):
        try:
            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                return f.read()
        except Exception:
            return None

    for root, dirs, files in os.walk(CLONE_DIR):
        dirs[:] = [d for d in dirs if d not in IGNORE_DIRS]
        for fname in files:
            if fname.endswith(VALID_EXTS):
                fpath = os.path.join(root, fname)
                content = read_file(fpath)
                if content:
                    c.execute("INSERT INTO files (path, content) VALUES (?, ?)", (fpath, content))
                    file_id = c.lastrowid

                    vector = model.encode(content[:1000])
                    vector = np.array([vector]).astype("float32")

                    index.add_with_ids(vector, np.array([file_id]))
                    count += 1

    conn.commit()
    faiss.write_index(index, index_file)
    conn.close()

    print(f"Indexed {count} files.")
    return count

# ---------------------------
# Allow script to be run standalone
# ---------------------------

