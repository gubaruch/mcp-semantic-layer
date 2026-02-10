# Governed-Truth Semantic Layer Architecture

## Overview

The Governed-Truth MCP Server is a **semantic layer** that provides business context and governance metadata. It does NOT execute queries - that responsibility is delegated to AWS data processing MCP servers.

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    AI AGENT (Claude)                        │
│              "Show me customer revenue data"                │
└──────┬──────────────────────────────────────────┬───────────┘
       │                                          │
       │ 1. Discover & Validate                  │ 3. Execute Query
       ▼                                          ▼
┌─────────────────────────┐          ┌─────────────────────────┐
│  GOVERNED-TRUTH MCP     │          │  AWS DATA PROCESSING    │
│  (Semantic Layer)       │          │  MCP SERVER             │
│                         │          │                         │
│  Tools:                 │          │  Tools:                 │
│  • discover_assets()    │          │  • athena_query()       │
│  • get_asset_metadata() │          │  • get_results()        │
│  • validate_query_      │          │                         │
│    access()             │          │                         │
│  • get_query_template() │          │                         │
│                         │          │                         │
│  Returns:               │          │  Returns:               │
│  - Business context     │          │  - Raw query results    │
│  - Quality score        │          │                         │
│  - Trust gate status    │          │                         │
│  - SQL template         │          │                         │
└─────────────────────────┘          └─────────────────────────┘
       │                                          │
       │ DataZone + Glue                         │ Athena
       ▼                                          ▼
┌─────────────────────────────────────────────────────────────┐
│                    AWS SERVICES                             │
│  DataZone Catalog → Glue Catalog → Athena → S3            │
└─────────────────────────────────────────────────────────────┘
```

## Separation of Concerns

### Governed-Truth MCP (Semantic Layer)
**Responsibilities:**
- Discover assets by business terms (DataZone catalog)
- Provide business metadata (descriptions, glossary, owners)
- Assess data quality (Trust Gate)
- Generate SQL templates

**Does NOT:**
- Execute queries
- Return actual data

### AWS Data Processing MCP
**Responsibilities:**
- Execute SQL queries (Athena)
- Return query results
- Handle query lifecycle

**Does NOT:**
- Understand business context
- Enforce governance

### AI Agent
**Responsibilities:**
- Discover data via Semantic Layer
- Validate quality via Trust Gate
- Execute queries via AWS Data Processing MCP
- Combine results with business context

## Agent Workflow

```python
# Step 1: Discover available data
assets = governed_truth_mcp.discover_assets(search_query="customer revenue")

# Step 2: Pick a relevant asset
customer_asset = assets["assets"][0]  # customers_good

# Step 3: Validate quality (Trust Gate)
validation = governed_truth_mcp.validate_query_access(
    asset_id=customer_asset["asset_id"]
)

if not validation["allowed"]:
    # Quality too low, find alternative
    print(f"Blocked: {validation['corrective_action']}")
    exit()

# Step 4: Get SQL template
template = governed_truth_mcp.get_query_template(
    asset_id=customer_asset["asset_id"]
)

# Step 5: Execute query via AWS Data Processing MCP
results = aws_data_processing_mcp.athena_query(
    query=template["suggested_query"],
    database=template["database"]
)

