# lawgyan_memory.py - LawGyan chatbot with memory, FAISS, and HuggingFace QA

import os
import PyPDF2
from sentence_transformers import SentenceTransformer
import numpy as np
import faiss
from transformers import pipeline

# ---------------- Step 1: Load all PDFs ----------------
pdf_folder = "pdfs"  # folder containing your PDFs
all_docs = []

print("Loading PDFs...")
for i, filename in enumerate(os.listdir(pdf_folder), start=1):
    if filename.endswith(".pdf"):
        path = os.path.join(pdf_folder, filename)
        with open(path, "rb") as f:
            reader = PyPDF2.PdfReader(f)
            text = ""
            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
            all_docs.append(text)
    print(f"Loaded {i} files", end="\r")

print(f"\nTotal PDFs loaded: {len(all_docs)}")

# ---------------- Step 2: Split PDFs into chunks ----------------
print("Splitting text into chunks...")
chunk_size = 500
chunk_overlap = 50
all_chunks = []

for doc_index, doc in enumerate(all_docs, start=1):
    words = doc.split()
    start = 0
    while start < len(words):
        end = start + chunk_size
        chunk = " ".join(words[start:end])
        all_chunks.append(chunk)
        start += chunk_size - chunk_overlap
    print(f"Processed PDF {doc_index}/{len(all_docs)}", end="\r")

print(f"\nTotal chunks created: {len(all_chunks)}")

# ---------------- Step 3: Create embeddings ----------------
embedding_file = "embeddings.npy"
chunks_file = "chunks.npy"

if os.path.exists(embedding_file) and os.path.exists(chunks_file):
    print("Loading embeddings from disk...")
    embeddings = np.load(embedding_file)
    all_chunks = np.load(chunks_file, allow_pickle=True)
else:
    print("Creating embeddings (this may take a while)...")
    model = SentenceTransformer('all-MiniLM-L6-v2')
    embeddings = [model.encode(chunk) for chunk in all_chunks]
    embeddings = np.array(embeddings)
    np.save(embedding_file, embeddings)
    np.save(chunks_file, all_chunks)
    print("Embeddings created and saved for future use.")

# ---------------- Step 4: Store embeddings in FAISS ----------------
dimension = embeddings.shape[1]
index = faiss.IndexFlatL2(dimension)
index.add(embeddings)
print("FAISS index ready for search!")

# ---------------- Step 5: Load local QA model ----------------
print("Loading local QA model...")
qa_pipeline = pipeline(
    "question-answering",
    model="distilbert-base-uncased-distilled-squad"
)
print("QA model ready!")

# ---------------- Step 6: Initialize chat memory ----------------
chat_memory = []  # Stores tuples of (question, answer)

# Ensure model variable exists for embeddings
if 'model' not in locals():
    model = SentenceTransformer('all-MiniLM-L6-v2')

# ---------------- Step 7: Chat loop ----------------
while True:
    query = input("\nAsk your legal question (or type 'exit' to quit): ")
    if query.lower() == "exit":
        print("Exiting LawGyan. Goodbye!")
        break

    # Convert query to embedding
    query_vec = model.encode([query])

    # Search top 5 relevant chunks
    D, I = index.search(np.array(query_vec), k=5)
    relevant_texts = [all_chunks[i] for i in I[0]]

    # Include chat memory in context
    memory_text = ""
    for q, a in chat_memory[-5:]:  # last 5 Q&A pairs
        memory_text += f"Previous Q: {q}\nPrevious A: {a}\n\n"

    context = memory_text + "\n".join(relevant_texts)

    # Ask local QA model
    result = qa_pipeline(
        question=query,
        context=context
    )

    answer = result['answer']

    # Store in memory
    chat_memory.append((query, answer))

    print("\nLawGyan says:\n", answer)