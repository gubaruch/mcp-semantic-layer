# MCP Semantic Layer Extension (ext-semantic)

**Version:** 0.1.0  
**Status:** Proposal  
**Authors:** Governed-Truth MCP Team

## Abstract

This document proposes a formal extension to the Model Context Protocol (MCP) that standardizes semantic layer capabilities. Similar to how MCP Apps (`ext-apps`) extended MCP with UI primitives, this extension (`ext-semantic`) adds governance, business context, and data quality primitives to the protocol.

## Motivation

Current MCP servers provide direct access to data sources, but lack standardized mechanisms for:

1. **Business Context**: Mapping technical assets to business concepts
2. **Data Governance**: Enforcing quality gates and access controls
3. **Semantic Discovery**: Finding data by business terms, not technical names
4. **Quality Metadata**: Communicating data quality alongside results

This creates several problems:

- Agents must understand technical infrastructure (databases, tables, schemas)
- No standardized way to enforce data quality thresholds
- Business context is ad-hoc or missing entirely
- Each semantic layer implementation is incompatible

The MCP Semantic Layer Extension solves this by defining standard protocol primitives for governed, business-contextualized data access.

## Design Principles

1. **Business-First**: Agents interact with business concepts, not technical artifacts
2. **Governance-Native**: Quality gates and access controls are protocol-level concerns
3. **Metadata-Rich**: Every response includes business context and quality assessment
4. **Composable**: Works alongside existing MCP capabilities (tools, resources, prompts)
5. **Implementation-Agnostic**: Works with any backend (AWS, Snowflake, Databricks, etc.)

## Protocol Extensions

### 1. Semantic Metadata in Tool Responses

Tools can include `_meta.semantic` to provide governance and business context:

```json
{
  "success": true,
  "data": [...],
  "_meta": {
    "semantic": {
      "asset": {
        "id": "asset-123",
        "name": "Customer Master Data",
        "description": "Comprehensive customer information including demographics",
        "owner": "Customer Analytics Team",
        "glossary_terms": ["Customer", "Revenue", "Lifetime Value"],
        "data_format": "structured",
        "asset_type": "table",
        "created_at": "2024-01-15T10:00:00Z",
        "updated_at": "2024-02-10T08:30:00Z"
      },
      "governance": {
        "quality_score": 0.95,
        "quality_threshold": 0.85,
        "trust_gate_passed": true,
        "access_level": "GRANTED",
        "rules_evaluated": 12,
        "rules_passed": 11,
        "failed_rules": [
          {
            "rule_name": "EmailCompleteness",
            "severity": "WARNING",
            "message": "5% of records missing email"
          }
        ]
      },
      "lineage": {
        "source_systems": ["Salesforce", "Marketing Cloud"],
        "last_refresh": "2024-02-10T06:00:00Z",
        "refresh_frequency": "daily"
      }
    }
  }
}
```

## Unified Data Model: Structured + Unstructured + Relationships

### Core Concept

The semantic layer treats ALL data types uniformly through a unified model:

```
┌─────────────────────────────────────────────────────────────┐
│                    SEMANTIC LAYER                           │
│                                                             │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐    │
│  │  Structured  │  │Semi-Structured│  │ Unstructured │    │
│  │              │  │               │  │              │    │
│  │  • Tables    │  │  • JSON       │  │  • Documents │    │
│  │  • Views     │  │  • XML        │  │  • Images    │    │
│  │  • Metrics   │  │  • Parquet    │  │  • Videos    │    │
│  └──────┬───────┘  └──────┬────────┘  └──────┬───────┘    │
│         │                  │                   │            │
│         └──────────────────┼───────────────────┘            │
│                            │                                │
│                   ┌────────▼────────┐                       │
│                   │  Relationships  │                       │
│                   │                 │                       │
│                   │  • Foreign Keys │                       │
│                   │  • References   │                       │
│                   │  • Embeddings   │                       │
│                   │  • Derived From │                       │
│                   │  • Contains     │                       │
│                   └─────────────────┘                       │
└─────────────────────────────────────────────────────────────┘
```

### Unified Asset Model

Every asset (structured or unstructured) has:

