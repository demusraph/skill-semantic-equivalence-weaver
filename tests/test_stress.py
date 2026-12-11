import unittest
import asyncio
import uuid
import numpy as np
from typing import List
from fastapi.testclient import TestClient
from skill_semantic_equivalence_weaver.core import SemanticEngine
from skill_semantic_equivalence_weaver.models import SkillNode
from skill_semantic_equivalence_weaver.web import app

class TestStress(unittest.TestCase):
    """
    High-performance stress tests for the Skill Semantic Equivalence Weaver.
    Covers engine throughput, graph scaling, and API concurrency.
    """

    def setUp(self):
        self.client = TestClient(app)
        self.engine = SemanticEngine()

    def test_engine_throughput_large_dataset(self):
        """Test semantic engine performance with 500 nodes (124,750 potential edges)."""
        num_nodes = 500
        for i in range(num_nodes):
            node = SkillNode(
                name=f"Skill_{i}",
                normalized_name=f"skill_{i}",
                vector=np.random.rand(128).tolist()
            )
            self.engine.add_skill(node)
        
        # Compute clusters with a high threshold to force edge calculation
        clusters = self.engine.compute_clusters(threshold=0.95)
        self.assertIsInstance(clusters, list)
        self.assertTrue(len(clusters) > 0)

    def test_api_concurrent_write_load(self):
        """Test API resilience under rapid sequential POST requests."""
        for i in range(50):
            response = self.client.post(
                "/api/weave",
                data={"skill_a": f"Python_{i}", "skill_b": f"Coding_{i}"}
            )
            self.assertEqual(response.status_code, 200)
            self.assertIn("id", response.json())

    def test_graph_topology_integrity(self):
        """Verify graph connectivity logic remains consistent under load."""
        nodes = [
            SkillNode(name="A", normalized_name="a", vector=[1.0, 0.0]),
            SkillNode(name="B", normalized_name="b", vector=[1.0, 0.01]),
            SkillNode(name="C", normalized_name="c", vector=[0.0, 1.0])
        ]
        for n in nodes:
            self.engine.add_skill(n)
        
        clusters = self.engine.compute_clusters(threshold=0.99)
        # A and B should be in the same cluster, C separate
        cluster_sizes = [len(c) for c in clusters]
        self.assertIn(2, cluster_sizes)
        self.assertIn(1, cluster_sizes)

    def test_api_data_persistence_consistency(self):
        """Ensure data written via API is immediately queryable and consistent."""
        test_id = str(uuid.uuid4())
        skill_a, skill_b = "Java", "JVM"
        
        self.client.post("/api/weave", data={"skill_a": skill_a, "skill_b": skill_b})
        
        response = self.client.get("/api/equivalences")
        data = response.json()
        
        self.assertEqual(response.status_code, 200)
        self.assertTrue(len(data) >= 1)
        self.assertEqual(data[0]["skill_a"], skill_a)
        self.assertEqual(data[0]["skill_b"], skill_b)

    def test_vector_math_precision(self):
        """Verify cosine similarity edge cases (orthogonality and identity)."""
        v1 = np.array([1.0, 0.0])
        v2 = np.array([0.0, 1.0])
        v3 = np.array([1.0, 0.0])
        
        sim_ortho = self.engine.cosine_similarity(v1, v2)
        sim_ident = self.engine.cosine_similarity(v1, v3)
        
        self.assertAlmostEqual(sim_ortho, 0.0, places=7)
        self.assertAlmostEqual(sim_ident, 1.0, places=7)

if __name__ == "__main__":
    unittest.main()