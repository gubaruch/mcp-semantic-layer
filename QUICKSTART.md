# MCP Semantic Layer - Quick Start Guide

Get the MCP Semantic Layer Extension running in 5 minutes!

## Prerequisites

- Python 3.11+
- AWS Account with:
  - AWS Glue Data Catalog (with at least one database/table)
  - S3 bucket (for unstructured data)
  - IAM permissions for Glue, S3, Textract, Comprehend
- AWS credentials configured (`aws configure` or environment variables)

## Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

## Step 2: Configure Environment

Create `.env` file:

```bash
# Required
AWS_REGION=us-east-1
GLUE_CATALOG_ID=123456789012  # Your AWS account ID
S3_BUCKET=my-documents-bucket

# Optional
TRUST_THRESHOLD=0.85
DATAZONE_DOMAIN_ID=dzd_xxxxx
```

## Step 3: Test the Implementation

```bash
python test_semantic_server.py
```

Expected output:

```
============================================================
MCP Semantic Layer Server - Test Suite
============================================================

=== Testing Asset Discovery ===
Found 5 assets
  - customers (table) - Quality: 1.0
  - transactions (table) - Quality: 1.0
  - products (table) - Quality: 1.0

=== Testing Trust Gate Validation ===
Validating asset: analytics.customers
  Allowed: True
  Quality Score: 1.0
  Trust Gate Passed: True

=== Testing Query Template ===
Generating template for: analytics.customers
  Query Type: sql
  Query: SELECT * FROM analytics.customers

=== Testing Relationship Discovery ===
Discovering relationships for: analytics.customers
  Nodes: 1
  Edges: 0

============================================================
All tests completed!
============================================================
```

## Step 4: Start the MCP Server

```bash
python semantic_layer_server.py
```

The server will start and listen for MCP connections.

## Step 5: Use the Semantic Layer

### Example 1: Discover Assets

```python
# Call semantic/discover tool
{
  "search_query": "customer",
  "min_quality_score": 0.85
}

# Response
{
  "assets": [
    {
      "id": "analytics.customers",
      "name": "customers",
      "description": "Customer master data",
      "asset_type": "table",
      "data_format": "structured",
      "governance_metadata": {
        "quality_score": 0.95,
        "trust_gate_passed": true
      }
    }
  ],
  "total_count": 1
}
```

### Example 2: Validate Before Querying

```python
# Call semantic/validate tool
{
  "asset_id": "analytics.customers",
  "operation": "read"
}

# Response
{
  "allowed": true,
  "governance": {
    "quality_score": 0.95,
    "trust_gate_passed": true,
    "failed_rules": []
  }
}
```

### Example 3: Get Query Template

```python
# Call semantic/query_template tool
{
  "asset_id": "analytics.customers",
  "columns": ["customer_id", "name", "email"],
  "include_related": true
}

# Response
{
  "template": {
    "query": "SELECT customer_id, name, email FROM analytics.customers",
    "query_type": "sql",
    "database": "analytics",
    "table": "customers"
  },
  "execution_note": "Execute SQL query via Athena MCP server"
}
```

## Troubleshooting

### No assets found

**Problem**: `test_semantic_server.py` shows "Found 0 assets"

**Solution**:
1. Verify AWS credentials: `aws sts get-caller-identity`
2. Check Glue catalog has tables: `aws glue get-tables --database-name <db>`
3. Verify `GLUE_CATALOG_ID` matches your AWS account ID

### Permission errors

**Problem**: `AccessDeniedException` or `UnauthorizedOperation`

**Solution**: Add IAM permissions:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "glue:GetDatabase",
        "glue:GetDatabases",
        "glue:GetTable",
        "glue:GetTables",
        "s3:GetObject",
        "s3:ListBucket",
        "textract:DetectDocumentText",
        "comprehend:DetectEntities",
        "comprehend:DetectKeyPhrases"
      ],
      "Resource": "*"
    }
  ]
}
```

### S3 bucket not found

**Problem**: `NoSuchBucket` error

**Solution**:
1. Create S3 bucket: `aws s3 mb s3://my-documents-bucket`
2. Upload sample documents:
   ```bash
   echo "Sample document" > sample.txt
   aws s3 cp sample.txt s3://my-documents-bucket/
   ```

## Next Steps

1. **Read the full documentation**: See `semantic_layer/README.md`
2. **Review the design**: See `.kiro/specs/mcp-semantic-extension/design.md`
3. **Explore the protocol spec**: See `MCP_SEMANTIC_LAYER_EXTENSION.md`
4. **Add your own data**: Configure Glue catalog and S3 bucket with your data
5. **Integrate with MCP clients**: Connect Claude or other MCP clients

## Example Use Cases

### Use Case 1: Data Discovery

Agent wants to find customer data:

```
Agent: "Find customer data"
→ semantic/discover(search_query="customer")
← Returns: customers table, customer_profiles document
```

### Use Case 2: Quality Validation

Agent wants to ensure data quality before analysis:

```
Agent: "Analyze customer revenue"
→ semantic/discover(search_query="customer revenue")
→ semantic/validate(asset_id="analytics.customers")
← Trust gate passes (quality: 0.95)
→ semantic/query_template(asset_id="analytics.customers")
← Returns SQL template
→ Execute via Athena MCP
```

### Use Case 3: Relationship Discovery

Agent wants to understand data connections:

```
Agent: "Show me related data for customers"
→ semantic/discover_relationships(asset_id="analytics.customers")
← Returns: transactions (FK), support_tickets (references)
```

## Support

For issues or questions:
- Check the design document: `.kiro/specs/mcp-semantic-extension/design.md`
- Review requirements: `.kiro/specs/mcp-semantic-extension/requirements.md`
- See protocol spec: `MCP_SEMANTIC_LAYER_EXTENSION.md`

## What's Next?

Phase 3-5 implementation:
- Advanced relationship discovery (semantic via embeddings)
- Cross-format relationships (structured ↔ unstructured)
- Enhanced quality metrics
- Performance optimization
- Community feedback integration

Happy coding! 🚀
