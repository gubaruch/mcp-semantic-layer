# MCP Semantic Layer Extension - Reference Implementation

A formal MCP protocol extension that standardizes semantic layer capabilities for AI agents, supporting structured data, unstructured data, and their relationships with built-in governance.

## Overview

This is the reference implementation of the MCP Semantic Layer Extension (ext-semantic), providing:

- **Unified Data Model**: Handle structured (tables/views) and unstructured (documents) data uniformly
- **Trust Gate**: Protocol-level governance enforcement with quality thresholds
- **Business-First API**: Agents think in business terms, not technical terms
- **Relationship Discovery**: Automatic discovery of data relationships (FK + semantic)
- **AWS Reference Implementation**: Production-ready implementation using AWS Glue, S3, Textract, Comprehend

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    MCP Client                           │
└────────────────────┬────────────────────────────────────┘
                     │ MCP Protocol
┌────────────────────▼────────────────────────────────────┐
│              MCP Server (FastMCP)                       │
│  ┌──────────────────────────────────────────────────┐  │
│  │         Semantic Layer Extension                 │  │
│  │                                                  │  │
│  │  • Discovery Engine                             │  │
│  │  • Quality Assessment Framework                 │  │
│  │  • Trust Gate Enforcer                          │  │
│  │  • Relationship Discovery Engine                │  │
│  │  • Unified Search Coordinator                   │  │
│  └──────────────────┬───────────────────────────────┘  │
└─────────────────────┼──────────────────────────────────┘
                      │
┌─────────────────────▼──────────────────────────────────┐
│         Backend Abstraction Layer                      │
│                                                        │
│  • IStructuredDataHandler                             │
│  • IUnstructuredDataHandler                           │
│  • IRelationshipHandler                               │
└─────────────────────┬──────────────────────────────────┘
                      │
┌─────────────────────▼──────────────────────────────────┐
│         AWS Reference Implementation                   │
│                                                        │
│  • GlueStructuredHandler                              │
│  • S3UnstructuredHandler                              │
│  • AWSRelationshipHandler                             │
└────────────────────────────────────────────────────────┘
```

## Installation

```bash
pip install -r requirements.txt
```

## Configuration

Set environment variables:

```bash
# AWS Configuration
export AWS_REGION=us-east-1
export GLUE_CATALOG_ID=123456789012
export S3_BUCKET=my-semantic-layer-bucket

# Optional
export DATAZONE_DOMAIN_ID=dzd_xxxxx
export TRUST_THRESHOLD=0.85
export ENABLE_VECTOR_SEARCH=false
```

Or use `.env` file:

```
AWS_REGION=us-east-1
GLUE_CATALOG_ID=123456789012
S3_BUCKET=my-semantic-layer-bucket
TRUST_THRESHOLD=0.85
```

## Usage

### Start the MCP Server

```bash
python semantic_layer_server.py
```

### Test the Implementation

```bash
python test_semantic_server.py
```

## Standard Tools

### semantic/discover

Discover assets by business terms:

```python
{
  "search_query": "customer revenue",
  "glossary_terms": ["Customer", "Revenue"],
  "min_quality_score": 0.85,
  "asset_types": ["table", "view"]
}
```

### semantic/validate

Validate access and quality before querying:

```python
{
  "asset_id": "analytics.customers",
  "operation": "read"
}
```

### semantic/query_template

Get query template with business context:

```python
{
  "asset_id": "analytics.customers",
  "columns": ["customer_id", "name", "email"],
  "include_related": true
}
```

### semantic/discover_relationships

Discover relationships between assets:

```python
{
  "asset_id": "analytics.customers",
  "max_depth": 2,
  "min_strength": 0.7
}
```

### semantic/search_unified

Unified search across all data types:

```python
{
  "query": "customer complaints",
  "search_types": ["structured", "unstructured"],
  "include_relationships": true
}
```

## Components

### Core Components

- **AssetDiscoveryEngine**: Orchestrates discovery across data types
- **QualityAssessmentFramework**: Evaluates data quality
- **TrustGateEnforcer**: Enforces quality thresholds
- **RelationshipDiscoveryEngine**: Discovers asset relationships
- **UnifiedSearchCoordinator**: Coordinates unified search

### Backend Handlers

- **GlueStructuredHandler**: AWS Glue Data Catalog integration
- **S3UnstructuredHandler**: S3 document processing with Textract/Comprehend
- **AWSRelationshipHandler**: Relationship discovery using AWS services

## Data Models

### SemanticAsset

Unified model for all asset types:

```python
@dataclass
class SemanticAsset:
    id: str
    name: str
    description: str
    asset_type: str  # table, view, document
    data_format: str  # structured, unstructured
    owner: str
    glossary_terms: List[str]
    governance_metadata: GovernanceMetadata
    relationships: List[AssetRelationship]
```

### GovernanceMetadata

Quality and governance information:

```python
@dataclass
class GovernanceMetadata:
    quality_score: float  # 0.0 to 1.0
    trust_gate_passed: bool
    failed_rules: List[QualityRuleResult]
    quality_dimensions: Dict[str, float]
```

## Development

### Project Structure

```
semantic_layer/
├── __init__.py
├── models/              # Data models
│   ├── asset.py
│   ├── governance.py
│   ├── relationship.py
│   └── config.py
├── backend/             # Backend abstraction
│   ├── __init__.py
│   └── interfaces.py
├── aws/                 # AWS implementation
│   ├── glue_handler.py
│   ├── s3_handler.py
│   └── relationship_handler.py
└── core/                # Core components
    ├── discovery.py
    ├── quality.py
    ├── trust_gate.py
    ├── relationships.py
    └── search.py
```

### Adding New Backend

Implement the three interfaces:

1. `IStructuredDataHandler`
2. `IUnstructuredDataHandler`
3. `IRelationshipHandler`

Example:

```python
class SnowflakeStructuredHandler(IStructuredDataHandler):
    def search_assets(self, ...):
        # Implement using Snowflake API
        pass
```

## Testing

Run the test suite:

```bash
python test_semantic_server.py
```

## Version

**v0.1.0** - Initial implementation

### Features

- ✅ Structured data support (AWS Glue)
- ✅ Unstructured data support (S3 + Textract + Comprehend)
- ✅ Quality assessment (basic rules)
- ✅ Trust gate enforcement
- ✅ Relationship discovery (FK pre-computed)
- ✅ Unified search
- ✅ MCP protocol integration

### Limitations

- Documents only (PDF, TXT, MD, DOCX)
- No vector embeddings (optional)
- No caching
- No trust gate bypass
- English only
- Optimized for <1,000 assets

## License

MIT License

## References

- [MCP Protocol Specification](https://spec.modelcontextprotocol.io/)
- [MCP Semantic Layer Extension Spec](../MCP_SEMANTIC_LAYER_EXTENSION.md)
- [Design Document](../.kiro/specs/mcp-semantic-extension/design.md)
