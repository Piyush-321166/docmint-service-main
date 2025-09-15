import logging
import asyncio
import torch
import numpy as np
from transformers import AutoTokenizer, AutoModel
from langchain_text_splitters import RecursiveCharacterTextSplitter
from sklearn.metrics.pairwise import cosine_similarity
from docmintservice.utils.settings import Settings
import os

# Configure logging
logging.basicConfig(filename='error.log', level=logging.ERROR)

# Print config for debugging
print(f"CHUNK_SIZE: {Settings.CHUNK_SIZE}")
print(f"EMBEDDING_MODEL: {Settings.EMBEDDING_MODEL}")

# Load tokenizer and model
HF_TOKEN = os.environ.get("HF_TOKEN")  # Use environment variable
if HF_TOKEN is None:
    raise ValueError("Environment variable HF_TOKEN is not set!")

tokenizer = AutoTokenizer.from_pretrained(Settings.EMBEDDING_MODEL, use_auth_token=HF_TOKEN)
model = AutoModel.from_pretrained(Settings.EMBEDDING_MODEL)

# Set device to GPU if available
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
model.to(device)
model.eval()


async def generate_embeddings(text: str, max_length: int = 512):
    """
    Generate embeddings for a given text using HuggingFace model.
    Returns a 1D numpy array.
    """
    try:
        inputs = tokenizer(
            text,
            return_tensors="pt",
            max_length=max_length,
            truncation=True,
            padding=True
        )
        inputs = {k: v.to(device) for k, v in inputs.items()}

        with torch.no_grad():
            outputs = model(**inputs)

        embeddings = outputs.last_hidden_state.mean(dim=1)
        return embeddings.cpu().numpy().flatten()

    except Exception as e:
        logging.error(f"Error generating embeddings: {e}")
        return None


def split_text_into_chunks(text: str, chunk_size: int = Settings.CHUNK_SIZE):
    """
    Split text into chunks for embedding.
    """
    try:
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=50,
            length_function=len,
            is_separator_regex=False
        )
        chunks = text_splitter.create_documents([text])
        return chunks
    except Exception as e:
        logging.error(f"Error splitting text: {e}")
        return []


def calculate_similarity(query_embedding: np.ndarray, other_embeddings: dict):
    """
    Calculate cosine similarity between query_embedding and other document embeddings.
    Returns a list of tuples (doc_id, similarity), sorted descending.
    """
    results = {}
    try:
        query_embedding_2d = query_embedding.reshape(1, -1)
        for doc_id, emb in other_embeddings.items():
            try:
                emb_2d = emb.reshape(1, -1)
                sim = cosine_similarity(query_embedding_2d, emb_2d)[0][0]
                results[doc_id] = sim
            except Exception as e:
                logging.error(f"Error processing {doc_id}: {e}")
        return sorted(results.items(), key=lambda x: x[1], reverse=True)
    except Exception as e:
        logging.error(f"Error calculating similarity: {e}")
        return {}


# Example usage
async def main():
    text = "This is a sample text for generating embeddings."

    emb = await generate_embeddings(text)
    if emb is not None:
        print(f"Generated embedding shape: {emb.shape}")

    chunks = split_text_into_chunks(text)
    print(f"Chunks: {len(chunks)}")

    dummy_embeddings = {
        "doc1": np.random.rand(768),
        "doc2": np.random.rand(768),
    }

    if emb is not None:
        sims = calculate_similarity(emb, dummy_embeddings)
        print("Similarity results:", sims)


if __name__ == "__main__":
    asyncio.run(main())


