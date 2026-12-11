from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional
from uuid import UUID, uuid4
from datetime import datetime

class SkillNode(BaseModel):
    model_config = ConfigDict(frozen=True)
    id: UUID = Field(default_factory=uuid4)
    name: str
    normalized_name: str
    vector: List[float]
    created_at: datetime = Field(default_factory=datetime.utcnow)

class CanonicalMapping(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    source_skill_id: UUID
    canonical_skill_id: UUID
    confidence_score: float = Field(ge=0.0, le=1.0)
    is_manual_override: bool = False

class ClusterUpdate(BaseModel):
    cluster_id: str
    member_ids: List[UUID]
    centroid_vector: List[float]