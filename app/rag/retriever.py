"""
RAG Retriever Module - Correct Vector Database implementation using FAISS and NVIDIA Embeddings.
"""
import os
import numpy as np
import faiss
from openai import OpenAI

# The Knowledge Base
knowledge_base_items = [
    {"topic": "machine learning", "content": "Machine learning involves training models using data to find patterns and predict outcomes."},
    {"topic": "data structures", "content": "Data structures organize data efficiently. Common examples include arrays, linked lists, and hash tables."},
    {"topic": "python", "content": "Python is widely used for AI and ML due to its simplicity and powerful libraries like pandas and scikit-learn."},
    {"topic": "overfitting", "content": "Overfitting is when a model performs well on training data but poorly on unseen data. Use regularization, more data, or simpler models to prevent it."},
    {"topic": "gradient descent", "content": "Gradient descent is an optimization algorithm that minimizes loss by updating parameters in the opposite direction of the gradient."},
    {"topic": "time complexity", "content": "Time complexity estimates how runtime grows with input size. O(1) is constant, O(n) is linear, O(n^2) is quadratic."},
    {"topic": "sql joins", "content": "SQL JOINs combine rows from two or more tables based on a related column between them. Common types are INNER, LEFT, RIGHT, and FULL joins."},
    {"topic": "linear regression", "content": "Linear regression is a statistical method for modeling the relationship between a dependent variable and one or more independent variables."},
    {"topic": "logistic regression", "content": "Logistic regression models the probability of a binary outcome. It uses a sigmoid function to output a value between 0 and 1."},
    {"topic": "neural networks", "content": "Neural networks are computing systems inspired by biological brains. They consist of interconnected nodes (neurons) organized in layers."},
    {"topic": "convolutional neural networks", "content": "CNNs are deep neural networks commonly applied to analyzing visual imagery, using convolutional layers to learn spatial hierarchies."},
    {"topic": "recurrent neural networks", "content": "RNNs process sequential data like time series or natural language, using internal memory to maintain information about previous inputs."},
    {"topic": "transformer models", "content": "Transformers use self-attention mechanisms to weigh the importance of different parts of input data. They are the foundation of modern LLMs."},
    {"topic": "regularization", "content": "Regularization prevents overfitting by adding a penalty term to the loss function. Common methods are L1 (Lasso) and L2 (Ridge)."},
    {"topic": "bias-variance tradeoff", "content": "High bias models underfit data (too simple), while high variance models overfit (too complex). The goal is to find the optimal balance."},
    {"topic": "cross-validation", "content": "Cross-validation evaluates models by partitioning data into folds, training on some and testing on others, ensuring generalized performance."}
]

documents = [item["topic"] + ": " + item["content"] for item in knowledge_base_items]

# Globals for the Vector DB
_client = None
_index = None

def get_client() -> OpenAI:
    """Initialize the OpenAI client for NVIDIA endpoints with failover."""
    global _client
    if _client is None:
        key = os.getenv("NVIDIA_API_KEY_1") or os.getenv("NVIDIA_API_KEY_2")
        if not key:
            print("[RAG] Warning: No NVIDIA API keys found in environment.")
        _client = OpenAI(base_url="https://integrate.api.nvidia.com/v1", api_key=key)
    return _client

def get_embedding(text: str, input_type: str = "query") -> np.ndarray:
    """Get embedding from NVIDIA API. input_type should be 'query' or 'passage'."""
    client = get_client()
    res = client.embeddings.create(
        input=[text],
        model="nvidia/nv-embedqa-e5-v5",
        encoding_format="float",
        extra_body={"input_type": input_type, "truncate": "NONE"}
    )
    return np.array(res.data[0].embedding, dtype=np.float32)

def build_index():
    """Build the FAISS vector index by embedding all documents."""
    global _index
    if _index is not None:
        return
        
    print("[RAG] Building FAISS Vector Index with NVIDIA Embeddings...")
    client = get_client()
    try:
        # Batch embed all documents
        res = client.embeddings.create(
            input=documents,
            model="nvidia/nv-embedqa-e5-v5",
            encoding_format="float",
            extra_body={"input_type": "passage", "truncate": "NONE"}
        )
        embeddings = [d.embedding for d in res.data]
        embed_matrix = np.array(embeddings, dtype=np.float32)
        
        # Initialize FAISS Index (L2 distance)
        embed_dim = embed_matrix.shape[1]
        _index = faiss.IndexFlatL2(embed_dim)
        _index.add(embed_matrix)
        print(f"[RAG] Successfully built index with {len(documents)} documents (Dimension: {embed_dim}).")
    except Exception as e:
        print(f"[RAG] Failed to build vector index: {e}")

def retrieve(query: str, top_k: int = 1) -> str:
    """
    Retrieve the most relevant document using Vector Similarity Search.
    """
    if not query:
        return "No relevant content found"
        
    if _index is None:
        build_index()
        
    if _index is None: # Fallback if index building failed
        q = query.lower()
        for doc in documents:
            if q in doc.lower():
                return doc
        return "No relevant content found"

    try:
        # 1. Embed the query
        query_emb = get_embedding(query, input_type="query")
        query_matrix = np.expand_dims(query_emb, axis=0)
        
        # 2. Search the FAISS index
        distances, indices = _index.search(query_matrix, k=top_k)
        
        best_idx = indices[0][0]
        best_distance = distances[0][0]
        
        # The NVIDIA e5-v5 model embeddings can have L2 distances between 0 and ~2.
        # A distance > 1.2 typically means poor semantic similarity.
        if best_distance > 1.2:
            return "No relevant content found"
            
        # Return the actual content (strip the topic prefix)
        return knowledge_base_items[best_idx]["content"]
        
    except Exception as e:
        print(f"[RAG] Retrieval error: {e}")
        return "No relevant content found"