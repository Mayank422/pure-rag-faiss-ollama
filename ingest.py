import os
import pickle
import faiss
import numpy as np
from sentence_transformers import SentenceTransformer
from PyPDF2 import PdfReader
from docx import Document

DATA_DIR = "data"
INDEX_PATH = "faiss_store/index.faiss"
META_PATH = "faiss_store/metadata.pkl"

os.makedirs("faiss_store", exist_ok=True)

model = SentenceTransformer("all-MiniLM-L6-v2")

documents = []
metadata = []

# ---------------- FILE READERS ----------------
def read_txt(path):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()

def read_pdf(path):
    reader = PdfReader(path)
    text = ""
    for page in reader.pages:
        text += page.extract_text() + "\n"
    return text

def read_docx(path):
    doc = Document(path)
    return "\n".join(p.text for p in doc.paragraphs)

def chunk_text(text, chunk_size=200):
    words = text.split()
    return [" ".join(words[i:i+chunk_size]) for i in range(0, len(words), chunk_size)]

# ---------------- INGEST ----------------
for file in os.listdir(DATA_DIR):
    file_path = os.path.join(DATA_DIR, file)

    if not (file.endswith(".txt") or file.endswith(".pdf") or file.endswith(".docx")):
        continue

    year = int(file[:4])
    ext = file.split(".")[-1]

    if ext == "txt":
        text = read_txt(file_path)
    elif ext == "pdf":
        text = read_pdf(file_path)
    elif ext == "docx":
        text = read_docx(file_path)
    else:
        continue

    for chunk in chunk_text(text):
        documents.append(chunk)
        metadata.append({
            "year": year,
            "source": file,
            "filetype": ext,
            "content": chunk
        })

embeddings = model.encode(documents, show_progress_bar=True)

index = faiss.IndexFlatL2(embeddings.shape[1])
index.add(np.array(embeddings))

faiss.write_index(index, INDEX_PATH)
with open(META_PATH, "wb") as f:
    pickle.dump(metadata, f)

print("✅ Ingestion complete (TXT + PDF + DOCX). FAISS index created.")
