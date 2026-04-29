# 🧠 Design Notes

## Decision I Would Change with More Time

### Current Approach

The system uses an in-memory catalog and LLM prompt-based matching to determine the best HS code based on commodity descriptions.

### Limitation

This approach has several limitations:

- Does not scale well with large datasets
- Depends heavily on prompt quality
- Sends entire catalog to LLM (inefficient)
- Higher token usage and latency

---

## Proposed Improvement

I would replace this with a **retrieval-augmented architecture (RAG)**:

1. Store commodity catalog in a vector database (FAISS / Pinecone)
2. Generate embeddings for descriptions
3. Retrieve top-k relevant matches based on similarity
4. Pass only filtered results to the LLM

---

## Benefits

- Improved accuracy (contextually relevant inputs)
- Reduced token usage
- Better performance and scalability
- Lower latency and cost
- Reduced hallucination risk

---

## Trade-offs

- Additional infrastructure complexity
- Requires embedding pipeline
- Slight increase in system design complexity

---

## Why This Matters

This change transitions the system from:

> prompt-based matching → retrieval + reasoning system

Which is a more production-ready architecture for document intelligence platforms.