1. **Business Context**: Name, description, glossary terms, owner
2. **Governance Metadata**: Quality score, access control, trust gate
3. **Format-Specific Metadata**: Columns (structured) or content metadata (unstructured)
4. **Relationships**: Links to other assets with typed relationships

### Example: Customer 360 View

```json
{
  "asset_id": "customer-360",
  "name": "Customer 360 View",
  "description": "Complete customer profile combining structured and unstructured data",
  "asset_type": "view",
  "data_format": "structured",
  "glossary_terms": ["Customer", "Profile", "360 View"],
  
  "columns": [
    {
      "name": "customer_id",
      "data_type": "string",
      "is_primary_key": true
    },
    {
      "name": "lifetime_value",
      "data_type": "decimal",
      "glossary_term": "Customer Lifetime Value"
    }
  ],
  
  "relationships": [
    {
      "relationship_type": "foreign_key",
      "target_asset_id": "transactions",
      "target_asset_name": "Transaction History",
      "source_columns": ["customer_id"],
      "target_columns": ["customer_id"],
      "is_bidirectional": true
    },
    {
      "relationship_type": "references",
      "target_asset_id": "customer-support-tickets",
      "target_asset_name": "Support Tickets (Documents)",
      "relationship_description": "Customer support history in unstructured format",
      "relationship_strength": 0.95,
      "is_bidirectional": false
    },
    {
      "relationship_type": "contains",
      "target_asset_id": "customer-profile-images",
      "target_asset_name": "Customer Profile Images",
      "relationship_description": "Profile photos and ID verification images",
      "relationship_strength": 1.0,
      "is_bidirectional": false
    }
  ]
}
```

### Unstructured Data Example

```json
{
  "asset_id": "customer-support-tickets",
  "name": "Customer Support Tickets",
  "description": "Unstructured customer support conversations and resolutions",
  "asset_type": "document",
  "data_format": "unstructured",
  "glossary_terms": ["Customer Support", "Tickets", "Conversations"],
  
  "content_metadata": {
    "mime_type": "text/plain",
    "size_bytes": 1048576,
    "language": "en",
    "word_count": 150000,
    
    "extracted_entities": [
      {
        "entity_type": "product",
        "value": "Premium Subscription",
        "confidence": 0.92
      },
      {
        "entity_type": "person",
        "value": "Support Agent: John Smith",
        "confidence": 0.88
      }
    ],
    
    "topics": ["billing", "technical_support", "feature_requests"],
    "summary": "Customer support tickets covering billing inquiries, technical issues, and feature requests",
    
    "embedding_model": "amazon.titan-embed-text-v2:0",
    "embedding_dimensions": 1024
  },
  
  "relationships": [
    {
      "relationship_type": "references",
      "target_asset_id": "customers",
      "target_asset_name": "Customer Master Data",
      "relationship_description": "Tickets linked to customer records via customer_id extraction",
      "relationship_strength": 0.95,
      "is_bidirectional": true
    },
    {
      "relationship_type": "related_to",
      "target_asset_id": "product-catalog",
      "target_asset_name": "Product Catalog",
      "relationship_description": "Tickets mention products from catalog",
      "relationship_strength": 0.78,
      "is_bidirectional": false
    }
  ]
}
```

### Relationship Types

#### 1. Structured Relationships (Foreign Keys)

Traditional database relationships:

```json
{
  "relationship_type": "foreign_key",
  "target_asset_id": "orders",
  "source_columns": ["customer_id"],
  "target_columns": ["customer_id"],
  "is_bidirectional": true
}
```

#### 2. Reference Relationships

Logical references without strict foreign keys:

```json
{
  "relationship_type": "references",
  "target_asset_id": "customer-emails",
  "relationship_description": "Emails reference customers by email address",
  "relationship_strength": 0.85,
  "is_bidirectional": false
}
```

#### 3. Derived Relationships

Assets derived from other assets:

```json
{
  "relationship_type": "derived_from",
  "target_asset_id": "raw-transactions",
  "relationship_description": "Aggregated from raw transaction data",
  "is_bidirectional": false
}
```

#### 4. Containment Relationships

