"""Relationship data models."""

from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class AssetRelationship:
    """Relationship between two assets."""
    relationship_type: str  # foreign_key, references, derived_from, contains, related_to
    source_asset_id: str
    target_asset_id: str
    target_asset_name: str
    
    # For structured relationships
    source_columns: Optional[List[str]] = None
    target_columns: Optional[List[str]] = None
    
    # For semantic relationships
    relationship_strength: float = 1.0  # 0.0 to 1.0
    relationship_description: Optional[str] = None
    
    is_bidirectional: bool = False
    
    def to_dict(self):
        """Convert to dictionary."""
        return {
            "relationship_type": self.relationship_type,
            "source_asset_id": self.source_asset_id,
            "target_asset_id": self.target_asset_id,
            "target_asset_name": self.target_asset_name,
            "source_columns": self.source_columns,
            "target_columns": self.target_columns,
            "relationship_strength": self.relationship_strength,
            "relationship_description": self.relationship_description,
            "is_bidirectional": self.is_bidirectional
        }


@dataclass
class GraphNode:
    """Node in relationship graph."""
    asset_id: str
    asset_name: str
    asset_type: str
    data_format: str  # structured, unstructured
    depth: int


@dataclass
class GraphEdge:
    """Edge in relationship graph."""
    source_id: str
    target_id: str
    relationship_type: str
    strength: float
    description: Optional[str] = None


@dataclass
class RelationshipGraph:
    """Graph of asset relationships."""
    nodes: List[GraphNode] = field(default_factory=list)
    edges: List[GraphEdge] = field(default_factory=list)
