"""Backend abstraction interfaces."""

from abc import ABC, abstractmethod
from typing import List, Dict, Optional
from semantic_layer.models.asset import StructuredAsset, UnstructuredAsset, ContentMetadata
from semantic_layer.models.governance import QualityRuleResult
from semantic_layer.models.relationship import AssetRelationship, RelationshipGraph


class IStructuredDataHandler(ABC):
    """Interface for structured data operations."""
    
    @abstractmethod
    def search_assets(
        self,
        search_query: Optional[str] = None,
        glossary_terms: Optional[List[str]] = None,
        asset_types: Optional[List[str]] = None,
        max_results: int = 50
    ) -> List[StructuredAsset]:
        """Search for structured assets by business terms."""
        pass
    
    @abstractmethod
    def get_asset(self, asset_id: str) -> StructuredAsset:
        """Get a specific asset by ID."""
        pass
    
    @abstractmethod
    def evaluate_quality_rules(self, asset_id: str) -> List[QualityRuleResult]:
        """Evaluate quality rules for an asset."""
        pass
    
    @abstractmethod
    def get_query_template(
        self,
        asset_id: str,
        columns: Optional[List[str]] = None,
        filters: Optional[List[Dict]] = None
    ) -> Dict:
        """Generate SQL query template for an asset."""
        pass
    
    @abstractmethod
    def get_foreign_keys(self, asset_id: str) -> List[AssetRelationship]:
        """Get foreign key relationships for an asset."""
        pass


class IUnstructuredDataHandler(ABC):
    """Interface for unstructured data operations."""
    
    @abstractmethod
    def search_assets(
        self,
        search_query: Optional[str] = None,
        asset_types: Optional[List[str]] = None,
        max_results: int = 50
    ) -> List[UnstructuredAsset]:
        """Search for unstructured assets."""
        pass
    
    @abstractmethod
    def get_asset(self, asset_id: str) -> UnstructuredAsset:
        """Get a specific unstructured asset."""
        pass
    
    @abstractmethod
    def extract_metadata(
        self,
        asset_id: str,
        extract_entities: bool = True,
        extract_topics: bool = True,
        generate_summary: bool = True
    ) -> ContentMetadata:
        """Extract metadata from unstructured content."""
        pass
    
    @abstractmethod
    def evaluate_quality(self, asset_id: str) -> List[QualityRuleResult]:
        """Evaluate quality for unstructured data."""
        pass
    
    @abstractmethod
    def generate_embeddings(
        self,
        asset_id: str,
        model: str = "amazon.titan-embed-text-v2:0"
    ) -> Optional[List[float]]:
        """Generate vector embeddings for semantic search."""
        pass


class IRelationshipHandler(ABC):
    """Interface for relationship discovery."""
    
    @abstractmethod
    def discover_relationships(
        self,
        asset_id: str,
        relationship_types: Optional[List[str]] = None,
        max_depth: int = 1,
        min_strength: float = 0.7
    ) -> RelationshipGraph:
        """Discover relationships for an asset."""
        pass
    
    @abstractmethod
    def find_semantic_relationships(
        self,
        asset_id: str,
        min_similarity: float = 0.7,
        max_results: int = 10
    ) -> List[AssetRelationship]:
        """Find semantically similar assets using embeddings."""
        pass
    
    @abstractmethod
    def find_cross_format_relationships(
        self,
        structured_asset_id: str,
        unstructured_asset_id: str
    ) -> Optional[AssetRelationship]:
        """Find relationships between structured and unstructured data."""
        pass
