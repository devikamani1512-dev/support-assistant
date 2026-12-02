import os
import chromadb

client = chromadb.PersistentClient(path="chroma_db")
collection = client.get_or_create_collection("support_docs")

def chunk_text(text, size=300, overlap=50):
    chunks, start = [], 0
    while start < len(text):
        chunks.append(text[start:start + size])
        start += size - overlap
    return chunks

def ingest_docs(folder="docs"):
    for file in os.listdir(folder):
        if not file.endswith(".txt"):
            continue
        with open(os.path.join(folder, file), encoding="utf-8") as f:
            text = f.read()
        for i, chunk in enumerate(chunk_text(text)):
            collection.upsert(
                ids=[f"{file}-{i}"],
                documents=[chunk],
                metadatas=[{"source": file}],
            )
    print("Ingested", collection.count(), "chunks")

from dotenv import load_dotenv
from groq import Groq

load_dotenv()
groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def ask(question):
    chunks = search(question)
    context = "\n\n".join(c["text"] for c in chunks)
    resp = groq_client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[
            {"role": "system", "content": "Answer only from the context. Use plain text only, no markdown or asterisks. If the answer is not there, say you don't know."},
            {"role": "user", "content": f"Context:\n{context}\n\nQuestion: {question}"},
        ],
    )
    answer = resp.choices[0].message.content
    sources = [] if "don't know" in answer.lower() else [chunks[0]["source"]]
    return answer, sources
if __name__ == "__main__":
    ingest_docs()

def search(question, n=3):
    res = collection.query(query_texts=[question], n_results=n)
    return [
        {"text": doc, "source": meta["source"]}
        for doc, meta in zip(res["documents"][0], res["metadatas"][0])
    ]