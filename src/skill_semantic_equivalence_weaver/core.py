import numpy as np
from typing import List, Dict, Tuple
from uuid import UUID
from .models import SkillNode

class SemanticEngine:
    """
    Core engine for calculating semantic similarity and managing 
    the skill graph topology using a Disjoint Set Union (DSU) approach.
    """
    
    @staticmethod
    def cosine_similarity(v1: np.ndarray, v2: np.ndarray) -> float:
        norm_v1 = np.linalg.norm(v1)
        norm_v2 = np.linalg.norm(v2)
        if norm_v1 == 0 or norm_v2 == 0:
            return 0.0
        return float(np.dot(v1, v2) / (norm_v1 * norm_v2))

    def __init__(self):
        self.nodes: Dict[UUID, np.ndarray] = {}
        self.parent: Dict[UUID, UUID] = {}

    def add_skill(self, node: SkillNode):
        self.nodes[node.id] = np.array(node.vector)
        self.parent[node.id] = node.id

    def _find(self, i: UUID) -> UUID:
        if self.parent[i] == i:
            return i
        self.parent[i] = self._find(self.parent[i])
        return self.parent[i]

    def _union(self, i: UUID, j: UUID):
        root_i = self._find(i)
        root_j = self._find(j)
        if root_i != root_j:
            self.parent[root_i] = root_j

    def compute_clusters(self, threshold: float = 0.85) -> List[List[UUID]]:
        """
        Performs community detection based on semantic similarity edges.
        """
        node_ids = list(self.nodes.keys())
        
        # Build adjacency based on threshold using DSU
        for i in range(len(node_ids)):
            for j in range(i + 1, len(node_ids)):
                id1, id2 = node_ids[i], node_ids[j]
                sim = self.cosine_similarity(self.nodes[id1], self.nodes[id2])
                if sim >= threshold:
                    self._union(id1, id2)
        
        # Group by root
        clusters: Dict[UUID, List[UUID]] = {}
        for node_id in node_ids:
            root = self._find(node_id)
            if root not in clusters:
                clusters[root] = []
            clusters[root].append(node_id)
            
        return list(clusters.values())

class OntologyManager:
    """
    Handles versioned canonicalization of the skill graph.
    """
    def __init__(self):
        self.version: int = 1
        self.mappings: Dict[UUID, UUID] = {}

    def reconcile(self, cluster: List[UUID], canonical_id: UUID):
        """
        Maps all nodes in a cluster to a single canonical ID.
        """
        for node_id in cluster:
            self.mappings[node_id] = canonical_id
        self.version += 1

    def get_canonical(self, skill_id: UUID) -> UUID:
        return self.mappings.get(skill_id, skill_id)