Assets that contain other assets:

```json
{
  "relationship_type": "contains",
  "target_asset_id": "customer-documents",
  "relationship_description": "Customer folder contains all related documents",
  "is_bidirectional": false
}
```

#### 5. Semantic Relationships

Discovered through embeddings and NLP:

```json
{
  "relationship_type": "related_to",
  "target_asset_id": "product-reviews",
  "relationship_description": "Support tickets semantically similar to product reviews",
  "relationship_strength": 0.72,
  "is_bidirectional": false
}
```

#### 6. Embedded Relationships

Unstructured data embedded in structured data:

```json
{
  "relationship_type": "embedded_in",
  "target_asset_id": "customer-profiles",
  "relationship_description": "Profile images stored as BLOBs in customer table",
  "is_bidirectional": false
}
```

### 2. Semantic Discovery Capability

Servers declare semantic discovery support in capabilities:

```json
{
  "capabilities": {
    "semantic": {
      "version": "0.1.0",
      "features": {
        "discovery": true,
        "trust_gate": true,
        "quality_metadata": true,
        "glossary": true,
        "lineage": false,
        "relationships": true,
        "unified_search": true,
        "unstructured_data": true
      },
      "trust_threshold": 0.85,
      "supported_data_formats": ["structured", "semi-structured", "unstructured"],
      "supported_asset_types": ["table", "view", "document", "image", "video"],
      "relationship_types": ["foreign_key", "references", "derived_from", "contains", "related_to", "embedded_in"],
      "search_capabilities": {
        "vector_search": true,
        "full_text_search": true,
        "hybrid_search": true,
        "graph_traversal": true
      }
    }
  }
}
```

### 3. Standard Tool Signatures

The extension defines standard tool signatures that semantic layer servers SHOULD implement:

#### `semantic/discover`

Discover assets by business terms:

```typescript
interface DiscoverRequest {
  search_query?: string;        // Business terms to search
  glossary_terms?: string[];    // Filter by glossary terms
  min_quality_score?: number;   // Minimum quality threshold
  asset_types?: string[];       // Filter by type (table, view, metric)
}

interface DiscoverResponse {
  assets: SemanticAsset[];
  total_count: number;
  _meta: {
    semantic: {
      search_context: {
        query: string;
        matched_terms: string[];
        suggestions: string[];
      }
    }
  }
}
```

#### `semantic/validate`

Validate access and quality before querying:

```typescript
interface ValidateRequest {
  asset_id: string;
  operation: "read" | "write" | "query";
}

interface ValidateResponse {
  allowed: boolean;
  governance: GovernanceMetadata;
  corrective_action?: string;  // If blocked, how to fix
}
```

#### `semantic/get_metadata`

Get complete business metadata for an asset:

```typescript
interface GetMetadataRequest {
  asset_id: string;
  include_lineage?: boolean;
  include_quality_history?: boolean;
}

interface GetMetadataResponse {
  asset: SemanticAsset;
  governance: GovernanceMetadata;
  lineage?: LineageMetadata;
  quality_history?: QualityHistory[];
}
```

#### `semantic/query_template`

Get query template with business context:

```typescript
interface QueryTemplateRequest {
  asset_id: string;
  columns?: string[];           // Requested columns (structured)
  filters?: FilterExpression[]; // Business-level filters
  include_related?: boolean;    // Include related assets in query
  relationship_depth?: number;  // How many hops to traverse (default: 1)
}

interface QueryTemplateResponse {
  template: {
    query: string;              // SQL, vector search, or retrieval query
    query_type: "sql" | "vector_search" | "full_text" | "graph" | "hybrid";
    parameters: Parameter[];
    database?: string;
    table?: string;
    
    // For unstructured queries
    search_index?: string;
    embedding_model?: string;
    
    // For multi-asset queries
    joined_assets?: JoinedAsset[];
  };
  asset: SemanticAsset;
  governance: GovernanceMetadata;
  execution_note: string;       // How to execute (via which MCP server)
}

interface JoinedAsset {
  asset_id: string;
  asset_name: string;
  relationship_type: string;
  join_condition?: string;      // For structured joins
  semantic_similarity?: number; // For unstructured relationships
}
```

