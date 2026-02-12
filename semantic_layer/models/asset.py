"""Asset data models."""

from dataclasses import dataclass, field
from typing import List, Dict, Optional
from datetime import datetime


@dataclass
class MetricDefinition:
    """Definition of a business metric."""
    name: str
    expression: str  # SQL expression (e.g., "SUM(amount)")
    aggregation: str  # SUM, AVG, COUNT, MIN, MAX
    description: str
    business_owner: Optional[str] = None
    tags: List[str] = field(default_factory=list)


@dataclass
class DimensionHierarchy:
    """Hierarchical dimension for drill-down."""
    name: str
    levels: List[str]  # e.g., ["country", "state", "city"]
    description: Optional[str] = None


@dataclass
class ColumnMetadata:
    """Metadata for a table column."""
    name: str
    data_type: str
    is_nullable: bool = True
    is_primary_key: bool = False
    is_foreign_key: bool = False
    description: Optional[str] = None
    glossary_term: Optional[str] = None
    
    # Enhanced metadata (inspired by Databricks & Google)
    column_type: Optional[str] = None  # "fact", "dimension", "metric"
    aggregation_method: Optional[str] = None  # "SUM", "AVG", "COUNT"
    is_measure: bool = False  # Can be aggregated?
    hierarchy: Optional[DimensionHierarchy] = None
    
    # AI-specific metadata (inspired by Databricks)
    llm_instructions: Optional[str] = None  # How AI should use this column
    verified_queries: List[str] = field(default_factory=list)  # Example queries
    display_format: Optional[str] = None  # e.g., "$#,##0.00"
    discovery_tags: List[str] = field(default_factory=list)  # Search tags


@dataclass
class ExtractedEntity:
    """Entity extracted from unstructured content."""
    entity_type: str  # person, organization, location, date, product
    value: str
    confidence: float
    source_location: Optional[str] = None


@dataclass
class ContentMetadata:
    """Metadata extracted from unstructured content."""
    mime_type: str
    size_bytes: int
    language: Optional[str] = None
    encoding: Optional[str] = None
    
    # Document-specific
    page_count: Optional[int] = None
    word_count: Optional[int] = None
    
    # Extracted information
    extracted_entities: List[ExtractedEntity] = field(default_factory=list)
    topics: List[str] = field(default_factory=list)
    summary: Optional[str] = None
    
    # Embeddings
    embedding_model: Optional[str] = None
    embedding_dimensions: Optional[int] = None
    has_embeddings: bool = False


@dataclass
class StructuredAsset:
    """Represents a structured data asset (table, view)."""
    id: str
    name: str
    description: str
    database: str
    schema_name: Optional[str]
    columns: List[ColumnMetadata]
    glossary_terms: List[str]
    owner: str
    tags: Dict[str, str]
    created_at: str
    updated_at: str
    
    # Enhanced metadata (inspired by Databricks & Snowflake)
    metrics: List[MetricDefinition] = field(default_factory=list)
    llm_instructions: Optional[str] = None  # How AI agents should use this asset
    verified_queries: List[str] = field(default_factory=list)  # Example queries that work
    discovery_tags: List[str] = field(default_factory=list)  # Tags for search


@dataclass
class UnstructuredAsset:
    """Represents an unstructured data asset (document, image, video)."""
    id: str
    name: str
    description: str
    asset_type: str  # document, image, video
    storage_location: str  # S3 URI, file path, etc.
    content_metadata: ContentMetadata
    glossary_terms: List[str]
    owner: str
    tags: Dict[str, str]
    created_at: str
    updated_at: str


