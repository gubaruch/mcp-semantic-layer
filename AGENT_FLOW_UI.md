# Agent Flow UI - Complete Documentation

## Overview

The Agent Flow UI is an interactive web application that visualizes the complete end-to-end workflow of the AWS Semantic Layer MCP Server. It demonstrates how an AI agent discovers, validates, and queries governed data through the semantic layer pattern.

## Why This Matters

Traditional data access:
```
Agent → SQL → Hope for the best
```

Semantic Layer approach:
```
Agent → Semantic Layer (discover + validate) → AWS Data Processing (execute) → Governed results
```

The UI shows this workflow in real-time, step-by-step.

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    AGENT FLOW UI                            │
│              http://localhost:5002                          │
└──────┬──────────────────────────────────────────┬───────────┘
       │                                          │
       │ Semantic Layer API                      │ Query Execution
       ▼                                          ▼
┌─────────────────────────┐          ┌─────────────────────────┐
│  orchestrator_semantic  │          │  boto3 Athena Client    │
│  (Business Logic)       │          │  (Query Execution)      │
│                         │          │                         │
│  • discover_assets()    │          │  • start_query_exec()   │
│  • validate_access()    │          │  • get_query_results()  │
│  • get_template()       │          │                         │
└─────────────────────────┘          └─────────────────────────┘
       │                                          │
       │ DataZone + Glue                         │ Athena
       ▼                                          ▼
┌─────────────────────────────────────────────────────────────┐
│                    AWS SERVICES                             │
│  DataZone Catalog → Glue Catalog → Athena → S3            │
└─────────────────────────────────────────────────────────────┘
```

## The 8-Step Workflow

### Step 1: Agent Analyzes Question
**What happens:** Agent receives user question and identifies data requirements

**Example:**
```
Question: "Show me customer revenue data"
Agent thinks: "I need customer data for revenue analysis"
```

### Step 2: Semantic Layer - Discover Assets
**What happens:** Agent calls `discover_assets(search_query="customer")`

**Returns:**
```json
{
  "assets": [
    {
      "asset_id": "customers_good",
      "name": "High-Quality Customer Data",
      "quality_score": 0.95,
      "quality_status": "TRUSTED",
      "glossary_terms": ["Customer", "Demographics", "Master Data"]
    },
    {
      "asset_id": "customers_bad",
      "name": "Customer Data (Quality Issues)",
      "quality_score": 0.62,
      "quality_status": "UNSAFE",
      "glossary_terms": ["Customer", "Data Quality Issues"]
    }
  ]
}
```

**Key Point:** Agent discovers data by business terms, not table names.

### Step 3: Agent Selects Asset
**What happens:** Agent picks the best asset based on quality and relevance

**Logic:**
```python
# Filter for trusted assets
trusted_assets = [a for a in assets if a.quality_assessment.passed]

# Pick the most relevant
chosen_asset = trusted_assets[0]  # customers_good
```

### Step 4: Semantic Layer - Trust Gate Validation
**What happens:** Agent calls `validate_query_access(asset_id="customers_good")`

**Returns (PASS):**
```json
{
  "allowed": true,
  "quality_score": 0.95,
  "trust_threshold": 0.85,
  "message": "Data quality meets trust threshold. Safe to query."
}
```

**Returns (BLOCK):**
```json
{
  "allowed": false,
  "quality_score": 0.62,
  "trust_threshold": 0.85,
  "failed_rules": [
    {"rule": "Completeness check on email", "result": "FAIL"},
    {"rule": "Validity check on phone", "result": "FAIL"}
  ],
  "corrective_action": "Use customers_good table instead"
}
```

**Key Point:** Trust Gate blocks low-quality data BEFORE query execution.

### Step 5: Semantic Layer - Get SQL Template
**What happens:** Agent calls `get_query_template(asset_id="customers_good")`

**Returns:**
```json
{
  "database": "governed_truth_db",
  "table": "customers_good",
  "suggested_query": "SELECT customer_id, name, email, city, state FROM governed_truth_db.customers_good LIMIT 100",
  "available_columns": [
    {"name": "customer_id", "type": "string"},
    {"name": "name", "type": "string"},
    {"name": "email", "type": "string"}
  ],
  "sample_filters": [
    {"example": "WHERE state = 'CA'", "description": "Filter by state"}
  ]
}
```

**Key Point:** Semantic layer provides SQL template, but does NOT execute it.

### Step 6: AWS Data Processing - Execute Query
**What happens:** Agent executes SQL via Athena (simulating AWS Data Processing MCP)

**Code:**
```python
query_execution_id = athena.start_query_execution(
    QueryString=template.suggested_query,
    QueryExecutionContext={'Database': template.database},
    WorkGroup='primary'
)