#### `semantic/discover_relationships`

Discover relationships between assets:

```typescript
interface DiscoverRelationshipsRequest {
  asset_id: string;
  relationship_types?: string[];  // Filter by type
  max_depth?: number;             // Traversal depth (default: 1)
  min_strength?: number;          // Minimum relationship strength (0.0-1.0)
}

interface DiscoverRelationshipsResponse {
  source_asset: SemanticAsset;
  relationships: RelationshipGraph;
  _meta: {
    semantic: {
      graph_metadata: {
        total_nodes: number;
        total_edges: number;
        max_depth_reached: number;
      }
    }
  }
}

interface RelationshipGraph {
  nodes: GraphNode[];
  edges: GraphEdge[];
}

interface GraphNode {
  asset_id: string;
  asset_name: string;
  asset_type: string;
  data_format: "structured" | "semi-structured" | "unstructured";
  depth: number;  // Distance from source asset
}

interface GraphEdge {
  source_id: string;
  target_id: string;
  relationship_type: string;
  strength: number;
  description?: string;
}
```

#### `semantic/search_unified`

Unified search across structured and unstructured data:

```typescript
interface UnifiedSearchRequest {
  query: string;                    // Natural language or keyword query
  search_types?: ("structured" | "unstructured" | "semi-structured")[];
  asset_types?: string[];           // Filter by asset type
  glossary_terms?: string[];        // Filter by business concepts
  min_quality_score?: number;
  max_results?: number;
  include_relationships?: boolean;  // Include related assets
}

interface UnifiedSearchResponse {
  results: UnifiedSearchResult[];
  total_count: number;
  _meta: {
    semantic: {
      search_strategy: "hybrid" | "structured_only" | "unstructured_only";
      query_understanding: {
        detected_entities: string[];
        detected_intent: string;
        suggested_refinements: string[];
      }
    }
  }
}

interface UnifiedSearchResult {
  asset: SemanticAsset;
  relevance_score: number;          // 0.0 to 1.0
  match_type: "exact" | "semantic" | "keyword" | "relationship";
  matched_content?: string;         // Snippet or excerpt
  highlighted_terms?: string[];
  related_assets?: RelatedAsset[];
}

interface RelatedAsset {
  asset_id: string;
  asset_name: string;
  relationship_type: string;
  relevance_to_query: number;
}
```

### 4. Standard Data Types

#### SemanticAsset

```typescript
interface SemanticAsset {
  id: string;
  name: string;
  description: string;
  asset_type: "table" | "view" | "metric" | "dashboard" | "document" | "image" | "video" | "audio" | "model";
  data_format: "structured" | "semi-structured" | "unstructured";
  owner: string;
  glossary_terms: string[];
  
  // For structured data
  columns?: ColumnMetadata[];
  
  // For unstructured data
  content_metadata?: ContentMetadata;
  
  // Relationships to other assets
  relationships?: AssetRelationship[];
  
  tags: Record<string, string>;
  created_at: string;
  updated_at: string;
}

interface ContentMetadata {
  mime_type: string;
  size_bytes: number;
  language?: string;
  encoding?: string;
  
  // For documents
  page_count?: number;
  word_count?: number;
  
  // For images/video
  dimensions?: {
    width: number;
    height: number;
    duration_seconds?: number;
  };
  
  // Extracted entities and concepts
  extracted_entities?: ExtractedEntity[];
  topics?: string[];
  summary?: string;
  
  // Vector embeddings for semantic search
  embedding_model?: string;
  embedding_dimensions?: number;
}

interface ExtractedEntity {
  entity_type: "person" | "organization" | "location" | "date" | "product" | "custom";
  value: string;
  confidence: number;
  source_location?: string;  // Page number, timestamp, etc.
}

interface AssetRelationship {
  relationship_type: "foreign_key" | "references" | "derived_from" | "contains" | "related_to" | "embedded_in";
  target_asset_id: string;
  target_asset_name: string;
  
  // For structured relationships (foreign keys)
  source_columns?: string[];
  target_columns?: string[];
  
  // For unstructured relationships
  relationship_strength?: number;  // 0.0 to 1.0
  relationship_description?: string;
  
  // Bidirectional
  is_bidirectional: boolean;
}
```