@dataclass
class SemanticAsset:
    """Unified asset model for structured and unstructured data."""
    id: str
    name: str
    description: str
    asset_type: str  # table, view, document, image, video
    data_format: str  # structured, unstructured
    owner: str
    glossary_terms: List[str] = field(default_factory=list)
    tags: Dict[str, str] = field(default_factory=dict)
    created_at: str = ""
    updated_at: str = ""
    
    # For structured data
    database: Optional[str] = None
    schema_name: Optional[str] = None
    columns: List[ColumnMetadata] = field(default_factory=list)
    metrics: List[MetricDefinition] = field(default_factory=list)
    
    # For unstructured data
    storage_location: Optional[str] = None
    content_metadata: Optional[ContentMetadata] = None
    
    # AI-specific metadata (inspired by Databricks)
    llm_instructions: Optional[str] = None
    verified_queries: List[str] = field(default_factory=list)
    discovery_tags: List[str] = field(default_factory=list)
    
    # Relationships
    relationships: List['AssetRelationship'] = field(default_factory=list)
    
    # Governance
    governance_metadata: Optional['GovernanceMetadata'] = None
    
    def to_dict(self) -> Dict:
        """Convert to dictionary for JSON serialization."""
        result = {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "asset_type": self.asset_type,
            "data_format": self.data_format,
            "owner": self.owner,
            "glossary_terms": self.glossary_terms,
            "tags": self.tags,
            "created_at": self.created_at,
            "updated_at": self.updated_at
        }
        
        if self.data_format == "structured":
            result["database"] = self.database
            result["schema_name"] = self.schema_name
            result["columns"] = [
                {
                    "name": c.name,
                    "data_type": c.data_type,
                    "is_nullable": c.is_nullable,
                    "is_primary_key": c.is_primary_key,
                    "is_foreign_key": c.is_foreign_key,
                    "description": c.description,
                    "glossary_term": c.glossary_term
                }
                for c in self.columns
            ]
        
        if self.data_format == "unstructured":
            result["storage_location"] = self.storage_location
            if self.content_metadata:
                result["content_metadata"] = {
                    "mime_type": self.content_metadata.mime_type,
                    "size_bytes": self.content_metadata.size_bytes,
                    "language": self.content_metadata.language,
                    "encoding": self.content_metadata.encoding,
                    "page_count": self.content_metadata.page_count,
                    "word_count": self.content_metadata.word_count,
                    "extracted_entities": [
                        {
                            "entity_type": e.entity_type,
                            "value": e.value,
                            "confidence": e.confidence,
                            "source_location": e.source_location
                        }
                        for e in self.content_metadata.extracted_entities
                    ],
                    "topics": self.content_metadata.topics,
                    "summary": self.content_metadata.summary,
                    "embedding_model": self.content_metadata.embedding_model,
                    "embedding_dimensions": self.content_metadata.embedding_dimensions,
                    "has_embeddings": self.content_metadata.has_embeddings
                }
        
        if self.relationships:
            result["relationships"] = [r.to_dict() for r in self.relationships]
        
        if self.governance_metadata:
            result["governance_metadata"] = self.governance_metadata.to_dict()
        
        return result
    
    @classmethod
    def from_structured(cls, asset: StructuredAsset) -> 'SemanticAsset':
        """Create SemanticAsset from StructuredAsset."""
        return cls(
            id=asset.id,
            name=asset.name,
            description=asset.description,
            asset_type="table",
            data_format="structured",
            owner=asset.owner,
            glossary_terms=asset.glossary_terms,
            tags=asset.tags,
            created_at=asset.created_at,
            updated_at=asset.updated_at,
            database=asset.database,
            schema_name=asset.schema_name,
            columns=asset.columns
        )
    
    @classmethod
    def from_unstructured(cls, asset: UnstructuredAsset) -> 'SemanticAsset':
        """Create SemanticAsset from UnstructuredAsset."""
        return cls(
            id=asset.id,
            name=asset.name,
            description=asset.description,
            asset_type=asset.asset_type,
            data_format="unstructured",
            owner=asset.owner,
            glossary_terms=asset.glossary_terms,
            tags=asset.tags,
            created_at=asset.created_at,
            updated_at=asset.updated_at,
            storage_location=asset.storage_location,
            content_metadata=asset.content_metadata
        )
