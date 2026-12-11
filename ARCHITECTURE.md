# ARCHITECTURE.md: Skill Semantic Equivalence Weaver (SSEW)

## 1. High-Level System Topology

SSEW operates as a decoupled, asynchronous pipeline. It ingests polymorphic skill strings, projects them into a high-dimensional vector space, performs graph-based community detection, and persists the resulting canonical mapping.

```mermaid
graph TD
    subgraph Ingress
        API[FastAPI Gateway] --> Queue[Task Queue/Worker]
    end
    subgraph Processing
        Queue --> Embedder[Embedding Engine]
        Embedder --> VectorStore[(SQLite/VSS)]
        VectorStore --> GraphEngine[Louvain/Leiden Clustering]
    end
    subgraph Persistence
        GraphEngine --> Ontology[(Canonical Ontology DB)]
        Ontology --> Dashboard[Tailwind/HTMX UI]
    end
```

## 2. Tech Stack Rationale

*   **Python 3.11+**: Leverages `TaskGroup` and `Self` types for robust concurrency and strict typing.
*   **Pydantic v2**: Core data validation layer; utilizes Rust-based parsing for high-throughput schema enforcement.
*   **FastAPI**: Asynchronous-first framework; provides native OpenAPI schema generation for downstream integration.
*   **SQLite + sqlite-vss**: Chosen for local-first, high-performance vector similarity search without the operational overhead of a dedicated vector DB (e.g., Pinecone/Milvus).
*   **Tailwind CSS + HTMX**: Eliminates heavy JS framework overhead (React/Vue) while maintaining a reactive, server-side rendered dashboard.
*   **NetworkX**: Used for graph-based community detection to identify semantic clusters in the skill ontology.

## 3. Module & Directory Layout

```text
/ssew
├── /api              # FastAPI routes and dependency injection
├── /core             # Business logic: Embedding, Clustering, Ontology
│   ├── embedding.py  # Vectorization logic (Sentence-Transformers)
│   ├── graph.py      # NetworkX community detection algorithms
│   └── canonical.py  # Versioned ontology management
├── /db               # SQLite schema, migrations, and VSS integration
├── /schemas          # Pydantic v2 models
├── /ui               # Tailwind templates and HTMX handlers
├── /worker           # Background task processing (Celery/RQ)
└── main.py           # Application entry point
```

## 4. Data Flow & Component Interaction Pipeline

1.  **Ingestion**: Raw skill strings are submitted via `POST /skills/ingest`. Pydantic models validate input and push to the `TaskQueue`.
2.  **Vectorization**: The `Embedder` module pulls from the queue, converts strings to `float32` vectors using a pre-trained transformer model (e.g., `all-MiniLM-L6-v2`).
3.  **Similarity Search**: The `VectorStore` performs a K-Nearest Neighbor (KNN) search to identify potential existing matches.
4.  **Clustering**: If similarity scores fall within the "Ambiguity Zone" (e.g., 0.75 - 0.88), the `GraphEngine` re-evaluates the node's position within the existing skill graph to determine if it should merge into a canonical node or spawn a new one.
5.  **Canonicalization**: The `CanonicalOntology` service updates the versioned graph, incrementing the ontology state and triggering a cache invalidation for the UI.

## 5. Security & Boundary Isolation

*   **Input Sanitization**: All incoming skill strings are normalized (Unicode normalization, whitespace stripping) before entering the embedding pipeline to prevent injection of adversarial semantic noise.
*   **Boundary Isolation**: The `Core` logic is strictly decoupled from the `API` layer. The `Core` modules have no knowledge of HTTP requests, allowing for CLI-based batch processing or unit testing without mocking network interfaces.
*   **Database Constraints**: SQLite is configured with `PRAGMA foreign_keys = ON` and `PRAGMA journal_mode = WAL` to ensure ACID compliance during concurrent read/write operations.
*   **Dependency Pinning**: All third-party dependencies are pinned via `requirements.txt` with hash verification to prevent supply-chain attacks.
*   **Rate Limiting**: FastAPI `RateLimiter` middleware is applied to the ingestion endpoint to prevent resource exhaustion during high-volume semantic mapping tasks.