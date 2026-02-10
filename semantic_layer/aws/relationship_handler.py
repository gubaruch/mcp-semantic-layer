"""AWS relationship handler."""

from typing import List, Optional
from semantic_layer.backend.interfaces import IRelationshipHandler, IStructuredDataHandler, IUnstructuredDataHandler
from semantic_layer.models.relationship import AssetRelationship, RelationshipGraph, GraphNode, GraphEdge


class AWSRelationshipHandler(IRelationshipHandler):
    """AWS implementation for relationship discovery."""
    
    def __init__(
        self,
        structured_handler: IStructuredDataHandler,
        unstructured_handler: IUnstructuredDataHandler
    ):
        self.structured_handler = structured_handler
        self.unstructured_handler = unstructured_handler
    
    def discover_relationships(
        self,
        asset_id: str,
        relationship_types: Optional[List[str]] = None,
        max_depth: int = 1,
        min_strength: float = 0.7
    ) -> RelationshipGraph:
        """Discover relationships for an asset."""
        graph = RelationshipGraph()
        visited = set()
        
        # Add source node
        source_asset = self._get_asset(asset_id)
        graph.nodes.append(GraphNode(
            asset_id=asset_id,
            asset_name=source_asset['name'],
            asset_type=source_asset['type'],
            data_format=source_asset['format'],
            depth=0
        ))
        visited.add(asset_id)
        
        # Discover relationships recursively
        self._discover_recursive(
            asset_id=asset_id,
            graph=graph,
            visited=visited,
            current_depth=0,
            max_depth=max_depth,
            relationship_types=relationship_types,
            min_strength=min_strength
        )
        
        return graph
    
    def find_semantic_relationships(
        self,
        asset_id: str,
        min_similarity: float = 0.7,
        max_results: int = 10
    ) -> List[AssetRelationship]:
        """Find semantically similar assets using embeddings."""
        # Not implemented in v0.1.0 (embeddings are optional)
        return []
    
    def find_cross_format_relationships(
        self,
        structured_asset_id: str,
        unstructured_asset_id: str
    ) -> Optional[AssetRelationship]:
        """Find relationships between structured and unstructured data."""
        # Simplified for v0.1.0 - would use entity extraction
        return None
    
    def _discover_recursive(
        self,
        asset_id: str,
        graph: RelationshipGraph,
        visited: set,
        current_depth: int,
        max_depth: int,
        relationship_types: Optional[List[str]],
        min_strength: float
    ):
        """Recursively discover relationships."""
        if current_depth >= max_depth:
            return
        
        # Get foreign key relationships (pre-computed)
        fk_relationships = self.structured_handler.get_foreign_keys(asset_id)
        
        for rel in fk_relationships:
            # Filter by type
            if relationship_types and rel.relationship_type not in relationship_types:
                continue
            
            # Filter by strength
            if rel.relationship_strength < min_strength:
                continue
            
            # Add target node if not visited
            if rel.target_asset_id not in visited:
                target_asset = self._get_asset(rel.target_asset_id)
                graph.nodes.append(GraphNode(
                    asset_id=rel.target_asset_id,
                    asset_name=target_asset['name'],
                    asset_type=target_asset['type'],
                    data_format=target_asset['format'],
                    depth=current_depth + 1
                ))
                visited.add(rel.target_asset_id)
            
            # Add edge
            graph.edges.append(GraphEdge(
                source_id=asset_id,
                target_id=rel.target_asset_id,
                relationship_type=rel.relationship_type,
                strength=rel.relationship_strength,
                description=rel.relationship_description
            ))
            
            # Recurse
            self._discover_recursive(
                asset_id=rel.target_asset_id,
                graph=graph,
                visited=visited,
                current_depth=current_depth + 1,
                max_depth=max_depth,
                relationship_types=relationship_types,
                min_strength=min_strength
            )
    
    def _get_asset(self, asset_id: str) -> dict:
        """Get asset metadata."""
        try:
            # Try structured
            asset = self.structured_handler.get_asset(asset_id)
            return {
                'name': asset.name,
                'type': 'table',
                'format': 'structured'
            }
        except:
            pass
        
        try:
            # Try unstructured
            asset = self.unstructured_handler.get_asset(asset_id)
            return {
                'name': asset.name,
                'type': asset.asset_type,
                'format': 'unstructured'
            }
        except:
            pass
        
        return {
            'name': asset_id,
            'type': 'unknown',
            'format': 'unknown'
        }
