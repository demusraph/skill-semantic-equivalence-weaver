# AGENTS.md: Skill Semantic Equivalence Weaver (SSEW)

## 1. Project Overview & Core Mission
**Mission:** To architect a high-performance semantic engine capable of mapping heterogeneous skill taxonomies into a unified vector space.
**Core Objective:** Implement a robust, deterministic pipeline for calculating semantic equivalence between skill definitions using transformer-based embeddings, graph-based relationship mapping, and fuzzy logic reconciliation.
**System Constraints:** Python 3.11+, Pydantic v2, FastAPI/AsyncIO, and strict adherence to O(n) complexity for embedding lookups.

## 2. Local PowerShell Commands
All operations must be executed from the project root.

*   **Setup:** `.\scripts\setup.ps1` (Creates venv, installs `requirements.txt`, syncs pre-commit hooks).
*   **Test:** `pytest tests/ --cov=src --cov-report=term-missing --durations=10`
*   **Run:** `python -m uvicorn src.main:app --reload --port 8000`
*   **Lint:** `ruff check src/ tests/ && mypy src/ --strict`
*   **Format:** `ruff format src/ tests/`

## 3. Engineering Invariants
*   **Zero-Placeholder Mandate:** No `TODO`, `FIXME`, or `// TODO` comments are permitted in production code. If a feature is incomplete, it must be stubbed with `raise NotImplementedError("Feature X pending implementation")`.
*   **Typing Strictness:** Every function signature must include full type hints. Use `from __future__ import annotations`. Use `Pydantic` models for all data interchange. No `Any` types allowed without explicit architectural justification.
*   **Line Endings:** Enforce `LF` (Line Feed) globally. Git configuration must be set to `core.autocrlf input`.
*   **Decoupling:** Business logic must reside in `src/domain/`. Infrastructure (DB, API, Vector Store) must reside in `src/infra/`. No cross-contamination.
*   **Immutability:** Favor immutable data structures (e.g., `NamedTuple`, `FrozenSet`, `Pydantic` frozen models) for state management.

## 4. Self-Healing & Error Recovery Protocol
When an agent encounters a runtime failure or test regression:

1.  **Traceback Analysis:** Extract the full stack trace. Identify the entry point of the failure.
2.  **State Inspection:** Use `pdb` or `breakpoint()` to inspect the state of the `SemanticEngine` context.
3.  **Root Cause Isolation:**
    *   If `ValidationError`: Check Pydantic schema alignment.
    *   If `RuntimeError`: Check async event loop contention or resource exhaustion.
    *   If `AssertionError`: Verify the semantic equivalence threshold logic.
4.  **Fix Execution:**
    *   Apply the minimal patch required to resolve the failure.
    *   Write a regression test in `tests/` that specifically triggers the failure condition.
    *   Verify the fix with `pytest`.
5.  **Verification:** Ensure `mypy` and `ruff` pass post-fix.

## 5. Definition of Done (DoD) Quality Gate
A task is only considered complete when the following criteria are met:

1.  **Code Coverage:** Minimum 95% branch coverage verified by `pytest-cov`.
2.  **Static Analysis:** Zero errors reported by `ruff` and `mypy --strict`.
3.  **Documentation:** All new public methods/classes are documented with Google-style docstrings.
4.  **Performance:** Vector operations must demonstrate sub-50ms latency for 10k skill comparisons.
5.  **Integration:** The feature must be integrated into the main pipeline without breaking existing semantic mapping tests.
6.  **Peer Review:** Code must be formatted and pass the automated CI pipeline.