#### GovernanceMetadata

```typescript
interface GovernanceMetadata {
  quality_score: number;        // 0.0 to 1.0
  quality_threshold: number;    // Configured threshold
  trust_gate_passed: boolean;   // Score >= threshold
  access_level: "GRANTED" | "DENIED" | "PENDING";
  rules_evaluated: number;
  rules_passed: number;
  failed_rules: QualityRule[];
  last_quality_check: string;
  
  // For unstructured data
  quality_dimensions?: {
    content_completeness?: number;      // Are all expected fields present?
    entity_extraction_accuracy?: number; // How accurate is entity extraction?
    topic_classification_confidence?: number; // Topic classification quality
    embedding_quality?: number;         // Vector embedding quality
    language_detection_confidence?: number;
    sentiment_analysis_confidence?: number;
  };
}
```

#### QualityRule

```typescript
interface QualityRule {
  rule_name: string;
  rule_type: "completeness" | "uniqueness" | "validity" | "consistency";
  severity: "ERROR" | "WARNING" | "INFO";
  message: string;
  affected_records?: number;
  affected_percentage?: number;
}
```

### 5. Trust Gate Protocol

The Trust Gate is a core semantic layer primitive:

```
┌─────────────────────────────────────────────────────────┐
│                    Agent Request                        │
│              "Query customer data"                      │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│              semantic/validate                          │
│                                                         │
│  1. Check access control                               │
│  2. Evaluate quality score                             │
│  3. Compare to threshold                               │
│                                                         │
│  IF quality_score < threshold:                         │
│    RETURN blocked=true + corrective_action             │
│  ELSE:                                                 │
│    RETURN allowed=true                                 │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│         semantic/query_template OR direct query         │
│                                                         │
│  Returns data + governance metadata                    │
└─────────────────────────────────────────────────────────┘
```

**Key Principle**: Agents MUST call `semantic/validate` before querying. Servers MAY enforce this by returning errors if validation is skipped.

### 6. Error Codes

Standard error codes for semantic layer operations:

```typescript
enum SemanticErrorCode {
  TRUST_GATE_FAILED = "semantic/trust_gate_failed",
  ACCESS_DENIED = "semantic/access_denied",
  ASSET_NOT_FOUND = "semantic/asset_not_found",
  QUALITY_BELOW_THRESHOLD = "semantic/quality_below_threshold",
  VALIDATION_REQUIRED = "semantic/validation_required",
  GLOSSARY_TERM_NOT_FOUND = "semantic/glossary_term_not_found"
}
```

Error responses include corrective actions:

```json
{
  "error": {
    "code": "semantic/trust_gate_failed",
    "message": "Data quality score (0.72) below threshold (0.85)",
    "details": {
      "quality_score": 0.72,
      "threshold": 0.85,
      "failed_rules": [...],
      "corrective_action": "Contact data owner to remediate quality issues, or use alternative asset 'customers_verified' (quality: 0.95)"
    }
  }
}
```

## Implementation Guide

### For Server Developers

1. **Declare Semantic Capability**:
```python
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("my-semantic-layer")

# Declare semantic support
mcp.capabilities["semantic"] = {
    "version": "0.1.0",
    "features": {
        "discovery": True,
        "trust_gate": True,
        "quality_metadata": True
    },
    "trust_threshold": 0.85
}
```

2. **Implement Standard Tools**:
```python
@mcp.tool(name="semantic/discover")
def discover_assets(search_query: str = ""):
    """Discover assets by business terms."""
    assets = backend.search_assets(search_query)
    return {
        "assets": assets,
        "_meta": {
            "semantic": {
                "search_context": {
                    "query": search_query,
                    "matched_terms": extract_terms(search_query)
                }
            }
        }
    }

@mcp.tool(name="semantic/validate")
def validate_access(asset_id: str, operation: str = "read"):
    """Validate access and quality."""
    quality = backend.get_quality_score(asset_id)
    access = backend.check_access(asset_id)
    
    return {
        "allowed": quality >= 0.85 and access,
        "governance": {
            "quality_score": quality,
            "trust_gate_passed": quality >= 0.85,
            "access_level": "GRANTED" if access else "DENIED"
        }
    }
```

