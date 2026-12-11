# PRD: Skill Semantic Equivalence Weaver

## 1. Executive Summary & Problem-Solution Fit
**Skill Semantic Equivalence Weaver** is a middleware engine designed to resolve the "Nomenclature Fragmentation" problem in enterprise talent management. Organizations currently store identical competencies under disparate labels (e.g., "Python Developer," "Software Engineer (Python)," "PyData Specialist"). This fragmentation renders downstream AI agents ineffective at talent-to-task matching.

The Weaver solves this by implementing a **Canonical Ontology Reconciliation Pipeline**. It ingests raw, polymorphic skill strings, projects them into a high-dimensional vector space, performs density-based clustering, and maps them to a versioned, immutable canonical graph. This provides a deterministic interface for downstream agents to query standardized skill identifiers.

---

## 2. Target Personas & Core User Stories

| Persona | Goal | User Story |
| :--- | :--- | :--- |
| **Data Engineer** | Pipeline Integration | As a Data Engineer, I want a REST/gRPC API to ingest raw skill strings so that I can normalize data streams in real-time. |
| **Ontology Manager** | Governance | As an Ontology Manager, I want to review probabilistic clusters so that I can approve or reject mappings to the canonical graph. |
| **AI Agent** | Inference | As an AI Agent, I want to query the canonical graph for skill equivalence so that I can match talent to tasks with high precision. |

---

## 3. MoSCoW Feature Matrix

### P0: Must-Have (MVP)
*   **Vector Embedding Pipeline:** Integration with `sentence-transformers` (e.g., `all-MiniLM-L6-v2`) for skill string vectorization.
*   **Canonical Graph Schema:** Neo4j or NetworkX-based structure for storing `CanonicalSkill` nodes and `Alias` edges.
*   **Reconciliation Engine:** Cosine similarity thresholding for automated mapping of incoming strings to existing canonical nodes.
*   **Versioned Ontology:** Immutable snapshots of the skill graph to ensure reproducibility in AI inference.

### P1: Should-Have
*   **Conflict Resolution Dashboard:** A React-based UI for human-in-the-loop (HITL) overrides of low-confidence mappings.
*   **Incremental Learning:** Ability to update the graph without full re-indexing of the entire corpus.
*   **API Rate Limiting & Auth:** JWT-based authentication for secure integration with enterprise HRIS systems.

### P2: Delight
*   **Cross-Lingual Support:** Multi-language embedding support for global skill normalization.
*   **Drift Detection:** Automated alerts when incoming skill distributions deviate significantly from the canonical ontology.

---

## 4. Non-Functional Requirements

*   **Latency (p95):** < 200ms for single-skill resolution; < 2s for batch reconciliation of 1,000 skills.
*   **Memory Footprint:** The embedding model and graph index must reside within a 4GB RAM envelope for containerized deployment.
*   **Offline-Readiness:** The system must support local model loading (no external API calls to OpenAI/Cohere) to ensure data privacy and zero-latency inference.
*   **Scalability:** Horizontal scaling of the reconciliation engine via stateless worker nodes; graph persistence via ACID-compliant storage.
*   **Type Safety:** 100% strict Python type hinting (`mypy` compliant) and Pydantic v2 data validation for all API schemas.

---

## 5. Quantitative Success Metrics & KPIs

1.  **Reconciliation Precision:** > 95% accuracy on automated mappings (validated against a gold-standard test set).
2.  **Normalization Throughput:** Ability to process 5,000 skill strings per minute per worker node.
3.  **Human Intervention Rate:** < 5% of incoming skill strings requiring manual override after 3 months of model fine-tuning.
4.  **Graph Consistency:** 0% orphaned nodes (every alias must map to a canonical root).
5.  **System Availability:** 99.9% uptime for the reconciliation API.