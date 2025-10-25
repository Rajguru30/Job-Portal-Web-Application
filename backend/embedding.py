import os
import openai
import numpy as np
from dotenv import load_dotenv

load_dotenv()
openai.api_key = os.getenv("OPENAI_API_KEY")
EMBED_MODEL = os.getenv("EMBEDDING_MODEL", "text-embedding-3-small")

def get_embedding(text: str):
    # keep text reasonably sized (truncate if extremely long)
    # Call OpenAI embeddings
    resp = openai.Embedding.create(model=EMBED_MODEL, input=text)
    vector = resp["data"][0]["embedding"]
    return vector

def cosine_similarity(vecA, vecB):
    a = np.array(vecA, dtype=float)
    b = np.array(vecB, dtype=float)
    if a.size == 0 or b.size == 0:
        return 0.0
    denom = (np.linalg.norm(a) * np.linalg.norm(b))
    if denom == 0:
        return 0.0
    return float(np.dot(a, b) / denom)
