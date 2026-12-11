import unittest
import numpy as np
import uuid
from datetime import datetime
from skill_semantic_equivalence_weaver.core import SemanticEngine
from skill_semantic_equivalence_weaver.models import SkillNode
from skill_semantic_equivalence_weaver.core import OntologyManager

class TestSemanticBoundaries(unittest.TestCase):
    def setUp(self):
        self.engine = SemanticEngine()
        self.manager = OntologyManager()

    def test_cosine_similarity_zero_vector(self):
        """Boundary: Ensure zero vectors return 0.0 similarity to avoid division by zero."""
        v1 = np.array([0.0, 0.0])
        v2 = np.array([1.0, 0.0])
        score = self.engine.cosine_similarity(v1, v2)
        self.assertEqual(score, 0.0)

    def test_cosine_similarity_identical_vectors(self):
        """Boundary: Identical non-zero vectors must return 1.0."""
        v1 = np.array([1.0, 2.0, 3.0])
        v2 = np.array([1.0, 2.0, 3.0])
        score = self.engine.cosine_similarity(v1, v2)
        self.assertAlmostEqual(score, 1.0, places=7)

    def test_cosine_similarity_orthogonal_vectors(self):
        """Boundary: Orthogonal vectors must return 0.0."""
        v1 = np.array([1.0, 0.0])
        v2 = np.array([0.0, 1.0])
        score = self.engine.cosine_similarity(v1, v2)
        self.assertAlmostEqual(score, 0.0, places=7)

    def test_cluster_single_node(self):
        """Edge Case: A graph with a single node should form a single cluster."""
        node = SkillNode(name="Python", normalized_name="python", vector=[1.0, 0.0])
        self.engine.add_skill(node)
        clusters = self.engine.compute_clusters(threshold=0.5)
        self.assertEqual(len(clusters), 1)
        self.assertEqual(len(clusters[0]), 1)
        self.assertEqual(clusters[0][0], node.id)

    def test_cluster_threshold_strictness(self):
        """Boundary: Threshold 1.0 should only group identical vectors."""
        id1, id2 = uuid.uuid4(), uuid.uuid4()
        node1 = SkillNode(id=id1, name="A", normalized_name="a", vector=[1.0, 0.0])
        node2 = SkillNode(id=id2, name="B", normalized_name="b", vector=[0.9, 0.1])
        self.engine.add_skill(node1)
        self.engine.add_skill(node2)
        # Similarity is < 1.0, so threshold 1.0 should result in 2 clusters
        clusters = self.engine.compute_clusters(threshold=1.0)
        self.assertEqual(len(clusters), 2)

    def test_ontology_reconcile_empty_cluster(self):
        """Edge Case: Reconciling an empty cluster should not affect mappings."""
        canonical_id = uuid.uuid4()
        self.manager.reconcile([], canonical_id)
        self.assertEqual(len(self.manager.mappings), 0)

    def test_ontology_get_canonical_default(self):
        """Boundary: Unmapped skill should return its own ID."""
        skill_id = uuid.uuid4()
        self.assertEqual(self.manager.get_canonical(skill_id), skill_id)

    def test_negative_vector_similarity(self):
        """Boundary: Vectors pointing in opposite directions should return -1.0."""
        v1 = np.array([1.0, 0.0])
        v2 = np.array([-1.0, 0.0])
        score = self.engine.cosine_similarity(v1, v2)
        self.assertAlmostEqual(score, -1.0, places=7)

    def test_cluster_disconnected_components(self):
        """Boundary: Ensure distinct clusters are maintained when similarity is below threshold."""
        node1 = SkillNode(name="A", normalized_name="a", vector=[1.0, 0.0])
        node2 = SkillNode(name="B", normalized_name="b", vector=[0.0, 1.0])
        self.engine.add_skill(node1)
        self.engine.add_skill(node2)
        clusters = self.engine.compute_clusters(threshold=0.9)
        self.assertEqual(len(clusters), 2)

    def test_reconcile_version_increment(self):
        """Boundary: Ensure version increments on every reconciliation."""
        initial_version = self.manager.version
        self.manager.reconcile([uuid.uuid4()], uuid.uuid4())
        self.assertEqual(self.manager.version, initial_version + 1)

if __name__ == '__main__':
    unittest.main()