# Wait for completion
results = athena.get_query_results(QueryExecutionId=query_execution_id)
```

**Returns:**
```json
{
  "query_id": "abc123-def456",
  "row_count": 50,
  "sample_data": [
    {"customer_id": "C001", "name": "John Doe", "email": "john@example.com"},
    {"customer_id": "C002", "name": "Jane Smith", "email": "jane@example.com"}
  ]
}
```

**Key Point:** Query execution is separate from semantic layer.

### Step 7: Agent - Combine Results with Business Context
**What happens:** Agent enriches query results with business metadata

**Combines:**
- Raw data (from Athena)
- Business description (from semantic layer)
- Glossary terms (from DataZone)
- Quality score (from Trust Gate)
- Owner information (from DataZone)

**Result:**
```json
{
  "data": [...],
  "business_context": {
    "name": "High-Quality Customer Data",
    "description": "Clean customer master data with complete demographics",
    "glossary_terms": ["Customer", "Demographics", "Master Data"],
    "owner": "Data Engineering Team",
    "quality_score": 0.95
  },
  "governance": {
    "trust_gate": "PASSED",
    "quality_threshold": 0.85,
    "audit_trail": "abc123-def456"
  }
}
```

**Key Point:** Results include full business context, not just raw data.

### Step 8: Agent - Return Governed Results
**What happens:** Agent returns final response to user

**Response:**
```
Here's the customer revenue data you requested:

✅ Data Source: High-Quality Customer Data
📊 Quality Score: 0.95 (TRUSTED)
🔒 Governance: Trust Gate PASSED
📝 Description: Clean customer master data with complete demographics
🏷️ Business Terms: Customer, Demographics, Master Data

[Data table with 50 rows...]

This data has been validated for quality and is safe for analysis.
```

## UI Features

### Real-Time Step Visualization
- Each step animates as it executes
- Status indicators: Running → Success/Error/Warning
- Detailed information for each step
- JSON data display for technical details

### Trust Gate Visualization
- ✅ Green for PASSED (quality ≥ 0.85)
- ❌ Red for BLOCKED (quality < 0.85)
- Shows failed rules and corrective actions

### Execution Summary
- Question asked
- Asset used
- Quality score
- Trust Gate status
- Rows returned

### Sample Questions
Pre-loaded questions to test different scenarios:
1. "Show me customer revenue data" - Happy path
2. "What are the top customers by purchase amount?" - Multi-table
3. "Analyze customer demographics" - Trust Gate blocking

## Running the UI

### Start the Server

```bash
cd governed-truth-mcp
python dashboard/agent_flow_ui.py
```

### Open in Browser

Navigate to: http://localhost:5002

### Try a Question

1. Enter a question (or click a sample question)
2. Click "🚀 Execute Agent Flow"
3. Watch the workflow execute step-by-step
4. Review the execution summary

## What You'll Learn

### 1. Semantic Layer Pattern
- How agents discover data by business terms
- How business metadata guides data selection
- How governance is enforced before execution

### 2. Trust Gate in Action
- See quality validation in real-time
- Understand why low-quality data is blocked
- Learn how to find alternative data sources

### 3. Separation of Concerns
- Semantic layer provides metadata and governance
- AWS Data Processing executes queries
- Agent orchestrates both

### 4. Business Context Enrichment
- Raw data alone is not enough
- Business metadata adds meaning
- Quality scores build trust

## Technical Details

### Backend (agent_flow_ui.py)

**Framework:** Flask

**Key Functions:**
- `/api/agent/ask` - Main workflow endpoint
- `/api/config` - Configuration info

**Workflow Implementation:**
```python
# 1. Discover assets
assets = semantic_layer.discover_assets(search_query="customer")

