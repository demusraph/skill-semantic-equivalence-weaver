import asyncio
import json
import sqlite3
import uuid
from dataclasses import dataclass, asdict
from datetime import datetime
from typing import List, Dict, Any, Optional

from fastapi import FastAPI, Request, Form, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from starlette.responses import JSONResponse

# --- Domain Models ---

@dataclass
class SkillEquivalence:
    id: str
    skill_a: str
    skill_b: str
    similarity_score: float
    timestamp: str

# --- Persistence Layer ---

class DatabaseManager:
    def __init__(self, db_path: str = "skills.db"):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS equivalences (
                    id TEXT PRIMARY KEY,
                    skill_a TEXT,
                    skill_b TEXT,
                    similarity_score REAL,
                    timestamp TEXT
                )
            """)

    def save_equivalence(self, eq: SkillEquivalence):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                "INSERT INTO equivalences VALUES (?, ?, ?, ?, ?)",
                (eq.id, eq.skill_a, eq.skill_b, eq.similarity_score, eq.timestamp)
            )

    def get_all(self) -> List[Dict[str, Any]]:
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute("SELECT * FROM equivalences ORDER BY timestamp DESC")
            return [dict(row) for row in cursor.fetchall()]

# --- Application Logic ---

app = FastAPI(title="Skill Semantic Equivalence Weaver")
db = DatabaseManager()

# --- Web UI Templates ---

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en" class="dark">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Skill Weaver</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <style>
        body { background-color: #09090B; color: #FAFAFA; font-family: 'Inter', sans-serif; }
        .card { background-color: #121214; border: 1px solid #27272A; }
        .input-field { background: #09090B; border: 1px solid #27272A; }
    </style>
</head>
<body class="p-8">
    <div class="max-w-4xl mx-auto">
        <header class="mb-12">
            <h1 class="text-2xl font-bold tracking-tight">Skill Semantic Weaver</h1>
            <p class="text-zinc-500 text-sm mt-1">Compute and persist semantic equivalence metrics between skill nodes.</p>
        </header>

        <div class="card p-6 mb-8 rounded-lg">
            <form id="weaverForm" class="grid grid-cols-1 md:grid-cols-3 gap-4">
                <input type="text" name="skill_a" placeholder="Primary Skill" class="input-field p-3 rounded text-sm focus:outline-none focus:border-zinc-500" required>
                <input type="text" name="skill_b" placeholder="Target Skill" class="input-field p-3 rounded text-sm focus:outline-none focus:border-zinc-500" required>
                <button type="submit" class="bg-white text-black font-medium py-2 px-4 rounded hover:bg-zinc-200 transition-colors text-sm">Weave Equivalence</button>
            </form>
        </div>

        <div id="results" class="space-y-3">
            <!-- Dynamic Content -->
        </div>
    </div>

    <script>
        async function loadData() {
            const res = await fetch('/api/equivalences');
            const data = await res.json();
            const container = document.getElementById('results');
            container.innerHTML = data.map(item => `
                <div class="card p-4 rounded flex justify-between items-center text-sm">
                    <div>
                        <span class="font-mono text-zinc-400">${item.skill_a}</span>
                        <span class="mx-2 text-zinc-600">↔</span>
                        <span class="font-mono text-zinc-400">${item.skill_b}</span>
                    </div>
                    <div class="font-mono font-bold text-emerald-500">${(item.similarity_score * 100).toFixed(1)}%</div>
                </div>
            `).join('');
        }

        document.getElementById('weaverForm').onsubmit = async (e) => {
            e.preventDefault();
            const formData = new FormData(e.target);
            await fetch('/api/weave', { method: 'POST', body: formData });
            e.target.reset();
            loadData();
        };

        loadData();
    </script>
</body>
</html>
"""

# --- API Endpoints ---

@app.get("/", response_class=HTMLResponse)
async def index():
    return HTML_TEMPLATE

@app.get("/api/equivalences")
async def list_equivalences():
    return db.get_all()

@app.post("/api/weave")
async def weave(skill_a: str = Form(...), skill_b: str = Form(...)):
    # Simulated semantic equivalence algorithm (Jaccard-like heuristic)
    s1, s2 = set(skill_a.lower()), set(skill_b.lower())
    intersection = len(s1.intersection(s2))
    union = len(s1.union(s2))
    score = intersection / union if union > 0 else 0.0
    
    eq = SkillEquivalence(
        id=str(uuid.uuid4()),
        skill_a=skill_a,
        skill_b=skill_b,
        similarity_score=score,
        timestamp=datetime.utcnow().isoformat()
    )
    db.save_equivalence(eq)
    return {"status": "success", "id": eq.id}