import io
import math
import os
from typing import List, Tuple
import httpx
from fastapi import HTTPException
from pypdf import PdfReader

GEMINI_BATCH_EMBED_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-embedding-001:batchEmbedContents"


def extract_pdf_chunks(
    pdf_bytes: bytes, chunk_size: int = 1200, overlap: int = 200
) -> List[Tuple[int, int, str]]:
    reader = PdfReader(io.BytesIO(pdf_bytes))
    results: List[Tuple[int, int, str]] = []
    chunk_index = 0

    for page_idx, page in enumerate(reader.pages, start=1):
        raw_text = (page.extract_text() or "").strip()
        if not raw_text:
            continue

        start = 0
        while start < len(raw_text):
            end = start + chunk_size
            chunk_text = raw_text[start:end].strip()
            if chunk_text:
                results.append((page_idx, chunk_index, chunk_text))
                chunk_index += 1
            start += max(chunk_size - overlap, 1)

    return results


def _normalize(values: List[float]) -> List[float]:
    norm = math.sqrt(sum(v * v for v in values))
    return [v / norm for v in values] if norm > 0 else values


async def generate_gemini_embeddings_batch(texts: List[str]) -> List[List[float]]:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise HTTPException(
            status_code=500,
            detail="GEMINI_API_KEY is missing in environment configuration.",
        )

    all_embeddings: List[List[float]] = []
    async with httpx.AsyncClient(timeout=60.0, trust_env=False) as client:
        for i in range(0, len(texts), 100):
            batch = texts[i : i + 100]
            payload = {
                "requests": [
                    {
                        "model": "models/gemini-embedding-001",
                        "content": {"parts": [{"text": t}]},
                        "outputDimensionality": 768,
                    }
                    for t in batch
                ]
            }
            response = await client.post(
                f"{GEMINI_BATCH_EMBED_URL}?key={api_key}", json=payload
            )
            if response.status_code != 200:
                raise HTTPException(
                    status_code=502,
                    detail=f"Gemini Batch Embedding API error ({response.status_code}): {response.text}",
                )

            items = response.json().get("embeddings", [])
            if len(items) != len(batch):
                raise HTTPException(
                    status_code=502,
                    detail="Mismatch between chunk count and returned embeddings.",
                )
            for item in items:
                values = item.get("values", [])
                if len(values) != 768:
                    raise HTTPException(
                        status_code=502,
                        detail="Invalid embedding dimension returned by Gemini API.",
                    )
                all_embeddings.append(_normalize(values))

    return all_embeddings


async def generate_gemini_embedding(text: str) -> List[float]:
    vectors = await generate_gemini_embeddings_batch([text])
    return vectors[0]
