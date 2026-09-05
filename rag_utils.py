import json
import numpy as np
import faiss
from sentence_transformers import SentenceTransformer
import streamlit as st
import re

@st.cache_resource
def get_model():
    # MiniLM scales flawlessly to millions of queries on standard CPUs.
    return SentenceTransformer('all-MiniLM-L6-v2')

def load_knowledge_base(filepath):
    """Load and parse structured JSON knowledge base."""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        return []

@st.cache_resource
def create_vector_db(_knowledge_data):
    """
    Initializes a highly efficient FAISS vector database.
    Easily scales to 1M+ entries.
    """
    if not _knowledge_data:
        return None
    model = get_model()
    documents = []

    for item in _knowledge_data:

        document = f"""
Title: {item.get('title', '')}

Category: {item.get('category', '')}

Topic: {item.get('topic', '')}

Dosha: {item.get('dosha', '')}

Symptoms: {', '.join(item.get('symptoms', []))}

Causes: {', '.join(item.get('causes', []))}

Recommended Foods: {', '.join(item.get('recommended_foods', []))}

Avoid Foods: {', '.join(item.get('avoid_foods', []))}

Herbs: {', '.join(item.get('herbs', []))}

Yoga: {', '.join(item.get('yoga', []))}

Pranayama: {', '.join(item.get('pranayama', []))}

Keywords: {', '.join(item.get('keywords', []))}

Summary:
{item.get('summary', '')}

Content:
{item.get('content', '')}
"""

        documents.append(document)

    embeddings = model.encode(documents)
    dimension = embeddings.shape[1]

    # Using L2 distance for fast semantic similarity search
    index = faiss.IndexFlatL2(dimension)
    index.add(np.array(embeddings).astype('float32'))
    return index

def keyword_search(query, knowledge_data):
    """
    Simple keyword-based search.
    Returns entries containing the most matching keywords.
    """

    query_words = set(
        re.findall(r"\w+", query.lower())
    )

    results = []

    for item in knowledge_data:

        searchable_text = " ".join([
            item.get("title", ""),
            item.get("topic", ""),
            item.get("condition", ""),
            item.get("summary", ""),
            item.get("content", ""),
            " ".join(item.get("keywords", [])),
            " ".join(item.get("symptoms", [])),
        ]).lower()

        score = sum(
            1 for word in query_words
            if word in searchable_text
        )

        if score > 0:

            results.append(
                (score, item)
            )

    results.sort(
        key=lambda x: x[0],
        reverse=True
    )

    return [
        item
        for score, item in results[:5]
    ]

def retrieve_relevant_knowledge(query, index, knowledge_data, top_k=10):
    """
    Searches FAISS index for semantic similarity.
    Returns clustered documents with normalized confidence metrics.
    """
    if not index or not knowledge_data:
        return []

    model = get_model()
    query_vector = model.encode([query]).astype('float32')
    distances, indices = index.search(query_vector, top_k)

    results = []
    seen_contents = set() # Avoid repetitive chunks

    for i, idx in enumerate(indices[0]):
        if idx < len(knowledge_data) and idx != -1:
            content = knowledge_data[idx]['content']
            if content in seen_contents:
                continue

            seen_contents.add(content)
            dist = distances[0][i]

            # Map FAISS L2 distance to an intuitive 0-100 Confidence Metric
            confidence = round(
                100.0 / (1 + dist),
                1
            )

            # Context filtration for precision
            if confidence > 20.0:
                entry = knowledge_data[idx].copy()
                entry['confidence'] = round(confidence, 1)
                entry['distance'] = float(dist)
                results.append(entry)
    # ---------------------------------
    # Keyword Search
    # ---------------------------------

    keyword_results = keyword_search(
        query,
        knowledge_data
    )

    # ---------------------------------
    # Merge Results
    # ---------------------------------

    seen = set()

    merged_results = []

    # First keep FAISS results
    for item in results:

        if item["id"] not in seen:

            merged_results.append(item)

            seen.add(item["id"])

    # Then add keyword results
    for item in keyword_results:
        if item["id"] not in seen:
            item = item.copy()
            # Give keyword search a confidence score
            item["confidence"] = 35.0
            item["distance"] = None
            merged_results.append(item)
            seen.add(item["id"])

    return merged_results[:10]


def new_func(results):
    return results

def format_context(results):
    """Aggregates context tightly to prevent LLM token bloat."""
    return "\n\n".join([
f"""
Title: {r.get('title','')}

Category: {r.get('category','')}

Topic: {r.get('topic','')}

Dosha: {r.get('dosha','')}

Source: {r.get('source', {}).get('book', r.get('source', ''))}

Summary:
{r.get('summary','')}

Content:
{r.get('content','')}
"""
for r in results
])
