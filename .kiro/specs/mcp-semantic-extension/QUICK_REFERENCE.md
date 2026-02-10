# MCP Semantic Layer Extension - Quick Reference

## Standard Tools (v0.1.0)

### `semantic/discover`
**Purpose**: Find assets by business terms  
**Input**: `search_query`, `glossary_terms`, `min_quality_score`, `asset_types`  
**Output**: List of assets with metadata + quality assessment  
**Use When**: Agent needs to find data without knowing technical names

### `semantic/validate`
**Purpose**: Trust gate - check if data quality meets threshold  
**Input**: `asset_id`, `operation`  
**Output**: `allowed` (boolean) + governance metadata + corrective action  
**Use When**: Before querying data (prevent hallucinations)

### `semantic/get_metadata`
**Purpose**: Get complete business context for an asset  
**Input**: `asset_id`, `include_lineage`, `include_quality_history`  
**Output**: Full asset metadata + governance + lineage  
**Use When**: Agent needs to understand what data represents

### `semantic/query_template`
**Purpose**: Get query template/plan (NOT execution)  
**Input**: `asset_id`, `columns`, `filters`, `include_related`  
**Output**: SQL template or query plan + execution notes  
**Use When**: Agent ready to query via data processing MCP

### `semantic/discover_relationships`
**Purpose**: Find related assets (graph traversal)  
**Input**: `asset_id`, `relationship_types`, `max_depth`, `min_strength`  
**Output**: Relationship graph (nodes + edges)  
**Use When**: Agent needs to understand data connections

### `semantic/search_unified`
**Purpose**: Search across all data types (hybrid search)  
**Input**: `query`, `search_types`, `asset_types`, `include_relationships`  
**Output**: Unified results with relevance scores  
**Use When**: Agent doesn't know which assets to use

## Data Types

### SemanticAsset
- `id`, `name`, `description`
- `asset_type`: table | view | document
- `data_format`: structured | unstructured
- `glossary_terms`: Business concepts
- `columns`: For structured data
- `content_metadata`: For unstructured data
- `relationships`: Links to other assets

### GovernanceMetadata
- `quality_score`: 0.0 to 1.0
- `trust_gate_passed`: boolean
- `failed_rules`: List of quality issues
- `access_level`: GRANTED | DENIED

### AssetRelationship
- `relationship_type`: foreign_key | references | derived_from | contains | related_to
- `target_asset_id`: Related asset
- `relationship_strength`: 0.0 to 1.0
- `source_columns` / `target_columns`: For FK relationships

## Typical Agent Workflow

```
1. Discovery
   agent → semantic/discover(search_query="customer")
   ← List of customer-related assets

2. Validation
   agent → semantic/validate(asset_id="customers_main")
   ← allowed=true, quality_score=0.95

3. Get Template
   agent → semantic/query_template(asset_id="customers_main")
   ← SQL template + execution notes

4. Execute (via other MCP)
   agent → athena_mcp.execute_query(query=template.sql)
   ← Query results

5. (Optional) Discover Relationships
   agent → semantic/discover_relationships(asset_id="customers_main")
   ← Graph showing transactions, support tickets, etc.
```

## Error Codes

- `semantic/trust_gate_failed`: Quality below threshold
- `semantic/access_denied`: No permission to access
- `semantic/asset_not_found`: Asset doesn't exist
- `semantic/quality_below_threshold`: Same as trust_gate_failed
- `semantic/validation_required`: Must call validate before querying

## Capability Declaration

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
        "relationships": true,
        "unified_search": true,
        "unstructured_data": true
      },
      "trust_threshold": 0.85,
      "supported_data_formats": ["structured", "unstructured"],
      "supported_asset_types": ["table", "view", "document"]
    }
  }
}
```

## Response Format

All tools return `_meta.semantic`:

```json
{
  "data": [...],
  "_meta": {
    "semantic": {
      "asset": { ... },
      "governance": { ... },
      "lineage": { ... }
    }
  }
}
```

## Quality Assessment

### Structured Data
- Completeness (no nulls)
- Uniqueness (PK validation)
- Validity (enum values, ranges)
- Consistency (referential integrity)

### Unstructured Data (v0.1.0)
- File exists and readable
- Valid format (PDF, TXT, etc.)
- Reasonable file size
- Metadata present

## Relationship Types

| Type | Description | Example |
|------|-------------|---------|
| `foreign_key` | Database FK | customers.id → orders.customer_id |
| `references` | Logical reference | customer_id in table → customer_id in document |
| `derived_from` | Data lineage | aggregated_sales ← raw_transactions |
| `contains` | Hierarchical | customer_folder → customer_documents |
| `related_to` | Semantic similarity | support_ticket ↔ similar_ticket |

## Performance Targets

- Discovery: < 2 seconds
- Validation: < 500ms
- Relationships (depth 2): < 3 seconds
- Unified search: < 5 seconds

## Limitations (v0.1.0)

- Optimized for < 1,000 assets
- Documents only (no images/video)
- No caching
- No trust gate bypass
- English only
- Basic unstructured quality checks