3. **Include Semantic Metadata in All Responses**:
```python
@mcp.tool()
def query_data(asset_id: str):
    """Query data with governance metadata."""
    # Validate first
    validation = validate_access(asset_id)
    if not validation["allowed"]:
        raise SemanticError("TRUST_GATE_FAILED", validation)
    
    # Query data
    data = backend.query(asset_id)
    metadata = backend.get_metadata(asset_id)
    
    return {
        "data": data,
        "_meta": {
            "semantic": {
                "asset": metadata,
                "governance": validation["governance"]
            }
        }
    }
```

### For Client Developers

Clients that support the semantic extension SHOULD:

1. **Recognize `_meta.semantic`** in tool responses
2. **Display governance warnings** when `trust_gate_passed=false`
3. **Suggest corrective actions** from error responses
4. **Cache asset metadata** to reduce discovery calls
5. **Enforce validation workflow** (discover → validate → query)

Example client behavior:

```
User: "Show me customer revenue"

Agent: Calls semantic/discover(search_query="customer revenue")
       → Finds 3 assets

Agent: Calls semantic/validate(asset_id="customers_main")
       → quality_score=0.72, trust_gate_passed=false

Client: [Shows warning badge]
        "⚠️ Data quality below threshold (72% vs 85% required)"
        "Suggested alternative: customers_verified (95% quality)"

Agent: Calls semantic/validate(asset_id="customers_verified")
       → quality_score=0.95, trust_gate_passed=true

Agent: Proceeds with query
```

## Security Considerations

1. **Trust Threshold Configuration**: Servers MUST allow configuring trust thresholds
2. **Access Control**: Semantic metadata MUST NOT leak information about inaccessible assets
3. **Audit Logging**: All semantic operations SHOULD be logged for compliance
4. **Quality Score Integrity**: Quality scores MUST come from authoritative sources (not user-provided)

## Compatibility

This extension is designed to be:

- **Backward Compatible**: Existing MCP servers work without changes
- **Opt-In**: Servers declare semantic support via capabilities
- **Composable**: Works with other extensions (ext-apps, future extensions)
- **Progressive**: Clients can support semantic features incrementally

## Examples

### Example 1: Discovery Workflow

```typescript
// Agent discovers customer data
const discovery = await mcp.callTool("semantic/discover", {
  search_query: "customer",
  min_quality_score: 0.85
});

// Returns:
{
  "assets": [
    {
      "id": "customers_verified",
      "name": "Verified Customer Master",
      "description": "High-quality customer data",
      "glossary_terms": ["Customer", "Contact"],
      "_meta": {
        "semantic": {
          "governance": {
            "quality_score": 0.95,
            "trust_gate_passed": true
          }
        }
      }
    }
  ]
}
```

### Example 2: Trust Gate Enforcement

```typescript
// Agent validates before querying
const validation = await mcp.callTool("semantic/validate", {
  asset_id: "customers_raw",
  operation: "read"
});

// Returns:
{
  "allowed": false,
  "governance": {
    "quality_score": 0.68,
    "trust_gate_passed": false,
    "failed_rules": [
      {
        "rule_name": "EmailValidity",
        "severity": "ERROR",
        "message": "32% of emails are invalid"
      }
    ]
  },
  "corrective_action": "Use 'customers_verified' instead (quality: 0.95)"
}

// Agent uses alternative asset
```

### Example 3: Query with Metadata

```typescript
// Agent queries with full context
const result = await mcp.callTool("query_data", {
  asset_id: "customers_verified"
});

// Returns:
{
  "data": [...],
  "_meta": {
    "semantic": {
      "asset": {
        "name": "Verified Customer Master",
        "owner": "Data Quality Team",
        "glossary_terms": ["Customer", "Contact"]
      },
      "governance": {
        "quality_score": 0.95,
        "trust_gate_passed": true,
        "last_quality_check": "2024-02-10T06:00:00Z"
      },
      "lineage": {
        "source_systems": ["Salesforce"],
        "last_refresh": "2024-02-10T06:00:00Z"
      }
    }
  }
}
```

