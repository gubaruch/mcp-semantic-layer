# MCP Semantic Layer Extension - Design Document

**Version**: 0.1.0  
**Status**: Design Phase  
**Last Updated**: 2026-02-10

## Table of Contents

1. [Overview](#overview)
2. [Architecture](#architecture)
3. [Component Design](#component-design)
4. [Data Models](#data-models)
5. [API Specifications](#api-specifications)
6. [Implementation Details](#implementation-details)
7. [Testing Strategy](#testing-strategy)
8. [Deployment](#deployment)

---

## 1. Overview

### 1.1 Purpose

This design document specifies the technical implementation of the MCP Semantic Layer Extension (ext-semantic), a formal protocol extension that standardizes semantic layer capabilities for AI agents.

### 1.2 Design Goals

- **Abstraction**: Backend-agnostic interface supporting multiple data catalogs
- **Modularity**: Pluggable components for structured/unstructured data handlers
- **Performance**: Sub-second validation, 2-second discovery for <1,000 assets
- **Extensibility**: Plugin architecture for custom metadata extractors
- **Simplicity**: Minimal dependencies, clear separation of concerns

### 1.3 Key Design Decisions

| Decision | Choice | Rationale |
|----------|--------|-----------|
| Backend Architecture | Abstract interface + AWS reference | Enables multi-cloud, AWS proves concept |
| Query Execution | Templates only, never execute | Security, separation of concerns |
| Relationship Discovery | Hybrid (pre-compute FK, lazy semantic) | Balance performance and flexibility |
| Quality Calculation | Simple average, fresh computation | Predictable, no cache complexity |
| Metadata Extraction | Synchronous during discovery | Simpler flow, acceptable for v0.1.0 |
| Unstructured Support | Documents only (PDF/TXT/DOCX/MD) | Focused scope, images/video in v0.2.0 |
| Vector Embeddings | Optional | Works without embeddings |

### 1.4 Architecture Principles

1. **Interface Segregation**: Separate interfaces for structured, unstructured, relationships
2. **Dependency Inversion**: Core logic depends on abstractions, not implementations
3. **Single Responsibility**: Each component has one clear purpose
4. **Open/Closed**: Open for extension (plugins), closed for modification
5. **Fail-Safe Defaults**: Graceful degradation when optional features unavailable

---

## 2. Architecture

### 2.1 High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        MCP Client (Claude, etc.)                │
└────────────────────────────┬────────────────────────────────────┘
                             │ MCP Protocol
                             │
┌────────────────────────────▼────────────────────────────────────┐
│                     MCP Server (FastMCP)                        │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │              Semantic Layer Extension                    │  │
│  │                                                          │  │
│  │  ┌────────────┐  ┌────────────┐  ┌────────────┐       │  │
│  │  │  Discovery │  │ Validation │  │   Query    │       │  │
│  │  │   Tools    │  │   Tools    │  │  Template  │       │  │
│  │  └─────┬──────┘  └─────┬──────┘  └─────┬──────┘       │  │
│  │        │               │               │               │  │
│  │        └───────────────┼───────────────┘               │  │
│  │                        │                               │  │
│  │  ┌─────────────────────▼──────────────────────────┐   │  │
│  │  │         Semantic Layer Core                    │   │  │
│  │  │                                                 │   │  │
│  │  │  • Asset Discovery Engine                      │   │  │
│  │  │  • Quality Assessment Framework                │   │  │
│  │  │  • Trust Gate Enforcer                         │   │  │
│  │  │  • Relationship Discovery Engine               │   │  │
│  │  │  • Unified Search Coordinator                  │   │  │
│  │  └─────────────────────┬──────────────────────────┘   │  │
│  │                        │                               │  │
│  └────────────────────────┼───────────────────────────────┘  │
└───────────────────────────┼──────────────────────────────────┘
                            │
┌───────────────────────────┴──────────────────────────────┐
│              Backend Abstraction Layer                   │
│                                                           │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  │
│  │  Structured  │  │ Unstructured │  │ Relationship │  │
│  │   Handler    │  │   Handler    │  │   Handler    │  │
│  │  Interface   │  │  Interface   │  │  Interface   │  │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘  │
│         │                  │                  │          │
└─────────┼──────────────────┼──────────────────┼──────────┘
          │                  │                  │
          │                  │                  │
┌─────────▼──────────────────▼──────────────────▼──────────┐
│           AWS Reference Implementation                    │
│                                                           │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  │
│  │  AWS Glue    │  │  S3 + AI     │  │  Glue + NLP  │  │
│  │  DataZone    │  │  Services    │  │  Embeddings  │  │
│  │  Handler     │  │  Handler     │  │  Handler     │  │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘  │
│         │                  │                  │          │
└─────────┼──────────────────┼──────────────────┼──────────┘
          │                  │                  │
          ▼                  ▼                  ▼
    ┌──────────┐      ┌──────────┐      ┌──────────┐
    │   Glue   │      │    S3    │      │  Bedrock │
    │ DataZone │      │ Textract │      │ Comprehend│
    └──────────┘      │Comprehend│      └──────────┘
                      └──────────┘
```

### 2.2 Component Layers

#### Layer 1: MCP Server Layer
- **Responsibility**: MCP protocol handling, tool registration, capability declaration
- **Technology**: FastMCP framework
- **Key Classes**: `SemanticMCPServer`, `ToolRegistry`

#### Layer 2: Semantic Layer Core
- **Responsibility**: Business logic, orchestration, protocol implementation
- **Technology**: Pure Python, no framework dependencies
- **Key Classes**: `AssetDiscoveryEngine`, `QualityAssessmentFramework`, `TrustGateEnforcer`, `RelationshipDiscoveryEngine`, `UnifiedSearchCoordinator`

#### Layer 3: Backend Abstraction Layer
- **Responsibility**: Define interfaces for backend operations
- **Technology**: Python abstract base classes (ABC)
- **Key Interfaces**: `IStructuredDataHandler`, `IUnstructuredDataHandler`, `IRelationshipHandler`

#### Layer 4: Implementation Layer
- **Responsibility**: Concrete implementations for specific backends
- **Technology**: AWS SDK (boto3), cloud-specific APIs
- **Key Classes**: `GlueStructuredHandler`, `S3UnstructuredHandler`, `BedrockEmbeddingHandler`

### 2.3 Data Flow

#### Discovery Flow
```
User Query → semantic/discover
    ↓
AssetDiscoveryEngine.discover()
    ↓
Backend.search_assets() [Glue/DataZone]
    ↓
QualityAssessmentFramework.assess_quality()
    ↓
Format response with _meta.semantic
    ↓
Return to client
```

#### Validation Flow
```
Asset ID → semantic/validate
    ↓
Backend.get_asset_metadata()
    ↓
QualityAssessmentFramework.evaluate_rules()
    ↓
TrustGateEnforcer.check_threshold()
    ↓
Return allowed/blocked + corrective action
```

#### Query Template Flow
```
Asset ID → semantic/query_template
    ↓
TrustGateEnforcer.validate() [implicit]
    ↓
Backend.get_query_template()
    ↓
If include_related:
    RelationshipDiscoveryEngine.discover()
    ↓
    Build multi-asset query plan
    ↓
Return template + execution notes
```

---

## 3. Component Design

### 3.1 Backend Abstraction Layer

#### 3.1.1 IStructuredDataHandler

```python
from abc import ABC, abstractmethod
from typing import List, Dict, Optional
from dataclasses import dataclass

@dataclass
class StructuredAsset:
    """Represents a structured data asset (table, view)."""
    id: str
    name: str
    description: str
    database: str
    schema_name: Optional[str]
    columns: List['ColumnMetadata']
    glossary_terms: List[str]
    owner: str
    tags: Dict[str, str]
    created_at: str
    updated_at: str

@dataclass
class ColumnMetadata:
    """Metadata for a table column."""
    name: str
    data_type: str
    is_nullable: bool
    is_primary_key: bool
    is_foreign_key: bool
    description: Optional[str]
    glossary_term: Optional[str]

@dataclass
class QualityRuleResult:
    """Result of a quality rule evaluation."""
    rule_name: str
    rule_type: str  # completeness, uniqueness, validity, consistency
    passed: bool
    score: float  # 0.0 to 1.0
    severity: str  # ERROR, WARNING, INFO
    message: str
    affected_records: Optional[int]
    affected_percentage: Optional[float]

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
    def evaluate_quality_rules(
        self,
        asset_id: str
    ) -> List[QualityRuleResult]:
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
    def get_foreign_keys(
        self,
        asset_id: str
    ) -> List['ForeignKeyRelationship']:
        """Get foreign key relationships for an asset."""
        pass
```

#### 3.1.2 IUnstructuredDataHandler

```python
@dataclass
class UnstructuredAsset:
    """Represents an unstructured data asset (document, image, video)."""
    id: str
    name: str
    description: str
    asset_type: str  # document, image, video
    storage_location: str  # S3 URI, file path, etc.
    content_metadata: 'ContentMetadata'
    glossary_terms: List[str]
    owner: str
    tags: Dict[str, str]
    created_at: str
    updated_at: str

@dataclass
class ContentMetadata:
    """Metadata extracted from unstructured content."""
    mime_type: str
    size_bytes: int
    language: Optional[str]
    encoding: Optional[str]
    
    # Document-specific
    page_count: Optional[int]
    word_count: Optional[int]
    
    # Extracted information
    extracted_entities: List['ExtractedEntity']
    topics: List[str]
    summary: Optional[str]
    
    # Embeddings
    embedding_model: Optional[str]
    embedding_dimensions: Optional[int]
    has_embeddings: bool

@dataclass
class ExtractedEntity:
    """Entity extracted from unstructured content."""
    entity_type: str  # person, organization, location, date, product
    value: str
    confidence: float
    source_location: Optional[str]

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
    def evaluate_quality(
        self,
        asset_id: str
    ) -> List[QualityRuleResult]:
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
```

#### 3.1.3 IRelationshipHandler

```python
@dataclass
class AssetRelationship:
    """Relationship between two assets."""
    relationship_type: str  # foreign_key, references, derived_from, contains, related_to
    source_asset_id: str
    target_asset_id: str
    target_asset_name: str
    
    # For structured relationships
    source_columns: Optional[List[str]]
    target_columns: Optional[List[str]]
    
    # For semantic relationships
    relationship_strength: float  # 0.0 to 1.0
    relationship_description: Optional[str]
    
    is_bidirectional: bool

@dataclass
class RelationshipGraph:
    """Graph of asset relationships."""
    nodes: List['GraphNode']
    edges: List['GraphEdge']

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
    description: Optional[str]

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
```

### 3.2 Semantic Layer Core

#### 3.2.1 AssetDiscoveryEngine

```python
class AssetDiscoveryEngine:
    """Orchestrates asset discovery across structured and unstructured data."""
    
    def __init__(
        self,
        structured_handler: IStructuredDataHandler,
        unstructured_handler: IUnstructuredDataHandler,
        quality_framework: 'QualityAssessmentFramework'
    ):
        self.structured_handler = structured_handler
        self.unstructured_handler = unstructured_handler
        self.quality_framework = quality_framework
    
    def discover(
        self,
        search_query: Optional[str] = None,
        glossary_terms: Optional[List[str]] = None,
        min_quality_score: Optional[float] = None,
        asset_types: Optional[List[str]] = None,
        data_formats: Optional[List[str]] = None
    ) -> Dict:
        """
        Discover assets across all data types.
        
        Returns:
            {
                "assets": List[SemanticAsset],
                "total_count": int,
                "_meta": {
                    "semantic": {
                        "search_context": {...}
                    }
                }
            }
        """
        assets = []
        
        # Search structured data
        if not data_formats or "structured" in data_formats:
            structured_assets = self.structured_handler.search_assets(
                search_query=search_query,
                glossary_terms=glossary_terms,
                asset_types=asset_types
            )
            assets.extend(self._convert_to_semantic_assets(structured_assets))
        
        # Search unstructured data
        if not data_formats or "unstructured" in data_formats:
            unstructured_assets = self.unstructured_handler.search_assets(
                search_query=search_query,
                asset_types=asset_types
            )
            assets.extend(self._convert_to_semantic_assets(unstructured_assets))
        
        # Assess quality for all assets
        for asset in assets:
            quality = self.quality_framework.assess_quality(asset)
            asset.governance_metadata = quality
        
        # Filter by quality score
        if min_quality_score:
            assets = [a for a in assets if a.governance_metadata.quality_score >= min_quality_score]
        
        return {
            "assets": [a.to_dict() for a in assets],
            "total_count": len(assets),
            "_meta": {
                "semantic": {
                    "search_context": {
                        "query": search_query,
                        "matched_terms": self._extract_terms(search_query),
                        "suggestions": []
                    }
                }
            }
        }
    
    def _convert_to_semantic_assets(self, assets: List) -> List['SemanticAsset']:
        """Convert backend-specific assets to unified SemanticAsset format."""
        # Implementation details...
        pass
    
    def _extract_terms(self, query: Optional[str]) -> List[str]:
        """Extract business terms from search query."""
        # Implementation details...
        pass
```

#### 3.2.2 QualityAssessmentFramework

```python
class QualityAssessmentFramework:
    """Evaluates data quality and calculates quality scores."""
    
    def __init__(
        self,
        structured_handler: IStructuredDataHandler,
        unstructured_handler: IUnstructuredDataHandler
    ):
        self.structured_handler = structured_handler
        self.unstructured_handler = unstructured_handler
    
    def assess_quality(self, asset: 'SemanticAsset') -> 'GovernanceMetadata':
        """
        Assess quality for any asset type.
        
        Returns GovernanceMetadata with:
        - quality_score (0.0 to 1.0)
        - trust_gate_passed (bool)
        - failed_rules (List[QualityRule])
        """
        if asset.data_format == "structured":
            return self._assess_structured_quality(asset)
        elif asset.data_format == "unstructured":
            return self._assess_unstructured_quality(asset)
        else:
            raise ValueError(f"Unsupported data format: {asset.data_format}")
    
    def _assess_structured_quality(self, asset: 'SemanticAsset') -> 'GovernanceMetadata':
        """Assess quality for structured data using Glue DQ rules."""
        rule_results = self.structured_handler.evaluate_quality_rules(asset.id)
        
        # Calculate overall score (simple average)
        total_score = sum(r.score for r in rule_results)
        quality_score = total_score / len(rule_results) if rule_results else 0.0
        
        # Identify failed rules
        failed_rules = [r for r in rule_results if not r.passed]
        
        return GovernanceMetadata(
            quality_score=quality_score,
            quality_threshold=0.85,  # From config
            trust_gate_passed=quality_score >= 0.85,
            access_level="GRANTED",  # Simplified for v0.1.0
            rules_evaluated=len(rule_results),
            rules_passed=len(rule_results) - len(failed_rules),
            failed_rules=failed_rules,
            last_quality_check=datetime.now().isoformat()
        )
    
    def _assess_unstructured_quality(self, asset: 'SemanticAsset') -> 'GovernanceMetadata':
        """Assess quality for unstructured data (basic validation)."""
        rule_results = self.unstructured_handler.evaluate_quality(asset.id)
        
        # Calculate overall score (simple average)
        total_score = sum(r.score for r in rule_results)
        quality_score = total_score / len(rule_results) if rule_results else 0.0
        
        failed_rules = [r for r in rule_results if not r.passed]
        
        return GovernanceMetadata(
            quality_score=quality_score,
            quality_threshold=0.85,
            trust_gate_passed=quality_score >= 0.85,
            access_level="GRANTED",
            rules_evaluated=len(rule_results),
            rules_passed=len(rule_results) - len(failed_rules),
            failed_rules=failed_rules,
            last_quality_check=datetime.now().isoformat(),
            quality_dimensions={
                "content_completeness": rule_results[0].score if len(rule_results) > 0 else 0.0,
                "format_validity": rule_results[1].score if len(rule_results) > 1 else 0.0,
                "size_validity": rule_results[2].score if len(rule_results) > 2 else 0.0,
                "metadata_presence": rule_results[3].score if len(rule_results) > 3 else 0.0
            }
        )
```

#### 3.2.3 TrustGateEnforcer

```python
class TrustGateEnforcer:
    """Enforces trust gate policies."""
    
    def __init__(
        self,
        quality_framework: QualityAssessmentFramework,
        trust_threshold: float = 0.85
    ):
        self.quality_framework = quality_framework
        self.trust_threshold = trust_threshold
    
    def validate(
        self,
        asset: 'SemanticAsset',
        operation: str = "read"
    ) -> Dict:
        """
        Validate if operation is allowed on asset.
        
        Returns:
            {
                "allowed": bool,
                "governance": GovernanceMetadata,
                "corrective_action": Optional[str]
            }
        """
        # Assess quality
        governance = self.quality_framework.assess_quality(asset)
        
        # Check threshold
        allowed = governance.quality_score >= self.trust_threshold
        
        # Generate corrective action if blocked
        corrective_action = None
        if not allowed:
            corrective_action = self._generate_corrective_action(asset, governance)
        
        return {
            "allowed": allowed,
            "governance": governance.to_dict(),
            "corrective_action": corrective_action
        }
    
    def _generate_corrective_action(
        self,
        asset: 'SemanticAsset',
        governance: 'GovernanceMetadata'
    ) -> str:
        """Generate corrective action message."""
        failed_rules_summary = ", ".join([r.rule_name for r in governance.failed_rules[:3]])
        
        return (
            f"Data quality score ({governance.quality_score:.2f}) is below threshold "
            f"({self.trust_threshold:.2f}). Failed rules: {failed_rules_summary}. "
            f"Contact data owner '{asset.owner}' to remediate quality issues."
        )
```



#### 3.2.4 RelationshipDiscoveryEngine

```python
class RelationshipDiscoveryEngine:
    """Discovers relationships between assets."""
    
    def __init__(
        self,
        relationship_handler: IRelationshipHandler,
        structured_handler: IStructuredDataHandler,
        unstructured_handler: IUnstructuredDataHandler
    ):
        self.relationship_handler = relationship_handler
        self.structured_handler = structured_handler
        self.unstructured_handler = unstructured_handler
    
    def discover(
        self,
        asset_id: str,
        relationship_types: Optional[List[str]] = None,
        max_depth: int = 1,
        min_strength: float = 0.7
    ) -> RelationshipGraph:
        """
        Discover relationships for an asset.
        
        Uses hybrid approach:
        - Foreign keys: Pre-computed from catalog
        - Semantic relationships: Lazy computed on-demand
        """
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
    
    def _is_bidirectional(self, edge: GraphEdge, graph: RelationshipGraph) -> bool:
        """Check if relationship is bidirectional."""
        # Look for reverse edge
        for e in graph.edges:
            if e.source_id == edge.target_id and e.target_id == edge.source_id:
                return True
        return False
```

#### 3.2.5 UnifiedSearchCoordinator

```python
class UnifiedSearchCoordinator:
    """Coordinates unified search across all data types."""
    
    def __init__(
        self,
        discovery_engine: AssetDiscoveryEngine,
        relationship_engine: RelationshipDiscoveryEngine
    ):
        self.discovery_engine = discovery_engine
        self.relationship_engine = relationship_engine
    
    def search(
        self,
        query: str,
        search_types: Optional[List[str]] = None,
        asset_types: Optional[List[str]] = None,
        glossary_terms: Optional[List[str]] = None,
        min_quality_score: Optional[float] = None,
        max_results: int = 50,
        include_relationships: bool = False
    ) -> Dict:
        """
        Unified search across structured and unstructured data.
        
        Returns:
            {
                "results": List[UnifiedSearchResult],
                "total_count": int,
                "_meta": {
                    "semantic": {
                        "search_strategy": str,
                        "query_understanding": {...}
                    }
                }
            }
        """
        # Determine search strategy
        strategy = self._determine_strategy(query, search_types)
        
        # Extract entities from query
        entities = self._extract_entities(query)
        
        # Discover assets
        discovery_result = self.discovery_engine.discover(
            search_query=query,
            glossary_terms=glossary_terms,
            min_quality_score=min_quality_score,
            asset_types=asset_types,
            data_formats=search_types
        )
        
        # Calculate relevance scores
        results = []
        for asset in discovery_result["assets"]:
            relevance = self._calculate_relevance(asset, query, entities)
            match_type = self._determine_match_type(asset, query, entities)
            
            result = {
                "asset": asset,
                "relevance_score": relevance,
                "match_type": match_type,
                "matched_content": self._extract_matched_content(asset, query),
                "highlighted_terms": self._highlight_terms(asset, query)
            }
            
            # Include relationships if requested
            if include_relationships:
                relationships = self.relationship_engine.find_related_assets(
                    asset["id"],
                    relationship_type="related_to",
                    max_results=3
                )
                result["related_assets"] = [
                    {
                        "asset_id": r.target_asset_id,
                        "asset_name": r.target_asset_name,
                        "relationship_type": r.relationship_type,
                        "relevance_to_query": r.relationship_strength
                    }
                    for r in relationships
                ]
            
            results.append(result)
        
        # Sort by relevance
        results.sort(key=lambda x: x["relevance_score"], reverse=True)
        results = results[:max_results]
        
        return {
            "results": results,
            "total_count": len(results),
            "_meta": {
                "semantic": {
                    "search_strategy": strategy,
                    "query_understanding": {
                        "detected_entities": entities,
                        "detected_intent": self._detect_intent(query),
                        "suggested_refinements": self._suggest_refinements(query, results)
                    }
                }
            }
        }
    
    def _determine_strategy(self, query: str, search_types: Optional[List[str]]) -> str:
        """Determine search strategy based on query and types."""
        if not search_types or len(search_types) > 1:
            return "hybrid"
        elif "structured" in search_types:
            return "structured_only"
        else:
            return "unstructured_only"
    
    def _extract_entities(self, query: str) -> List[str]:
        """Extract entities from query (simplified for v0.1.0)."""
        # Basic keyword extraction
        # In production, use NLP service
        return query.lower().split()
    
    def _calculate_relevance(self, asset: Dict, query: str, entities: List[str]) -> float:
        """Calculate relevance score for asset."""
        score = 0.0
        
        # Name match
        if any(e in asset["name"].lower() for e in entities):
            score += 0.4
        
        # Description match
        if any(e in asset.get("description", "").lower() for e in entities):
            score += 0.3
        
        # Glossary term match
        glossary_terms = [t.lower() for t in asset.get("glossary_terms", [])]
        if any(e in glossary_terms for e in entities):
            score += 0.3
        
        return min(score, 1.0)
    
    def _determine_match_type(self, asset: Dict, query: str, entities: List[str]) -> str:
        """Determine how the asset matched the query."""
        if asset["name"].lower() == query.lower():
            return "exact"
        elif any(e in asset["name"].lower() for e in entities):
            return "keyword"
        else:
            return "semantic"
    
    def _extract_matched_content(self, asset: Dict, query: str) -> Optional[str]:
        """Extract snippet of matched content."""
        # For structured data, return description
        if asset.get("data_format") == "structured":
            return asset.get("description", "")[:200]
        
        # For unstructured data, return summary
        content_metadata = asset.get("content_metadata", {})
        return content_metadata.get("summary", "")[:200]
    
    def _highlight_terms(self, asset: Dict, query: str) -> List[str]:
        """Extract highlighted terms from asset."""
        entities = self._extract_entities(query)
        highlighted = []
        
        for entity in entities:
            if entity in asset["name"].lower():
                highlighted.append(entity)
            elif entity in asset.get("description", "").lower():
                highlighted.append(entity)
        
        return highlighted
    
    def _detect_intent(self, query: str) -> str:
        """Detect user intent from query."""
        query_lower = query.lower()
        
        if any(word in query_lower for word in ["find", "search", "show", "list"]):
            return "find_data"
        elif any(word in query_lower for word in ["related", "connected", "linked"]):
            return "find_relationships"
        elif any(word in query_lower for word in ["quality", "trust", "reliable"]):
            return "assess_quality"
        else:
            return "general_search"
    
    def _suggest_refinements(self, query: str, results: List[Dict]) -> List[str]:
        """Suggest query refinements based on results."""
        suggestions = []
        
        # If few results, suggest broader search
        if len(results) < 3:
            suggestions.append("Try broader search terms")
        
        # If many results, suggest filters
        if len(results) > 20:
            suggestions.append("Filter by asset type or quality score")
        
        # Suggest glossary terms from results
        glossary_terms = set()
        for result in results[:5]:
            glossary_terms.update(result["asset"].get("glossary_terms", []))
        
        if glossary_terms:
            suggestions.append(f"Try glossary terms: {', '.join(list(glossary_terms)[:3])}")
        
        return suggestions
```

### 3.3 MCP Server Layer

#### 3.3.1 SemanticMCPServer

```python
from mcp.server.fastmcp import FastMCP
from typing import Optional, List

class SemanticMCPServer:
    """MCP server with semantic layer extension."""
    
    def __init__(
        self,
        discovery_engine: AssetDiscoveryEngine,
        trust_gate: TrustGateEnforcer,
        relationship_engine: RelationshipDiscoveryEngine,
        search_coordinator: UnifiedSearchCoordinator,
        backend_handlers: Dict
    ):
        self.mcp = FastMCP("semantic-layer")
        self.discovery_engine = discovery_engine
        self.trust_gate = trust_gate
        self.relationship_engine = relationship_engine
        self.search_coordinator = search_coordinator
        self.backend_handlers = backend_handlers
        
        # Declare semantic capability
        self._declare_capability()
        
        # Register tools
        self._register_tools()
    
    def _declare_capability(self):
        """Declare semantic capability in MCP server."""
        self.mcp.capabilities["semantic"] = {
            "version": "0.1.0",
            "features": {
                "discovery": True,
                "trust_gate": True,
                "quality_metadata": True,
                "glossary": True,
                "relationships": True,
                "unified_search": True,
                "unstructured_data": True
            },
            "trust_threshold": 0.85,
            "supported_data_formats": ["structured", "unstructured"],
            "supported_asset_types": ["table", "view", "document"],
            "relationship_types": [
                "foreign_key", "references", "derived_from",
                "contains", "related_to"
            ],
            "search_capabilities": {
                "vector_search": False,  # Optional in v0.1.0
                "full_text_search": True,
                "hybrid_search": True,
                "graph_traversal": True
            }
        }
    
    def _register_tools(self):
        """Register semantic layer tools."""
        
        @self.mcp.tool(name="semantic/discover")
        def discover(
            search_query: Optional[str] = None,
            glossary_terms: Optional[List[str]] = None,
            min_quality_score: Optional[float] = None,
            asset_types: Optional[List[str]] = None
        ):
            """Discover assets by business terms."""
            return self.discovery_engine.discover(
                search_query=search_query,
                glossary_terms=glossary_terms,
                min_quality_score=min_quality_score,
                asset_types=asset_types
            )
        
        @self.mcp.tool(name="semantic/validate")
        def validate(
            asset_id: str,
            operation: str = "read"
        ):
            """Validate access and quality before querying."""
            # Get asset
            asset = self._get_asset(asset_id)
            
            # Validate
            return self.trust_gate.validate(asset, operation)
        
        @self.mcp.tool(name="semantic/get_metadata")
        def get_metadata(
            asset_id: str,
            include_lineage: bool = False,
            include_quality_history: bool = False
        ):
            """Get complete business metadata for an asset."""
            asset = self._get_asset(asset_id)
            governance = self.trust_gate.quality_framework.assess_quality(asset)
            
            result = {
                "asset": asset.to_dict(),
                "governance": governance.to_dict()
            }
            
            # Optional lineage (not implemented in v0.1.0)
            if include_lineage:
                result["lineage"] = None
            
            # Optional quality history (not implemented in v0.1.0)
            if include_quality_history:
                result["quality_history"] = []
            
            return result
        
        @self.mcp.tool(name="semantic/query_template")
        def query_template(
            asset_id: str,
            columns: Optional[List[str]] = None,
            filters: Optional[List[Dict]] = None,
            include_related: bool = False,
            relationship_depth: int = 1
        ):
            """Get query template with business context."""
            # Get asset
            asset = self._get_asset(asset_id)
            
            # Validate (implicit trust gate check)
            validation = self.trust_gate.validate(asset, "read")
            if not validation["allowed"]:
                raise Exception(f"Trust gate failed: {validation['corrective_action']}")
            
            # Get query template
            if asset.data_format == "structured":
                template = self.backend_handlers["structured"].get_query_template(
                    asset_id=asset_id,
                    columns=columns,
                    filters=filters
                )
            else:
                # For unstructured, return retrieval template
                template = {
                    "query_type": "retrieval",
                    "storage_location": asset.storage_location,
                    "mime_type": asset.content_metadata.mime_type
                }
            
            # Include related assets if requested
            joined_assets = []
            if include_related:
                relationships = self.relationship_engine.find_related_assets(
                    asset_id=asset_id,
                    relationship_type="foreign_key",
                    max_results=5
                )
                
                for rel in relationships:
                    joined_assets.append({
                        "asset_id": rel.target_asset_id,
                        "asset_name": rel.target_asset_name,
                        "relationship_type": rel.relationship_type,
                        "join_condition": self._build_join_condition(rel),
                        "semantic_similarity": rel.relationship_strength
                    })
            
            return {
                "template": {
                    **template,
                    "joined_assets": joined_assets
                },
                "asset": asset.to_dict(),
                "governance": validation["governance"],
                "execution_note": self._get_execution_note(asset)
            }
        
        @self.mcp.tool(name="semantic/discover_relationships")
        def discover_relationships(
            asset_id: str,
            relationship_types: Optional[List[str]] = None,
            max_depth: int = 1,
            min_strength: float = 0.7
        ):
            """Discover relationships between assets."""
            asset = self._get_asset(asset_id)
            
            graph = self.relationship_engine.discover(
                asset_id=asset_id,
                relationship_types=relationship_types,
                max_depth=max_depth,
                min_strength=min_strength
            )
            
            return {
                "source_asset": asset.to_dict(),
                "relationships": {
                    "nodes": [n.__dict__ for n in graph.nodes],
                    "edges": [e.__dict__ for e in graph.edges]
                },
                "_meta": {
                    "semantic": {
                        "graph_metadata": {
                            "total_nodes": len(graph.nodes),
                            "total_edges": len(graph.edges),
                            "max_depth_reached": max(n.depth for n in graph.nodes)
                        }
                    }
                }
            }
        
        @self.mcp.tool(name="semantic/search_unified")
        def search_unified(
            query: str,
            search_types: Optional[List[str]] = None,
            asset_types: Optional[List[str]] = None,
            glossary_terms: Optional[List[str]] = None,
            min_quality_score: Optional[float] = None,
            max_results: int = 50,
            include_relationships: bool = False
        ):
            """Unified search across structured and unstructured data."""
            return self.search_coordinator.search(
                query=query,
                search_types=search_types,
                asset_types=asset_types,
                glossary_terms=glossary_terms,
                min_quality_score=min_quality_score,
                max_results=max_results,
                include_relationships=include_relationships
            )
    
    def _get_asset(self, asset_id: str) -> 'SemanticAsset':
        """Get asset from backend handlers."""
        # Try structured first
        try:
            structured_asset = self.backend_handlers["structured"].get_asset(asset_id)
            return self._convert_to_semantic_asset(structured_asset)
        except:
            pass
        
        # Try unstructured
        try:
            unstructured_asset = self.backend_handlers["unstructured"].get_asset(asset_id)
            return self._convert_to_semantic_asset(unstructured_asset)
        except:
            pass
        
        raise ValueError(f"Asset not found: {asset_id}")
    
    def _convert_to_semantic_asset(self, asset) -> 'SemanticAsset':
        """Convert backend asset to SemanticAsset."""
        # Implementation details...
        pass
    
    def _build_join_condition(self, relationship: AssetRelationship) -> Optional[str]:
        """Build SQL join condition from relationship."""
        if relationship.relationship_type == "foreign_key":
            return f"{relationship.source_columns[0]} = {relationship.target_columns[0]}"
        return None
    
    def _get_execution_note(self, asset: 'SemanticAsset') -> str:
        """Get execution note for asset."""
        if asset.data_format == "structured":
            return "Execute SQL query via Athena MCP server"
        else:
            return "Retrieve document via S3 MCP server or Bedrock for processing"
    
    def run(self):
        """Start MCP server."""
        self.mcp.run()
```

---

## 4. Data Models

### 4.1 Core Data Models

```python
from dataclasses import dataclass, field
from typing import List, Dict, Optional
from datetime import datetime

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
    
    # For unstructured data
    storage_location: Optional[str] = None
    content_metadata: Optional[ContentMetadata] = None
    
    # Relationships
    relationships: List[AssetRelationship] = field(default_factory=list)
    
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
            result["columns"] = [c.__dict__ for c in self.columns]
        
        if self.data_format == "unstructured":
            result["storage_location"] = self.storage_location
            if self.content_metadata:
                result["content_metadata"] = self.content_metadata.__dict__
        
        if self.relationships:
            result["relationships"] = [r.__dict__ for r in self.relationships]
        
        return result

@dataclass
class GovernanceMetadata:
    """Governance metadata for an asset."""
    quality_score: float
    quality_threshold: float
    trust_gate_passed: bool
    access_level: str  # GRANTED, DENIED, PENDING
    rules_evaluated: int
    rules_passed: int
    failed_rules: List[QualityRuleResult]
    last_quality_check: str
    quality_dimensions: Optional[Dict[str, float]] = None
    
    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        return {
            "quality_score": self.quality_score,
            "quality_threshold": self.quality_threshold,
            "trust_gate_passed": self.trust_gate_passed,
            "access_level": self.access_level,
            "rules_evaluated": self.rules_evaluated,
            "rules_passed": self.rules_passed,
            "failed_rules": [r.__dict__ for r in self.failed_rules],
            "last_quality_check": self.last_quality_check,
            "quality_dimensions": self.quality_dimensions
        }
```

### 4.2 Configuration Model

```python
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
        import os
        return cls(
            trust_threshold=float(os.getenv("TRUST_THRESHOLD", "0.85")),
            backend_type=os.getenv("BACKEND_TYPE", "aws"),
            aws_region=os.getenv("AWS_REGION", "us-east-1"),
            glue_catalog_id=os.getenv("GLUE_CATALOG_ID"),
            datazone_domain_id=os.getenv("DATAZONE_DOMAIN_ID"),
            s3_bucket=os.getenv("S3_BUCKET"),
            enable_vector_search=os.getenv("ENABLE_VECTOR_SEARCH", "false").lower() == "true"
        )
```

---

## 5. API Specifications

### 5.1 Tool Request/Response Schemas

#### semantic/discover

**Request:**
```json
{
  "search_query": "customer revenue",
  "glossary_terms": ["Customer", "Revenue"],
  "min_quality_score": 0.85,
  "asset_types": ["table", "view"]
}
```

**Response:**
```json
{
  "assets": [
    {
      "id": "customers_main",
      "name": "Customer Master Data",
      "description": "Comprehensive customer information",
      "asset_type": "table",
      "data_format": "structured",
      "owner": "Data Team",
      "glossary_terms": ["Customer", "Contact"],
      "database": "analytics",
      "columns": [
        {
          "name": "customer_id",
          "data_type": "string",
          "is_primary_key": true
        }
      ],
      "governance_metadata": {
        "quality_score": 0.95,
        "trust_gate_passed": true
      }
    }
  ],
  "total_count": 1,
  "_meta": {
    "semantic": {
      "search_context": {
        "query": "customer revenue",
        "matched_terms": ["customer", "revenue"],
        "suggestions": []
      }
    }
  }
}
```

#### semantic/validate

**Request:**
```json
{
  "asset_id": "customers_main",
  "operation": "read"
}
```

**Response (Allowed):**
```json
{
  "allowed": true,
  "governance": {
    "quality_score": 0.95,
    "quality_threshold": 0.85,
    "trust_gate_passed": true,
    "access_level": "GRANTED",
    "rules_evaluated": 10,
    "rules_passed": 10,
    "failed_rules": [],
    "last_quality_check": "2026-02-10T08:00:00Z"
  }
}
```

**Response (Blocked):**
```json
{
  "allowed": false,
  "governance": {
    "quality_score": 0.72,
    "quality_threshold": 0.85,
    "trust_gate_passed": false,
    "access_level": "GRANTED",
    "rules_evaluated": 10,
    "rules_passed": 7,
    "failed_rules": [
      {
        "rule_name": "EmailValidity",
        "rule_type": "validity",
        "passed": false,
        "score": 0.68,
        "severity": "ERROR",
        "message": "32% of emails are invalid",
        "affected_percentage": 0.32
      }
    ],
    "last_quality_check": "2026-02-10T08:00:00Z"
  },
  "corrective_action": "Data quality score (0.72) is below threshold (0.85). Failed rules: EmailValidity. Contact data owner 'Data Team' to remediate quality issues."
}
```

#### semantic/query_template

**Request:**
```json
{
  "asset_id": "customers_main",
  "columns": ["customer_id", "name", "email"],
  "filters": [
    {
      "column": "status",
      "operator": "=",
      "value": "active"
    }
  ],
  "include_related": true,
  "relationship_depth": 1
}
```

**Response:**
```json
{
  "template": {
    "query": "SELECT customer_id, name, email FROM analytics.customers_main WHERE status = :status",
    "query_type": "sql",
    "parameters": [
      {
        "name": "status",
        "type": "string",
        "default_value": "active"
      }
    ],
    "database": "analytics",
    "table": "customers_main",
    "joined_assets": [
      {
        "asset_id": "transactions",
        "asset_name": "Transaction History",
        "relationship_type": "foreign_key",
        "join_condition": "customer_id = customer_id",
        "semantic_similarity": 1.0
      }
    ]
  },
  "asset": {
    "id": "customers_main",
    "name": "Customer Master Data",
    "data_format": "structured"
  },
  "governance": {
    "quality_score": 0.95,
    "trust_gate_passed": true
  },
  "execution_note": "Execute SQL query via Athena MCP server"
}
```

### 5.2 Error Response Schema

```json
{
  "error": {
    "code": "semantic/trust_gate_failed",
    "message": "Data quality score (0.72) below threshold (0.85)",
    "details": {
      "quality_score": 0.72,
      "threshold": 0.85,
      "failed_rules": [
        {
          "rule_name": "EmailValidity",
          "severity": "ERROR",
          "message": "32% of emails are invalid"
        }
      ],
      "corrective_action": "Contact data owner to remediate quality issues"
    }
  }
}
```

---

## 6. Implementation Details

### 6.1 AWS Reference Implementation

#### 6.1.1 GlueStructuredHandler

```python
import boto3
from typing import List, Dict, Optional

class GlueStructuredHandler(IStructuredDataHandler):
    """AWS Glue implementation for structured data."""
    
    def __init__(self, catalog_id: Optional[str] = None, region: str = "us-east-1"):
        self.glue = boto3.client('glue', region_name=region)
        self.catalog_id = catalog_id or boto3.client('sts').get_caller_identity()['Account']
    
    def search_assets(
        self,
        search_query: Optional[str] = None,
        glossary_terms: Optional[List[str]] = None,
        asset_types: Optional[List[str]] = None,
        max_results: int = 50
    ) -> List[StructuredAsset]:
        """Search Glue Data Catalog for tables/views."""
        assets = []
        
        # Get all databases
        databases = self.glue.get_databases(CatalogId=self.catalog_id)
        
        for db in databases['DatabaseList']:
            # Get tables in database
            tables = self.glue.get_tables(
                CatalogId=self.catalog_id,
                DatabaseName=db['Name']
            )
            
            for table in tables['TableList']:
                # Filter by search query
                if search_query and not self._matches_query(table, search_query):
                    continue
                
                # Convert to StructuredAsset
                asset = self._convert_table_to_asset(table, db['Name'])
                assets.append(asset)
                
                if len(assets) >= max_results:
                    return assets
        
        return assets
    
    def get_asset(self, asset_id: str) -> StructuredAsset:
        """Get specific table from Glue."""
        # Parse asset_id (format: database.table)
        database, table_name = asset_id.split('.')
        
        response = self.glue.get_table(
            CatalogId=self.catalog_id,
            DatabaseName=database,
            Name=table_name
        )
        
        return self._convert_table_to_asset(response['Table'], database)
    
    def evaluate_quality_rules(self, asset_id: str) -> List[QualityRuleResult]:
        """Evaluate Glue Data Quality rules."""
        # Get DQ ruleset for table
        database, table_name = asset_id.split('.')
        
        try:
            # Get latest DQ run results
            response = self.glue.get_data_quality_result(
                ResultId=f"{database}.{table_name}"
            )
            
            return self._parse_dq_results(response)
        except:
            # No DQ rules configured, return default passing rules
            return self._default_quality_rules()
```


    def get_query_template(
        self,
        asset_id: str,
        columns: Optional[List[str]] = None,
        filters: Optional[List[Dict]] = None
    ) -> Dict:
        """Generate SQL template for Athena."""
        database, table_name = asset_id.split('.')
        
        # Build SELECT clause
        if columns:
            select_clause = ", ".join(columns)
        else:
            select_clause = "*"
        
        # Build WHERE clause
        where_clause = ""
        parameters = []
        if filters:
            conditions = []
            for f in filters:
                conditions.append(f"{f['column']} {f['operator']} :{f['column']}")
                parameters.append({
                    "name": f['column'],
                    "type": "string",
                    "default_value": f['value']
                })
            where_clause = " WHERE " + " AND ".join(conditions)
        
        query = f"SELECT {select_clause} FROM {database}.{table_name}{where_clause}"
        
        return {
            "query": query,
            "query_type": "sql",
            "parameters": parameters,
            "database": database,
            "table": table_name
        }
    
    def get_foreign_keys(self, asset_id: str) -> List['ForeignKeyRelationship']:
        """Get foreign keys from Glue catalog."""
        database, table_name = asset_id.split('.')
        
        # Glue doesn't store FK metadata directly
        # Need to infer from column names or use DataZone
        return []
    
    def _matches_query(self, table: Dict, query: str) -> bool:
        """Check if table matches search query."""
        query_lower = query.lower()
        
        # Check table name
        if query_lower in table['Name'].lower():
            return True
        
        # Check description
        if 'Description' in table and query_lower in table['Description'].lower():
            return True
        
        # Check parameters (tags)
        if 'Parameters' in table:
            for value in table['Parameters'].values():
                if query_lower in value.lower():
                    return True
        
        return False
    
    def _convert_table_to_asset(self, table: Dict, database: str) -> StructuredAsset:
        """Convert Glue table to StructuredAsset."""
        columns = []
        for col in table.get('StorageDescriptor', {}).get('Columns', []):
            columns.append(ColumnMetadata(
                name=col['Name'],
                data_type=col['Type'],
                is_nullable=True,  # Glue doesn't track this
                is_primary_key=False,  # Need to infer
                is_foreign_key=False,  # Need to infer
                description=col.get('Comment'),
                glossary_term=None
            ))
        
        return StructuredAsset(
            id=f"{database}.{table['Name']}",
            name=table['Name'],
            description=table.get('Description', ''),
            database=database,
            schema_name=None,
            columns=columns,
            glossary_terms=self._extract_glossary_terms(table),
            owner=table.get('Owner', 'unknown'),
            tags=table.get('Parameters', {}),
            created_at=table.get('CreateTime', '').isoformat() if 'CreateTime' in table else '',
            updated_at=table.get('UpdateTime', '').isoformat() if 'UpdateTime' in table else ''
        )
    
    def _extract_glossary_terms(self, table: Dict) -> List[str]:
        """Extract glossary terms from table metadata."""
        terms = []
        
        # Check parameters for glossary tags
        params = table.get('Parameters', {})
        if 'glossary_terms' in params:
            terms = params['glossary_terms'].split(',')
        
        return [t.strip() for t in terms]
    
    def _parse_dq_results(self, response: Dict) -> List[QualityRuleResult]:
        """Parse Glue DQ results."""
        results = []
        
        for rule in response.get('RuleResults', []):
            results.append(QualityRuleResult(
                rule_name=rule['Name'],
                rule_type=self._map_rule_type(rule['Name']),
                passed=rule['Result'] == 'PASS',
                score=1.0 if rule['Result'] == 'PASS' else 0.0,
                severity='ERROR' if rule['Result'] == 'FAIL' else 'INFO',
                message=rule.get('Description', ''),
                affected_records=None,
                affected_percentage=None
            ))
        
        return results
    
    def _map_rule_type(self, rule_name: str) -> str:
        """Map rule name to type."""
        if 'completeness' in rule_name.lower():
            return 'completeness'
        elif 'uniqueness' in rule_name.lower():
            return 'uniqueness'
        elif 'validity' in rule_name.lower():
            return 'validity'
        else:
            return 'consistency'
    
    def _default_quality_rules(self) -> List[QualityRuleResult]:
        """Return default passing rules when no DQ configured."""
        return [
            QualityRuleResult(
                rule_name='DefaultCompleteness',
                rule_type='completeness',
                passed=True,
                score=1.0,
                severity='INFO',
                message='No quality rules configured',
                affected_records=None,
                affected_percentage=None
            )
        ]
```

#### 6.1.2 S3UnstructuredHandler

```python
class S3UnstructuredHandler(IUnstructuredDataHandler):
    """AWS S3 implementation for unstructured data."""
    
    def __init__(self, bucket: str, region: str = "us-east-1"):
        self.s3 = boto3.client('s3', region_name=region)
        self.textract = boto3.client('textract', region_name=region)
        self.comprehend = boto3.client('comprehend', region_name=region)
        self.bucket = bucket
    
    def search_assets(
        self,
        search_query: Optional[str] = None,
        asset_types: Optional[List[str]] = None,
        max_results: int = 50
    ) -> List[UnstructuredAsset]:
        """Search S3 for documents."""
        assets = []
        
        # List objects in bucket
        paginator = self.s3.get_paginator('list_objects_v2')
        
        for page in paginator.paginate(Bucket=self.bucket):
            if 'Contents' not in page:
                continue
            
            for obj in page['Contents']:
                # Filter by file type
                if not self._is_supported_document(obj['Key']):
                    continue
                
                # Get object metadata
                metadata = self.s3.head_object(Bucket=self.bucket, Key=obj['Key'])
                
                # Convert to UnstructuredAsset
                asset = self._convert_s3_object_to_asset(obj, metadata)
                
                # Filter by search query
                if search_query and not self._matches_query(asset, search_query):
                    continue
                
                assets.append(asset)
                
                if len(assets) >= max_results:
                    return assets
        
        return assets
    
    def get_asset(self, asset_id: str) -> UnstructuredAsset:
        """Get specific document from S3."""
        # asset_id is S3 key
        obj = self.s3.get_object(Bucket=self.bucket, Key=asset_id)
        metadata = self.s3.head_object(Bucket=self.bucket, Key=asset_id)
        
        return self._convert_s3_object_to_asset(
            {'Key': asset_id, 'Size': obj['ContentLength']},
            metadata
        )
    
    def extract_metadata(
        self,
        asset_id: str,
        extract_entities: bool = True,
        extract_topics: bool = True,
        generate_summary: bool = True
    ) -> ContentMetadata:
        """Extract metadata from document using AWS AI services."""
        # Get document text
        text = self._extract_text(asset_id)
        
        # Extract entities
        entities = []
        if extract_entities and text:
            entities = self._extract_entities(text)
        
        # Extract topics
        topics = []
        if extract_topics and text:
            topics = self._extract_topics(text)
        
        # Generate summary
        summary = None
        if generate_summary and text:
            summary = self._generate_summary(text)
        
        # Get file metadata
        obj = self.s3.head_object(Bucket=self.bucket, Key=asset_id)
        
        return ContentMetadata(
            mime_type=obj.get('ContentType', 'application/octet-stream'),
            size_bytes=obj['ContentLength'],
            language='en',  # Simplified for v0.1.0
            encoding='utf-8',
            page_count=None,  # Would need to parse PDF
            word_count=len(text.split()) if text else 0,
            extracted_entities=entities,
            topics=topics,
            summary=summary,
            embedding_model=None,
            embedding_dimensions=None,
            has_embeddings=False
        )
```


    def evaluate_quality(self, asset_id: str) -> List[QualityRuleResult]:
        """Evaluate quality for unstructured data (basic checks)."""
        results = []
        
        try:
            # Check 1: File exists and readable
            obj = self.s3.head_object(Bucket=self.bucket, Key=asset_id)
            results.append(QualityRuleResult(
                rule_name='FileExists',
                rule_type='completeness',
                passed=True,
                score=1.0,
                severity='INFO',
                message='File exists and is readable'
            ))
            
            # Check 2: File size validity
            size = obj['ContentLength']
            size_valid = 0 < size < 100_000_000  # 100MB limit
            results.append(QualityRuleResult(
                rule_name='FileSizeValidity',
                rule_type='validity',
                passed=size_valid,
                score=1.0 if size_valid else 0.0,
                severity='ERROR' if not size_valid else 'INFO',
                message=f'File size: {size} bytes'
            ))
            
            # Check 3: Format validity
            mime_type = obj.get('ContentType', '')
            format_valid = mime_type in ['application/pdf', 'text/plain', 'text/markdown']
            results.append(QualityRuleResult(
                rule_name='FormatValidity',
                rule_type='validity',
                passed=format_valid,
                score=1.0 if format_valid else 0.0,
                severity='ERROR' if not format_valid else 'INFO',
                message=f'MIME type: {mime_type}'
            ))
            
            # Check 4: Metadata presence
            has_metadata = 'Metadata' in obj and len(obj['Metadata']) > 0
            results.append(QualityRuleResult(
                rule_name='MetadataPresence',
                rule_type='completeness',
                passed=has_metadata,
                score=1.0 if has_metadata else 0.5,
                severity='WARNING' if not has_metadata else 'INFO',
                message='Metadata present' if has_metadata else 'No metadata'
            ))
            
        except Exception as e:
            results.append(QualityRuleResult(
                rule_name='FileAccessibility',
                rule_type='completeness',
                passed=False,
                score=0.0,
                severity='ERROR',
                message=f'Cannot access file: {str(e)}'
            ))
        
        return results
    
    def generate_embeddings(
        self,
        asset_id: str,
        model: str = "amazon.titan-embed-text-v2:0"
    ) -> Optional[List[float]]:
        """Generate embeddings using Bedrock (optional in v0.1.0)."""
        # Not implemented in v0.1.0
        return None
    
    def _is_supported_document(self, key: str) -> bool:
        """Check if file is a supported document type."""
        return key.lower().endswith(('.pdf', '.txt', '.md', '.docx'))
    
    def _extract_text(self, asset_id: str) -> Optional[str]:
        """Extract text from document."""
        if asset_id.endswith('.txt') or asset_id.endswith('.md'):
            # Plain text
            obj = self.s3.get_object(Bucket=self.bucket, Key=asset_id)
            return obj['Body'].read().decode('utf-8')
        
        elif asset_id.endswith('.pdf'):
            # Use Textract for PDF
            response = self.textract.detect_document_text(
                Document={'S3Object': {'Bucket': self.bucket, 'Name': asset_id}}
            )
            
            text = []
            for block in response['Blocks']:
                if block['BlockType'] == 'LINE':
                    text.append(block['Text'])
            
            return '\n'.join(text)
        
        return None
    
    def _extract_entities(self, text: str) -> List[ExtractedEntity]:
        """Extract entities using Comprehend."""
        if len(text) > 5000:
            text = text[:5000]  # Comprehend limit
        
        try:
            response = self.comprehend.detect_entities(
                Text=text,
                LanguageCode='en'
            )
            
            entities = []
            for entity in response['Entities']:
                entities.append(ExtractedEntity(
                    entity_type=entity['Type'].lower(),
                    value=entity['Text'],
                    confidence=entity['Score'],
                    source_location=None
                ))
            
            return entities
        except:
            return []
    
    def _extract_topics(self, text: str) -> List[str]:
        """Extract topics using Comprehend."""
        if len(text) > 5000:
            text = text[:5000]
        
        try:
            response = self.comprehend.detect_key_phrases(
                Text=text,
                LanguageCode='en'
            )
            
            return [phrase['Text'] for phrase in response['KeyPhrases'][:10]]
        except:
            return []
    
    def _generate_summary(self, text: str) -> Optional[str]:
        """Generate summary (simplified for v0.1.0)."""
        # Take first 200 characters as summary
        return text[:200] + '...' if len(text) > 200 else text
```

### 6.2 Plugin Architecture

```python
class MetadataExtractorPlugin(ABC):
    """Base class for custom metadata extractors."""
    
    @abstractmethod
    def extract(self, asset: UnstructuredAsset) -> ContentMetadata:
        """Extract metadata from asset."""
        pass
    
    @abstractmethod
    def supports(self, asset: UnstructuredAsset) -> bool:
        """Check if plugin supports this asset type."""
        pass

class PluginRegistry:
    """Registry for metadata extractor plugins."""
    
    def __init__(self):
        self.plugins: List[MetadataExtractorPlugin] = []
    
    def register(self, plugin: MetadataExtractorPlugin):
        """Register a plugin."""
        self.plugins.append(plugin)
    
    def extract_metadata(self, asset: UnstructuredAsset) -> Optional[ContentMetadata]:
        """Extract metadata using registered plugins."""
        for plugin in self.plugins:
            if plugin.supports(asset):
                return plugin.extract(asset)
        return None
```

### 6.3 Error Handling

```python
class SemanticLayerError(Exception):
    """Base exception for semantic layer errors."""
    
    def __init__(self, code: str, message: str, details: Optional[Dict] = None):
        self.code = code
        self.message = message
        self.details = details or {}
        super().__init__(message)
    
    def to_dict(self) -> Dict:
        """Convert to error response format."""
        return {
            "error": {
                "code": self.code,
                "message": self.message,
                "details": self.details
            }
        }

class TrustGateError(SemanticLayerError):
    """Trust gate validation failed."""
    
    def __init__(self, quality_score: float, threshold: float, failed_rules: List, corrective_action: str):
        super().__init__(
            code="semantic/trust_gate_failed",
            message=f"Data quality score ({quality_score:.2f}) below threshold ({threshold:.2f})",
            details={
                "quality_score": quality_score,
                "threshold": threshold,
                "failed_rules": [r.__dict__ for r in failed_rules],
                "corrective_action": corrective_action
            }
        )

class AssetNotFoundError(SemanticLayerError):
    """Asset not found."""
    
    def __init__(self, asset_id: str):
        super().__init__(
            code="semantic/asset_not_found",
            message=f"Asset not found: {asset_id}",
            details={"asset_id": asset_id}
        )
```

---

## 7. Testing Strategy

### 7.1 Unit Tests

```python
# test_quality_assessment.py
import pytest
from semantic_layer.core import QualityAssessmentFramework

def test_structured_quality_assessment():
    """Test quality assessment for structured data."""
    framework = QualityAssessmentFramework(
        structured_handler=MockStructuredHandler(),
        unstructured_handler=MockUnstructuredHandler()
    )
    
    asset = create_mock_structured_asset()
    governance = framework.assess_quality(asset)
    
    assert governance.quality_score >= 0.0
    assert governance.quality_score <= 1.0
    assert governance.trust_gate_passed == (governance.quality_score >= 0.85)

def test_unstructured_quality_assessment():
    """Test quality assessment for unstructured data."""
    framework = QualityAssessmentFramework(
        structured_handler=MockStructuredHandler(),
        unstructured_handler=MockUnstructuredHandler()
    )
    
    asset = create_mock_unstructured_asset()
    governance = framework.assess_quality(asset)
    
    assert governance.quality_score >= 0.0
    assert governance.quality_dimensions is not None
```

### 7.2 Integration Tests

```python
# test_aws_integration.py
import pytest
import boto3

@pytest.mark.integration
def test_glue_handler_search():
    """Test Glue handler search functionality."""
    handler = GlueStructuredHandler(region='us-east-1')
    
    assets = handler.search_assets(search_query='customer')
    
    assert len(assets) > 0
    assert all(isinstance(a, StructuredAsset) for a in assets)

@pytest.mark.integration
def test_s3_handler_search():
    """Test S3 handler search functionality."""
    handler = S3UnstructuredHandler(bucket='test-bucket', region='us-east-1')
    
    assets = handler.search_assets()
    
    assert len(assets) >= 0
    assert all(isinstance(a, UnstructuredAsset) for a in assets)
```

### 7.3 End-to-End Tests

```python
# test_e2e.py
import pytest
from mcp.client import MCPClient

@pytest.mark.e2e
async def test_discovery_workflow():
    """Test complete discovery workflow."""
    client = MCPClient("http://localhost:8000")
    
    # Discover assets
    result = await client.call_tool("semantic/discover", {
        "search_query": "customer"
    })
    
    assert "assets" in result
    assert len(result["assets"]) > 0
    
    # Validate first asset
    asset_id = result["assets"][0]["id"]
    validation = await client.call_tool("semantic/validate", {
        "asset_id": asset_id
    })
    
    assert "allowed" in validation
    assert "governance" in validation

@pytest.mark.e2e
async def test_trust_gate_enforcement():
    """Test trust gate blocks low-quality data."""
    client = MCPClient("http://localhost:8000")
    
    # Try to validate low-quality asset
    validation = await client.call_tool("semantic/validate", {
        "asset_id": "low_quality_asset"
    })
    
    assert validation["allowed"] == False
    assert "corrective_action" in validation
```

### 7.4 Performance Tests

```python
# test_performance.py
import pytest
import time

@pytest.mark.performance
def test_discovery_performance():
    """Test discovery completes within 2 seconds."""
    engine = AssetDiscoveryEngine(...)
    
    start = time.time()
    result = engine.discover(search_query="customer")
    duration = time.time() - start
    
    assert duration < 2.0
    assert len(result["assets"]) <= 1000

@pytest.mark.performance
def test_validation_performance():
    """Test validation completes within 500ms."""
    enforcer = TrustGateEnforcer(...)
    
    start = time.time()
    result = enforcer.validate(asset, "read")
    duration = time.time() - start
    
    assert duration < 0.5
```

---

## 8. Deployment

### 8.1 Deployment Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    AWS Account                          │
│                                                         │
│  ┌──────────────────────────────────────────────────┐  │
│  │              ECS/Fargate Container               │  │
│  │                                                  │  │
│  │  ┌────────────────────────────────────────────┐ │  │
│  │  │     MCP Semantic Layer Server            │ │  │
│  │  │                                          │ │  │
│  │  │  • FastMCP Server                       │ │  │
│  │  │  • Semantic Layer Core                  │ │  │
│  │  │  • AWS Handlers                         │ │  │
│  │  └────────────────────────────────────────────┘ │  │
│  │                                                  │  │
│  │  Environment Variables:                          │  │
│  │  - AWS_REGION                                    │  │
│  │  - GLUE_CATALOG_ID                              │  │
│  │  - DATAZONE_DOMAIN_ID                           │  │
│  │  - S3_BUCKET                                     │  │
│  │  - TRUST_THRESHOLD                               │  │
│  └──────────────────────────────────────────────────┘  │
│                          │                              │
│                          │ IAM Role                     │
│                          ▼                              │
│  ┌──────────────────────────────────────────────────┐  │
│  │              AWS Services                        │  │
│  │                                                  │  │
│  │  • Glue Data Catalog                            │  │
│  │  • DataZone                                      │  │
│  │  • S3                                            │  │
│  │  • Textract                                      │  │
│  │  • Comprehend                                    │  │
│  │  • Bedrock (optional)                           │  │
│  └──────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────┘
```

### 8.2 Docker Configuration

```dockerfile
# Dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY semantic_layer/ ./semantic_layer/
COPY server.py .

# Expose MCP port
EXPOSE 8000

# Run server
CMD ["python", "server.py"]
```

### 8.3 Infrastructure as Code

```yaml
# cloudformation.yaml
AWSTemplateFormatVersion: '2010-09-09'
Description: MCP Semantic Layer Server

Parameters:
  GlueCatalogId:
    Type: String
    Description: Glue Catalog ID
  
  DataZoneDomainId:
    Type: String
    Description: DataZone Domain ID
  
  S3Bucket:
    Type: String
    Description: S3 bucket for unstructured data

Resources:
  # ECS Cluster
  ECSCluster:
    Type: AWS::ECS::Cluster
    Properties:
      ClusterName: semantic-layer-cluster
  
  # Task Definition
  TaskDefinition:
    Type: AWS::ECS::TaskDefinition
    Properties:
      Family: semantic-layer-task
      NetworkMode: awsvpc
      RequiresCompatibilities:
        - FARGATE
      Cpu: '512'
      Memory: '1024'
      ExecutionRoleArn: !GetAtt ExecutionRole.Arn
      TaskRoleArn: !GetAtt TaskRole.Arn
      ContainerDefinitions:
        - Name: semantic-layer
          Image: !Sub '${AWS::AccountId}.dkr.ecr.${AWS::Region}.amazonaws.com/semantic-layer:latest'
          PortMappings:
            - ContainerPort: 8000
          Environment:
            - Name: AWS_REGION
              Value: !Ref AWS::Region
            - Name: GLUE_CATALOG_ID
              Value: !Ref GlueCatalogId
            - Name: DATAZONE_DOMAIN_ID
              Value: !Ref DataZoneDomainId
            - Name: S3_BUCKET
              Value: !Ref S3Bucket
            - Name: TRUST_THRESHOLD
              Value: '0.85'
  
  # IAM Roles
  ExecutionRole:
    Type: AWS::IAM::Role
    Properties:
      AssumeRolePolicyDocument:
        Statement:
          - Effect: Allow
            Principal:
              Service: ecs-tasks.amazonaws.com
            Action: sts:AssumeRole
      ManagedPolicyArns:
        - arn:aws:iam::aws:policy/service-role/AmazonECSTaskExecutionRolePolicy
  
  TaskRole:
    Type: AWS::IAM::Role
    Properties:
      AssumeRolePolicyDocument:
        Statement:
          - Effect: Allow
            Principal:
              Service: ecs-tasks.amazonaws.com
            Action: sts:AssumeRole
      Policies:
        - PolicyName: SemanticLayerPolicy
          PolicyDocument:
            Statement:
              - Effect: Allow
                Action:
                  - glue:GetDatabase
                  - glue:GetDatabases
                  - glue:GetTable
                  - glue:GetTables
                  - glue:GetDataQualityResult
                  - datazone:*
                  - s3:GetObject
                  - s3:ListBucket
                  - textract:DetectDocumentText
                  - comprehend:DetectEntities
                  - comprehend:DetectKeyPhrases
                Resource: '*'
```

---

## 9. Appendix

### 9.1 Glossary

- **Asset**: A data resource (table, view, document, etc.)
- **Trust Gate**: Quality threshold enforcement mechanism
- **Semantic Layer**: Business context layer over technical data
- **Quality Score**: 0.0 to 1.0 metric of data quality
- **Relationship**: Connection between two assets
- **Governance Metadata**: Quality and access control information

### 9.2 References

- [MCP Protocol Specification](https://spec.modelcontextprotocol.io/)
- [MCP Apps Extension](https://blog.modelcontextprotocol.io/posts/2026-01-26-mcp-apps/)
- [AWS Glue Documentation](https://docs.aws.amazon.com/glue/)
- [AWS DataZone Documentation](https://docs.aws.amazon.com/datazone/)

### 9.3 Change Log

| Version | Date | Changes |
|---------|------|---------|
| 0.1.0 | 2026-02-10 | Initial design document |

---

**Document Status**: Complete  
**Next Steps**: Begin Phase 2 implementation (structured data)

