import unittest
import uuid
from datetime import datetime
from pydantic import ValidationError
from src.skill_semantic_equivalence_weaver.models import SkillNode, CanonicalMapping, ClusterUpdate

class TestValidation(unittest.TestCase):
    """
    Exhaustive validation suite for SSEW domain models.
    Ensures schema enforcement, type safety, and constraint integrity.
    """

    def test_skill_node_creation_success(self):
        """Test valid SkillNode instantiation."""
        node = SkillNode(
            name="Python",
            normalized_name="python",
            vector=[0.1, 0.2, 0.3]
        )
        self.assertIsInstance(node.id, uuid.UUID)
        self.assertEqual(node.name, "Python")
        self.assertEqual(len(node.vector), 3)

    def test_skill_node_missing_fields(self):
        """Test Pydantic validation error when required fields are missing."""
        with self.assertRaises(ValidationError):
            SkillNode(name="Python")  # Missing normalized_name and vector

    def test_skill_node_invalid_vector_type(self):
        """Test Pydantic validation error for non-list vector input."""
        with self.assertRaises(ValidationError):
            SkillNode(
                name="Python",
                normalized_name="python",
                vector="not-a-list"
            )

    def test_canonical_mapping_bounds_check_low(self):
        """Test confidence_score lower bound constraint (ge=0.0)."""
        with self.assertRaises(ValidationError):
            CanonicalMapping(
                source_skill_id=uuid.uuid4(),
                canonical_skill_id=uuid.uuid4(),
                confidence_score=-0.1
            )

    def test_canonical_mapping_bounds_check_high(self):
        """Test confidence_score upper bound constraint (le=1.0)."""
        with self.assertRaises(ValidationError):
            CanonicalMapping(
                source_skill_id=uuid.uuid4(),
                canonical_skill_id=uuid.uuid4(),
                confidence_score=1.1
            )

    def test_canonical_mapping_valid(self):
        """Test valid CanonicalMapping instantiation."""
        mapping = CanonicalMapping(
            source_skill_id=uuid.uuid4(),
            canonical_skill_id=uuid.uuid4(),
            confidence_score=0.95
        )
        self.assertEqual(mapping.confidence_score, 0.95)
        self.assertFalse(mapping.is_manual_override)

    def test_cluster_update_types(self):
        """Test ClusterUpdate type enforcement for member_ids."""
        with self.assertRaises(ValidationError):
            ClusterUpdate(
                cluster_id="c1",
                member_ids=["not-a-uuid"],
                centroid_vector=[0.1, 0.2]
            )

    def test_skill_node_frozen_config(self):
        """Test that SkillNode is immutable due to frozen=True."""
        node = SkillNode(
            name="Java",
            normalized_name="java",
            vector=[0.5, 0.5]
        )
        with self.assertRaises(Exception):
            node.name = "Python"

    def test_uuid_coercion(self):
        """Test that string UUIDs are correctly coerced into UUID objects."""
        uid = uuid.uuid4()
        mapping = CanonicalMapping(
            source_skill_id=str(uid),
            canonical_skill_id=str(uid),
            confidence_score=0.5
        )
        self.assertEqual(mapping.source_skill_id, uid)

    def test_datetime_default_factory(self):
        """Test that created_at is automatically populated."""
        node = SkillNode(
            name="C++",
            normalized_name="cpp",
            vector=[0.0, 0.0]
        )
        self.assertIsInstance(node.created_at, datetime)
        # Ensure it's recent (within 1 second)
        self.assertTrue((datetime.utcnow() - node.created_at).total_seconds() < 1.0)

if __name__ == "__main__":
    unittest.main()