### Example 4: Unified Search (Structured + Unstructured)

```typescript
// Agent searches across all data types
const results = await mcp.callTool("semantic/search_unified", {
  query: "customer complaints about billing",
  search_types: ["structured", "unstructured"],
  include_relationships: true
});

// Returns:
{
  "results": [
    {
      "asset": {
        "id": "customer-support-tickets",
        "name": "Customer Support Tickets",
        "asset_type": "document",
        "data_format": "unstructured",
        "content_metadata": {
          "topics": ["billing", "complaints"],
          "extracted_entities": [
            {"entity_type": "product", "value": "Premium Subscription"}
          ]
        }
      },
      "relevance_score": 0.92,
      "match_type": "semantic",
      "matched_content": "Customer complained about unexpected billing charge...",
      "related_assets": [
        {
          "asset_id": "customers",
          "asset_name": "Customer Master Data",
          "relationship_type": "references",
          "relevance_to_query": 0.85
        },
        {
          "asset_id": "billing-transactions",
          "asset_name": "Billing Transactions",
          "relationship_type": "related_to",
          "relevance_to_query": 0.78
        }
      ]
    },
    {
      "asset": {
        "id": "billing-disputes",
        "name": "Billing Disputes Table",
        "asset_type": "table",
        "data_format": "structured",
        "columns": [
          {"name": "customer_id", "data_type": "string"},
          {"name": "dispute_reason", "data_type": "string"},
          {"name": "amount", "data_type": "decimal"}
        ]
      },
      "relevance_score": 0.88,
      "match_type": "keyword",
      "related_assets": [
        {
          "asset_id": "customers",
          "relationship_type": "foreign_key"
        }
      ]
    }
  ],
  "_meta": {
    "semantic": {
      "search_strategy": "hybrid",
      "query_understanding": {
        "detected_entities": ["customer", "billing"],
        "detected_intent": "find_complaints",
        "suggested_refinements": [
          "Filter by date range",
          "Include resolved disputes",
          "Group by product"
        ]
      }
    }
  }
}
```

### Example 5: Relationship Discovery

```typescript
// Agent discovers relationships from a customer asset
const relationships = await mcp.callTool("semantic/discover_relationships", {
  asset_id: "customers",
  max_depth: 2,
  min_strength: 0.7
});

// Returns:
{
  "source_asset": {
    "id": "customers",
    "name": "Customer Master Data",
    "data_format": "structured"
  },
  "relationships": {
    "nodes": [
      {
        "asset_id": "customers",
        "asset_name": "Customer Master Data",
        "asset_type": "table",
        "data_format": "structured",
        "depth": 0
      },
      {
        "asset_id": "transactions",
        "asset_name": "Transaction History",
        "asset_type": "table",
        "data_format": "structured",
        "depth": 1
      },
      {
        "asset_id": "customer-support-tickets",
        "asset_name": "Support Tickets",
        "asset_type": "document",
        "data_format": "unstructured",
        "depth": 1
      },
      {
        "asset_id": "customer-profile-images",
        "asset_name": "Profile Images",
        "asset_type": "image",
        "data_format": "unstructured",
        "depth": 1
      },
      {
        "asset_id": "products",
        "asset_name": "Product Catalog",
        "asset_type": "table",
        "data_format": "structured",
        "depth": 2
      }
    ],
    "edges": [
      {
        "source_id": "customers",
        "target_id": "transactions",
        "relationship_type": "foreign_key",
        "strength": 1.0,
        "description": "Customer purchases"
      },
      {
        "source_id": "customers",
        "target_id": "customer-support-tickets",
        "relationship_type": "references",
        "strength": 0.95,
        "description": "Support history linked by customer_id extraction"
      },
      {
        "source_id": "customers",
        "target_id": "customer-profile-images",
        "relationship_type": "contains",
        "strength": 1.0,
        "description": "Profile photos"
      },
      {
        "source_id": "transactions",
        "target_id": "products",
        "relationship_type": "foreign_key",
        "strength": 1.0,
        "description": "Products purchased"
      }
    ]
  },
  "_meta": {
    "semantic": {
      "graph_metadata": {
        "total_nodes": 5,
        "total_edges": 4,
        "max_depth_reached": 2
      }
    }
  }
}
```

