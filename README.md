# AWS Governed-Truth MCP Server

A **Logic-First** MCP server that prevents Agentic Hallucination by merging Business Intent (DataZone) with Physical Truth (Glue).

## Core Principles

1. **Atomic Truth:** Tools never return raw data without accompanying metadata from DataZone and Glue
2. **Trust Gate:** If Glue Data Quality Score < 0.85, the tool returns an `UNSAFE_DATA` exception
3. **Headless Logic:** Structured JSON output for LLM reasoning (no UI)
4. **AWS Native:** Uses only boto3 for DataZone, Glue, and Athena

## Installation

```bash
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your AWS configuration
```

## Configuration

Create a `.env` file with:

```env
AWS_REGION=us-east-1
DATAZONE_DOMAIN_ID=dzd_xxxxxxxxxx
ATHENA_WORKGROUP=primary
ATHENA_OUTPUT_LOCATION=s3://your-bucket/athena-results/
TRUST_GATE_THRESHOLD=0.85
```

## Tools

### `query_governed_data`

Query data from a governed DataZone asset with full validation pipeline:

1. Verifies DataZone subscription authorization
2. Checks Glue Data Quality score meets threshold
3. Returns data with full business context

**Input:**
- `asset_id`: DataZone asset identifier
- `filters`: Optional list of filter conditions

**Output:** Data + asset context + quality assessment

### `get_asset_context`

Search DataZone for assets and retrieve business context:

- Business descriptions and owners
- Glossary terms
- Usage tips

**Input:**
- `search_query`: Text to search
- `max_results`: Maximum results (default: 10)

### `check_data_quality`

Pre-flight check of data quality without querying:

- Overall quality score
- Individual rule results
- Pass/fail status against threshold

### `get_subscription_status`

Check DataZone subscription authorization:

- Verify access before querying
- Get corrective action if not subscribed

## Error Handling

All errors return structured JSON with:

```json
{
  "error": true,
  "error_code": "UNSAFE_DATA",
  "message": "Data quality score (0.72) is below trust threshold (0.85)",
  "quality_score": 0.72,
  "failed_rules": [...],
  "corrective_action": "Review and remediate data quality issues..."
}
```

## Running the Server

### MCP Server

```bash
python server.py
```

Or with MCP:

```bash
mcp run server.py
```

### Interactive Web UI (Recommended for Testing)

**Agent Flow UI** - See the complete end-to-end workflow:

```bash
python dashboard/agent_flow_ui.py
```

Then open http://localhost:5002

This UI shows:
1. 🤖 Agent analyzes question
2. 🔍 Semantic Layer: Discover assets
3. 🎯 Agent selects best asset
4. 🔒 Semantic Layer: Trust Gate validation
5. 📝 Semantic Layer: Get SQL template
6. ⚡ AWS Data Processing: Execute query
7. 🎨 Agent: Combine results with business context
8. ✅ Agent: Return governed results

See [dashboard/README.md](dashboard/README.md) for more details.

## Architecture

```
┌─────────────────┐     ┌──────────────────┐     ┌─────────────────┐
│   MCP Client    │────▶│  server.py       │────▶│ orchestrator.py │
│   (Claude)      │◀────│  (FastMCP tools) │◀────│ (Business Logic)│
└─────────────────┘     └──────────────────┘     └────────┬────────┘
                                                          │
                        ┌─────────────────────────────────┼─────────────────────────────────┐
                        │                                 │                                 │
                        ▼                                 ▼                                 ▼
               ┌─────────────────┐             ┌─────────────────┐             ┌─────────────────┐
               │  AWS DataZone   │             │   AWS Glue      │             │   AWS Athena    │
               │  (Business      │             │   (Data Quality │             │   (Query        │
               │   Context)      │             │    Scores)      │             │    Execution)   │
               └─────────────────┘             └─────────────────┘             └─────────────────┘
```

## IAM Permissions Required

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "datazone:GetAsset",
        "datazone:ListSubscriptions",
        "datazone:GetTimeSeriesDataPoint",
        "datazone:Search"
      ],
      "Resource": "*"
    },
    {
      "Effect": "Allow",
      "Action": [
        "athena:StartQueryExecution",
        "athena:GetQueryExecution",
        "athena:GetQueryResults"
      ],
      "Resource": "*"
    },
    {
      "Effect": "Allow",
      "Action": [
        "s3:GetBucketLocation",
        "s3:GetObject",
        "s3:PutObject"
      ],
      "Resource": [
        "arn:aws:s3:::your-athena-results-bucket",
        "arn:aws:s3:::your-athena-results-bucket/*"
      ]
    }
  ]
}
```

## Demo Deployment

The `samples/` directory contains everything needed to deploy a complete end-to-end demo:

### Quick Start

```bash
# Deploy infrastructure and sample data
python samples/deploy.py --stack-name governed-truth-demo --region us-east-1

# Run test scenarios with mock data (no AWS required)
python samples/tests/test_scenarios.py --mock

# Run test scenarios against live AWS
python samples/tests/test_scenarios.py
```

### Sample Data

| Dataset | Description | Quality |
|---------|-------------|---------|
| `customers_good.csv` | Clean customer data | 95% (PASS) |
| `customers_bad.csv` | Data with quality issues | 62% (FAIL) |
| `transactions.csv` | Transaction records | 92% (PASS) |
| `products.csv` | Product catalog | 98% (PASS) |

### Infrastructure

The CloudFormation template (`samples/infrastructure/cloudformation.yaml`) creates:

- **S3 Buckets**: Data storage and Athena results
- **Glue Database**: `governed_truth_db` with 4 tables
- **Athena Workgroup**: Query execution environment
- **IAM Role**: MCP server permissions

### Data Quality Rulesets

Pre-configured Glue DQ rules (`samples/infrastructure/glue_dq_rulesets.json`):

- Completeness checks (no nulls in required fields)
- Uniqueness checks (primary key validation)
- Validity checks (enum values, date ranges)
- Referential integrity (foreign key relationships)

### Test Scenarios

```bash
# Individual scenarios
python samples/tests/test_scenarios.py --scenario trust_gate_pass
python samples/tests/test_scenarios.py --scenario trust_gate_fail
python samples/tests/test_scenarios.py --scenario asset_discovery
python samples/tests/test_scenarios.py --scenario atomic_truth
```

| Scenario | Description | Expected Result |
|----------|-------------|-----------------|
| `trust_gate_pass` | Query high-quality data | SUCCESS with data |
| `trust_gate_fail` | Query low-quality data | BLOCKED with details |
| `asset_discovery` | Search business context | Asset list returned |
| `preflight_check` | Check quality before query | Quality scores |
| `subscription` | Verify access rights | Authorization status |
| `atomic_truth` | Full metadata demo | Data + context |

### DataZone Setup (Manual)

After CloudFormation deployment, manually configure DataZone:

1. Create domain: `governed-truth-domain`
2. Create project and add Glue data source
3. Publish tables as assets
4. Configure glossary terms
5. Update `.env` with Domain ID
