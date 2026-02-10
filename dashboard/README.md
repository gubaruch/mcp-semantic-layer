# AWS Semantic Layer - Dashboard UIs

This directory contains interactive web UIs for testing and demonstrating the AWS Semantic Layer MCP Server.

## Available UIs

### 1. Agent Flow UI (Port 5002) - **RECOMMENDED**

**Purpose:** End-to-end agent workflow visualization

Shows the complete semantic layer workflow:
1. 🤖 Agent analyzes question
2. 🔍 Semantic Layer: Discover assets
3. 🎯 Agent selects best asset
4. 🔒 Semantic Layer: Trust Gate validation
5. 📝 Semantic Layer: Get SQL template
6. ⚡ AWS Data Processing MCP: Execute query
7. 🎨 Agent: Combine results with business context
8. ✅ Agent: Return governed results

**Start:**
```bash
cd governed-truth-mcp
python dashboard/agent_flow_ui.py
```

**Open:** http://localhost:5002

**Features:**
- Real-time step-by-step workflow visualization
- Animated flow with status indicators
- Shows actual data from semantic layer and Athena
- Displays Trust Gate decisions
- Shows business context enrichment
- Execution summary with metrics

### 2. Semantic Layer UI (Port 5001)

**Purpose:** Direct semantic layer tool testing

Interactive testing of individual MCP tools:
- Asset discovery
- Trust Gate validation
- SQL template generation
- Business metadata exploration

**Start:**
```bash
cd governed-truth-mcp
python dashboard/semantic_layer_ui.py
```

**Open:** http://localhost:5001

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    AGENT FLOW UI                            │
│              (End-to-End Workflow)                          │
└──────┬──────────────────────────────────────────┬───────────┘
       │                                          │
       │ Semantic Layer Calls                    │ Query Execution
       ▼                                          ▼
┌─────────────────────────┐          ┌─────────────────────────┐
│  orchestrator_semantic  │          │  boto3 Athena Client    │
│  (Business Logic)       │          │  (Query Execution)      │
└─────────────────────────┘          └─────────────────────────┘
       │                                          │
       │ DataZone + Glue                         │ Athena
       ▼                                          ▼
┌─────────────────────────────────────────────────────────────┐
│                    AWS SERVICES                             │
│  DataZone Catalog → Glue Catalog → Athena → S3            │
└─────────────────────────────────────────────────────────────┘
```

## Sample Questions

Try these questions in the Agent Flow UI:

1. **"Show me customer revenue data"**
   - Discovers customer tables
   - Validates quality (customers_good passes, customers_bad blocked)
   - Executes query on trusted data

2. **"What are the top customers by purchase amount?"**
   - Discovers customer and transaction tables
   - Validates quality
   - Generates join query

3. **"Analyze customer demographics"**
   - Discovers customer tables
   - Shows Trust Gate blocking low-quality data
   - Suggests alternative high-quality data

## What You'll See

### Step-by-Step Flow

Each step shows:
- **Status**: Running → Success/Error/Warning
- **Message**: What's happening
- **Details**: Technical information
- **Data**: JSON responses from tools

### Trust Gate in Action

Watch the Trust Gate block low-quality data:
- ✅ **customers_good** (quality: 0.95) → PASSED
- ❌ **customers_bad** (quality: 0.62) → BLOCKED

### Business Context Enrichment

See how the agent combines:
- Raw query results (from Athena)
- Business metadata (from semantic layer)
- Quality scores (from Trust Gate)
- Glossary terms (from DataZone)

## Configuration

Both UIs use the same configuration from `.env`:

```bash
AWS_REGION=us-east-1
DATAZONE_DOMAIN_ID=dzd-4znmzkk7waztbb
TRUST_GATE_THRESHOLD=0.85
ATHENA_OUTPUT_LOCATION=s3://your-bucket/athena-results/
ATHENA_WORKGROUP=primary
```

## Troubleshooting

### UI won't start
- Check that port 5001/5002 is available
- Verify `.env` file exists with correct configuration
- Ensure AWS credentials are configured

### No data showing
- Verify CloudFormation stack is deployed
- Check that Glue tables exist
- Confirm Athena workgroup is configured

### Trust Gate always blocks
- Check `TRUST_GATE_THRESHOLD` in `.env`
- Verify Glue Data Quality rulesets are created
- Review quality scores in asset discovery

## Development

### Adding New Steps

Edit `agent_flow_ui.py` and add steps to the workflow:

```python
steps.append({
    'step': 9,
    'title': '🎯 New Step',
    'status': 'running',
    'message': 'Doing something...',
    'details': 'More details here',
    'data': {'key': 'value'}
})
```

### Customizing UI

Edit `templates/agent_flow.html` to customize:
- Colors and styling (CSS)
- Layout and components (HTML)
- Animations and interactions (JavaScript)

## Next Steps

1. **Test with real questions** - Try your own business questions
2. **Observe Trust Gate** - See governance in action
3. **Understand workflow** - Learn the semantic layer pattern
4. **Build agents** - Use this pattern in your own agents

## Learn More

- [ARCHITECTURE.md](../ARCHITECTURE.md) - System architecture
- [SEMANTIC_LAYER_CONCEPT.md](../SEMANTIC_LAYER_CONCEPT.md) - Concept documentation
- [TESTING_GUIDE.md](../TESTING_GUIDE.md) - Testing documentation