### Example 6: Multi-Asset Query with Relationships

```typescript
// Agent wants customer data with related support tickets
const template = await mcp.callTool("semantic/query_template", {
  asset_id: "customers",
  include_related: true,
  relationship_depth: 1
});

// Returns:
{
  "template": {
    "query_type": "hybrid",
    "query": "SELECT c.*, t.ticket_summary FROM customers c",
    "joined_assets": [
      {
        "asset_id": "customer-support-tickets",
        "asset_name": "Support Tickets",
        "relationship_type": "references",
        "semantic_similarity": 0.95
      }
    ],
    "execution_note": "Execute SQL via Athena MCP, then retrieve related documents via vector search"
  },
  "asset": {
    "id": "customers",
    "name": "Customer Master Data",
    "data_format": "structured",
    "relationships": [
      {
        "relationship_type": "references",
        "target_asset_id": "customer-support-tickets",
        "relationship_description": "Support history"
      }
    ]
  },
  "governance": {
    "quality_score": 0.95,
    "trust_gate_passed": true
  }
}
```

### Example 7: Quality Assessment Across Data Types

```typescript
// Agent validates quality for unstructured data
const validation = await mcp.callTool("semantic/validate", {
  asset_id: "customer-support-tickets",
  operation: "read"
});

// Returns:
{
  "allowed": true,
  "governance": {
    "quality_score": 0.88,
    "trust_gate_passed": true,
    "rules_evaluated": 8,
    "rules_passed": 7,
    "failed_rules": [
      {
        "rule_name": "EntityExtractionCompleteness",
        "rule_type": "completeness",
        "severity": "WARNING",
        "message": "12% of documents missing customer_id extraction",
        "affected_percentage": 0.12
      }
    ],
    "last_quality_check": "2024-02-10T08:00:00Z"
  },
  "_meta": {
    "semantic": {
      "quality_dimensions": {
        "content_completeness": 0.92,
        "entity_extraction_accuracy": 0.88,
        "topic_classification_confidence": 0.95,
        "embedding_quality": 0.90
      }
    }
  }
}
```

## Comparison to MCP Apps

| Aspect | MCP Apps (ext-apps) | MCP Semantic (ext-semantic) |
|--------|---------------------|----------------------------|
| **Purpose** | Add UI capabilities | Add governance capabilities |
| **Primitives** | UI resources, postMessage | Semantic metadata, trust gates |
| **Use Case** | Interactive visualizations | Governed data access |
| **Client Impact** | Render iframes | Display governance warnings |
| **Server Impact** | Serve HTML/JS | Include metadata in responses |
| **Composability** | Works with tools | Works with tools |

Both extensions follow the same pattern:
1. Declare capability in server
2. Add metadata to responses (`_meta.ui` vs `_meta.semantic`)
3. Define standard interfaces
4. Clients opt-in to support

## Future Enhancements

### Phase 2: Semantic Metrics
- Standardize metric definitions (KPIs, calculations)
- Metric lineage and dependencies
- Metric quality scores

### Phase 3: Semantic Relationships
- Standardize entity relationships (foreign keys, joins)
- Automatic join path discovery
- Relationship quality assessment

### Phase 4: Natural Language Queries
- Standardize NL → SQL translation metadata
- Query explanation and reasoning
- Ambiguity resolution

## References

- [Model Context Protocol Specification](https://spec.modelcontextprotocol.io/)
- [MCP Apps Extension](https://github.com/modelcontextprotocol/ext-apps)
- [Governed-Truth MCP Server](https://github.com/your-org/governed-truth-mcp)

## Acknowledgements

This extension builds on concepts from:
- Data mesh and semantic layer architectures
- Data quality frameworks (Great Expectations, Soda, etc.)
- Data governance platforms (Collibra, Alation, etc.)
- AWS DataZone, Glue Data Quality, and similar services

## License

This specification is released under the MIT License.