# Step 6: Combine results with business context
response = {
    "data": results,
    "business_context": customer_asset,
    "quality_score": validation["quality_score"],
}
```

## Benefits of This Architecture

### 1. Separation of Concerns
- **Semantic Layer**: Business logic and governance
- **Data Processing**: Query execution
- **Agent**: Decision making

### 2. Flexibility
- Can use different query engines (Athena, Redshift, Spark)
- Semantic layer can be used without querying
- Agent has full control over query execution

### 3. Governance
- Trust Gate enforced before query execution
- Quality checks happen at semantic layer
- Agent cannot bypass governance

### 4. Reusability
- Semantic layer can serve multiple agents
- Query templates can be reused
- Business metadata is centralized

## MCP Tools

### Governed-Truth MCP (Semantic Layer)

#### `discover_assets(search_query, database)`
Discover data assets by business terms.

**Returns:**
- List of assets with business metadata
- Quality assessments for each asset
- Glossary terms and descriptions

**Example:**
```python
result = discover_assets(search_query="customer")
# Returns: customers_good (TRUSTED), customers_bad (UNSAFE)
```

#### `get_asset_metadata(asset_id)`
Get complete business metadata for a specific asset.

**Returns:**
- Business description
- Glossary terms
- Owner information
- Quality assessment
- Usage tips

#### `validate_query_access(asset_id)`
Check if query access should be allowed (Trust Gate).

**Returns:**
- `allowed`: True/False
- `quality_score`: Current score
- `failed_rules`: Quality issues
- `corrective_action`: What to do if blocked

**Example:**
```python
validation = validate_query_access(asset_id="abc123")
if validation["allowed"]:
    # Safe to query
else:
    # Quality too low
    print(validation["corrective_action"])
```

#### `get_query_template(asset_id)`
Generate SQL query template for an asset.

**Returns:**
- `suggested_query`: Ready-to-use SQL
- `database`: Database name
- `table`: Table name
- `available_columns`: Column list with types
- `sample_filters`: Example WHERE clauses

**Example:**
```python
template = get_query_template(asset_id="abc123")
# Execute via AWS Data Processing MCP:
# athena_mcp.execute_query(query=template["suggested_query"])
```

### AWS Data Processing MCP

#### `athena_query(query, database)`
Execute SQL query on Athena.

**Returns:**
- Query execution ID
- Query results
- Execution time

## Trust Gate Pattern

The Trust Gate is enforced at the semantic layer:

1. **Agent discovers assets** → Gets quality scores
2. **Agent validates access** → Trust Gate checks quality >= 0.85
3. **If PASSED** → Agent gets SQL template and executes via AWS Data Processing MCP
4. **If BLOCKED** → Agent receives corrective action, finds alternative data

**Key Point:** The semantic layer provides the governance decision, but the agent is responsible for respecting it.

## File Structure

```
governed-truth-mcp/
├── server.py                    # MCP tool definitions (thin wrapper)
├── orchestrator_semantic.py     # Semantic layer business logic
├── orchestrator.py              # Legacy (query execution included)
├── .env                         # Configuration
├── ARCHITECTURE.md              # This file
└── SEMANTIC_LAYER_CONCEPT.md    # Detailed concept documentation
```

## Configuration

```bash
# .env
AWS_REGION=us-east-1
DATAZONE_DOMAIN_ID=dzd-4znmzkk7waztbb
TRUST_GATE_THRESHOLD=0.85
```

## Running the Server

```bash
# Start the semantic layer MCP server
python server.py
```

## Integration with AWS Data Processing MCP

The agent needs access to both MCP servers:

```json
{
  "mcpServers": {
    "governed-truth": {
      "command": "python",
      "args": ["/path/to/governed-truth-mcp/server.py"]
    },
    "aws-data-processing": {
      "command": "uvx",
      "args": ["aws-data-processing-mcp-server"]
    }
  }
}
```

## Success Criteria

A successful semantic layer implementation:

1. ✅ Provides business metadata without executing queries
2. ✅ Enforces Trust Gate before query execution
3. ✅ Generates SQL templates for query engines
4. ✅ Agents discover data by business terms
5. ✅ Quality checks happen automatically
6. ✅ Low-quality data is blocked, not just flagged

## Future Enhancements

### Semantic Metrics
Pre-defined business metrics that combine multiple tables:

```python
metric = get_metric("customer_lifetime_value")
# Returns SQL template that joins customers + transactions
```

### Semantic Relationships
Automatic join generation based on relationships:

```python
template = get_query_template(
    asset_id="customers",
    include_related=["transactions", "products"]
)
# Returns SQL with automatic joins
```

### Natural Language Queries
Translate business questions to SQL:

```python
template = get_query_template(
    natural_query="top 10 customers by revenue in 2024"
)
# Returns SQL: SELECT ... FROM customers JOIN transactions ...
```
