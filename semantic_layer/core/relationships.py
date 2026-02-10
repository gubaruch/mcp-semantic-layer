"""Relationship discovery engine."""

from typing import List, Optional
from semantic_layer.backend.interfaces import IRelationshipHandler
from semantic_layer.models.relationship import AssetRelationship, RelationshipGraph


class RelationshipDiscoveryEngine:
    """Discovers relationships between assets."""
    
    def __init__(self, relationship_handler: IRelationshipHandler):
        self.relationship_handler = relationship_handler
    
    def discover(
        self,
        asset_id: str,
        relationship_types: Optional[List[str]] = None,
        max_depth: int = 1,
        min_strength: float = 0.7
    ) -> RelationshipGraph:
        """Discover relationships for an asset."""
        return self.relationship_handler.discover_relationships(
            asset_id=asset_id,
            relationship_types=relationship_types,
            max_depth=max_depth,
            min_strength=min_strength
        )
    
    def find_related_assets(
        self,
        asset_id: str,
        relationship_type: str,
        max_results: int = 10
    ) -> List[AssetRelationship]:
        """Find assets related by specific relationship type."""
        graph = self.discover(asset_id, relationship_types=[relationship_type], max_depth=1)
        
        # Extract relationships from graph
        relationships = []
        for edge in graph.edges:
            if edge.source_id == asset_id:
                relationships.append(AssetRelationship(
                    relationship_type=edge.relationship_type,
                    source_asset_id=edge.source_id,
                    target_asset_id=edge.target_id,
                    target_asset_name=self._get_asset_name(edge.target_id, graph),
                    relationship_strength=edge.strength,
                    relationship_description=edge.description,
                    is_bidirectional=self._is_bidirectional(edge, graph)
                ))
        
        return relationships[:max_results]
    
    def _get_asset_name(self, asset_id: str, graph: RelationshipGraph) -> str:
        """Get asset name from graph."""
        for node in graph.nodes:
            if node.asset_id == asset_id:
                return node.asset_name
        return asset_id
    
    def _is_bidirectional(self, edge, graph: RelationshipGraph) -> bool:
        """Check if relationship is bidirectional."""
        for e in graph.edges:
            if e.source_id == edge.target_id and e.target_id == edge.source_id:
                return True
        return False