# 2. Select best asset
chosen_asset = [a for a in assets if a.quality_assessment.passed][0]

# 3. Validate quality
validation = semantic_layer.validate_query_access(chosen_asset.asset_id)

# 4. Get SQL template
template = semantic_layer.get_query_template(chosen_asset.asset_id)

# 5. Execute query
query_id = athena.start_query_execution(QueryString=template.suggested_query)
results = athena.get_query_results(QueryExecutionId=query_id)

# 6. Combine with business context
response = {
    "data": results,
    "business_context": chosen_asset,
    "governance": validation
}
```

### Frontend (agent_flow.html)

**Technologies:**
- HTML5
- CSS3 (animations, gradients)
- Vanilla JavaScript (no frameworks)

**Key Features:**
- Responsive design
- Animated step transitions
- Real-time status updates
- JSON data display

## Troubleshooting

### UI shows "No data showing"
**Cause:** CloudFormation stack not deployed or Glue tables missing

**Fix:**
```bash
python samples/deploy.py --stack-name governed-truth-demo
```

### Trust Gate always blocks
**Cause:** Trust threshold too high or quality scores not configured

**Fix:**
1. Check `TRUST_GATE_THRESHOLD` in `.env` (should be 0.85)
2. Verify Glue Data Quality rulesets are created
3. Use `customers_good` table (quality: 0.95)

### Query execution fails
**Cause:** Athena configuration missing

**Fix:**
1. Set `ATHENA_OUTPUT_LOCATION` in `.env`
2. Verify S3 bucket exists
3. Check IAM permissions for Athena

### Steps not animating
**Cause:** JavaScript error or slow network

**Fix:**
1. Open browser console (F12) to check for errors
2. Refresh the page
3. Try a different browser

## Customization

### Change Trust Threshold

Edit `.env`:
```bash
TRUST_GATE_THRESHOLD=0.90  # More strict
TRUST_GATE_THRESHOLD=0.80  # Less strict
```

### Add Custom Questions

Edit `agent_flow.html`:
```html
<div class="sample-question" data-question="Your custom question">
    🎯 Your custom question
</div>
```

### Modify Workflow Steps

Edit `agent_flow_ui.py`:
```python
steps.append({
    'step': 9,
    'title': '🎯 Your Custom Step',
    'status': 'running',
    'message': 'Doing something custom...',
    'details': 'More details here'
})
```

### Change UI Colors

Edit `agent_flow.html` CSS:
```css
body {
    background: linear-gradient(135deg, #your-color-1 0%, #your-color-2 100%);
}
```

## Next Steps

1. **Test with your own questions** - Try different business queries
2. **Observe Trust Gate** - See governance decisions in real-time
3. **Understand the pattern** - Learn the semantic layer workflow
4. **Build your own agents** - Apply this pattern to your use cases

## Related Documentation

- [ARCHITECTURE.md](ARCHITECTURE.md) - System architecture
- [SEMANTIC_LAYER_CONCEPT.md](SEMANTIC_LAYER_CONCEPT.md) - Concept documentation
- [TESTING_GUIDE.md](TESTING_GUIDE.md) - Testing guide
- [dashboard/README.md](dashboard/README.md) - Dashboard documentation

## Key Takeaways

1. **Semantic layer is NOT a query engine** - It provides metadata and governance
2. **Trust Gate prevents hallucinations** - Low-quality data is blocked, not just flagged
3. **Business context matters** - Raw data alone is insufficient for AI reasoning
4. **Separation of concerns** - Governance and execution are separate responsibilities
5. **Agent orchestrates** - The agent combines semantic layer and query execution

## Success Metrics

A successful semantic layer implementation:
- ✅ Agents discover data by business terms
- ✅ Trust Gate blocks low-quality data
- ✅ Business context enriches all results
- ✅ Query execution is delegated
- ✅ Governance is enforced automatically
- ✅ Audit trail is maintained

## The Innovation

**Traditional Approach:**
```
Agent → Hardcoded table names → SQL → Raw data → Hope for accuracy
```

**Semantic Layer Approach:**
```
Agent → Business terms → Semantic layer → Trust Gate → SQL template → 
AWS Data Processing → Raw data → Business context → Governed results
```

The difference: **Governance, context, and trust built into every query.**
