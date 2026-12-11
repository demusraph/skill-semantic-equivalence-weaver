import unittest
import numpy as np
import uuid
from skill_semantic_equivalence_weaver.models import SkillNode, CanonicalMapping
from skill_semantic_equivalence_weaver.core import SemanticEngine, OntologyManager

class TestCoreEngine(unittest.TestCase):
    def setUp(self):
        self.engine = SemanticEngine()
        self.manager = OntologyManager()

    def test_cosine_similarity_identical(self):
        v = np.array([1.0, 2.0, 3.0])
        score = self.engine.cosine_similarity(v, v)
        self.assertAlmostEqual(score, 1.0, places=7)

    def test_cosine_similarity_orthogonal(self):
        v1 = np.array([1.0, 0.0])
        v2 = np.array([0.0, 1.0])
        score = self.engine.cosine_similarity(v1, v2)
        self.assertEqual(score, 0.0)

    def test_cosine_similarity_zero_vector(self):
        v1 = np.array([0.0, 0.0])
        v2 = np.array([1.0, 1.0])
        score = self.engine.cosine_similarity(v1, v2)
        self.assertEqual(score, 0.0)

    def test_add_skill_graph_integrity(self):
        node = SkillNode(name="Python", normalized_name="python", vector=[1.0, 0.0])
        self.engine.add_skill(node)
        self.assertIn(node.id, self.engine.nodes)

    def test_compute_clusters_threshold(self):
        n1 = SkillNode(name="A", normalized_name="a", vector=[1.0, 0.0])
        n2 = SkillNode(name="B", normalized_name="b", vector=[0.99, 0.01])
        n3 = SkillNode(name="C", normalized_name="c", vector=[0.0, 1.0])
        
        self.engine.add_skill(n1)
        self.engine.add_skill(n2)
        self.engine.add_skill(n3)
        
        clusters = self.engine.compute_clusters(threshold=0.9)
        self.assertEqual(len(clusters), 2)
        cluster_sizes = [len(c) for c in clusters]
        self.assertIn(2, cluster_sizes)
        self.assertIn(1, cluster_sizes)

    def test_ontology_reconcile(self):
        cluster = [uuid.uuid4(), uuid.uuid4()]
        canonical = uuid.uuid4()
        self.manager.reconcile(cluster, canonical)
        
        for node_id in cluster:
            self.assertEqual(self.manager.get_canonical(node_id), canonical)

    def test_ontology_versioning(self):
        initial_version = self.manager.version
        self.manager.reconcile([uuid.uuid4()], uuid.uuid4())
        self.assertEqual(self.manager.version, initial_version + 1)

    def test_get_canonical_default(self):
        random_id = uuid.uuid4()
        self.assertEqual(self.manager.get_canonical(random_id), random_id)

    def test_skill_node_immutability(self):
        node = SkillNode(name="Test", normalized_name="test", vector=[0.1])
        with self.assertRaises(Exception):
            node.id = uuid.uuid4()

    def test_canonical_mapping_validation(self):
        with self.assertRaises(ValueError):
            CanonicalMapping(
                source_skill_id=uuid.uuid4(),
                canonical_skill_id=uuid.uuid4(),
                confidence_score=1.5
            )

if __name__ == '__main__':
    unittest.main()