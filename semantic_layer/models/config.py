"""Configuration model."""

from dataclasses import dataclass
from typing import Optional
import os


@dataclass
class SemanticLayerConfig:
    """Configuration for semantic layer."""
    # Trust gate
    trust_threshold: float = 0.85
    
    # Backend
    backend_type: str = "aws"  # aws, snowflake, databricks, mock
    
    # AWS-specific
    aws_region: str = "us-east-1"
    glue_catalog_id: Optional[str] = None
    datazone_domain_id: Optional[str] = None
    s3_bucket: Optional[str] = None
    
    # Quality assessment
    quality_rules_enabled: bool = True
    quality_cache_ttl: int = 0  # No caching in v0.1.0
    
    # Relationships
    relationship_cache_enabled: bool = False  # No caching in v0.1.0
    max_relationship_depth: int = 2
    min_relationship_strength: float = 0.7
    
    # Search
    max_search_results: int = 50
    enable_vector_search: bool = False  # Optional in v0.1.0
    
    # Metadata extraction
    extract_entities: bool = True
    extract_topics: bool = True
    generate_summaries: bool = True
    embedding_model: str = "amazon.titan-embed-text-v2:0"
    
    @classmethod
    def from_env(cls) -> 'SemanticLayerConfig':
        """Load configuration from environment variables."""
        return cls(
            trust_threshold=float(os.getenv("TRUST_THRESHOLD", "0.85")),
            backend_type=os.getenv("BACKEND_TYPE", "aws"),
            aws_region=os.getenv("AWS_REGION", "us-east-1"),
            glue_catalog_id=os.getenv("GLUE_CATALOG_ID"),
            datazone_domain_id=os.getenv("DATAZONE_DOMAIN_ID"),
            s3_bucket=os.getenv("S3_BUCKET"),
            enable_vector_search=os.getenv("ENABLE_VECTOR_SEARCH", "false").lower() == "true"
        )
