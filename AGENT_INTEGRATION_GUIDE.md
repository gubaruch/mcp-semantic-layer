# 🤖 Strands Agent + MCP Semantic Layer Integration

## Overview

This integration connects a Strands AI agent (powered by Amazon Bedrock) with the MCP Semantic Layer Extension, enabling natural language data discovery and analysis with built-in governance.

---

## 🏗️ Architecture

```
┌─────────────────┐
│  User Question  │
└────────┬────────┘
         │
         ▼
┌─────────────────────────────────┐
│   Strands Agent (Bedrock)       │
│   - Claude 3.5 Sonnet           │
│   - Tool use capability         │
│   - Multi-turn reasoning        │
└────────┬────────────────────────┘
         │
         ▼
┌─────────────────────────────────┐
│   MCP Semantic Layer Tools      │
│   - semantic_discover           │
│   - semantic_validate           │
│   - semantic_get_metadata       │
│   - semantic_generate_metadata  │
│   - semantic_auto_generate      │
│   - semantic_discover_relationships │
│   - semantic_get_query_template │
└────────┬────────────────────────┘
         │
         ▼
┌─────────────────────────────────┐
│   Semantic Layer Server         │
│   - Discovery Engine            │
│   - Trust Gate Enforcer         │
│   - Quality Framework           │
│   - AI Metadata Generator       │
│   - Relationship Engine         │
└────────┬────────────────────────┘
         │
         ▼
┌─────────────────────────────────┐
│   AWS Services                  │
│   - Glue Data Catalog           │
│   - S3 (data storage)           │
│   - Bedrock (AI metadata)       │
│   - Athena (query execution)    │
└─────────────────────────────────┘
```

---

## 🚀 Quick Start

### 1. Run the Agent

```bash
python strands_semantic_agent.py
```

### 2. Select a Demo Question

```
1. Find all customer-related tables and show their quality scores
2. What columns are in the orders table? Generate AI descriptions for them.
3. Analyze the orders table and tell me what metrics and dimensions you can infer
4. Show me the relationships between orders, customers, and products tables
5. Give me a SQL query template to analyze customer revenue by region
```

### 3. Watch the Agent Work

The agent will:
- Reason about your question
- Call appropriate semantic layer tools
- Synthesize results into a clear answer

---

## 🔧 Available MCP Tools

### 1. semantic_discover
**Purpose:** Find data assets by business terms

**Input:**
```json
{
  "search_query": "customer revenue",
  "glossary_terms": ["customer", "revenue"]
}
```

**Output:**
```json
{
  "success": true,
  "total_count": 3,
  "assets": [
    {
      "id": "semantic_demo_db.orders",
      "name": "orders",
      "quality_score": 1.0,
      "trust_gate_passed": true
    }
  ]
}
```

---

### 2. semantic_validate
**Purpose:** Check if asset meets quality thresholds

**Input:**
```json
{
  "asset_id": "semantic_demo_db.orders"
}
```

**Output:**
```json
{
  "success": true,
  "allowed": true,
  "quality_score": 1.0,
  "trust_gate_passed": true,
  "completeness": 1.0,
  "accuracy": 1.0,
  "freshness": 1.0
}
```

---

### 3. semantic_get_metadata
**Purpose:** Get complete asset metadata

**Input:**
```json
{
  "asset_id": "semantic_demo_db.customers"
}
```

**Output:**
```json
{
  "success": true,
  "asset": {
    "id": "semantic_demo_db.customers",
    "name": "customers",
    "columns": [
      {
        "name": "customer_id",
        "data_type": "bigint",
        "is_primary_key": true
      }
    ]
  },
  "quality_score": 1.0
}
```

---

### 4. semantic_generate_metadata
**Purpose:** Generate AI-powered descriptions using Bedrock

**Input:**
```json
{
  "asset_id": "semantic_demo_db.orders"
}
```

**Output:**
```json
{
  "success": true,
  "columns": [
    {
      "column_name": "amount",
      "generated_description": "Total order amount in USD..."
    }
  ],
  "llm_instructions": "When querying orders: Use SUM(amount) for revenue..."
}
```

---

### 5. semantic_auto_generate
**Purpose:** Infer metrics and dimensions automatically

**Input:**
```json
{
  "asset_id": "semantic_demo_db.orders"
}
```

**Output:**
```json
{
  "success": true,
  "metrics": [
    {
      "name": "total_revenue",
      "expression": "SUM(amount)",
      "aggregation": "SUM"
    }
  ],
  "dimensions": [
    {
      "name": "order_date",
      "type": "temporal",
      "hierarchy": ["year", "quarter", "month", "day"]
    }
  ]
}
```

---

### 6. semantic_discover_relationships
**Purpose:** Find foreign keys and connections

**Input:**
```json
{
  "asset_id": "semantic_demo_db.orders",
  "max_depth": 1
}
```

**Output:**
```json
{
  "success": true,
  "nodes": [
    {"asset_id": "semantic_demo_db.orders"},
    {"asset_id": "semantic_demo_db.customers"}
  ],
  "edges": [
    {
      "source": "semantic_demo_db.orders",
      "target": "semantic_demo_db.customers",
      "type": "foreign_key",
      "strength": 1.0
    }
  ]
}
```

---

### 7. semantic_get_query_template
**Purpose:** Get SQL query template

**Input:**
```json
{
  "asset_id": "semantic_demo_db.orders",
  "columns": ["customer_id", "amount", "order_date"]
}
```

**Output:**
```json
{
  "success": true,
  "query_type": "sql",
  "query": "SELECT customer_id, amount, order_date FROM semantic_demo_db.orders",
  "execution_note": "Execute via Athena MCP server"
}
```

---

## 🎯 Example Agent Workflows

### Workflow 1: Data Discovery
**User:** "Find all customer-related tables"

**Agent Actions:**
1. Calls `semantic_discover` with search_query="customer"
2. Receives list of tables with quality scores
3. Presents findings with trust gate status

**Output:**
```
I found 2 customer-related tables:

1. customers (Quality: 100%, Trust Gate: PASS)
   - 7 columns including customer_id, name, email
   
2. orders (Quality: 100%, Trust Gate: PASS)
   - Contains customer_id foreign key
```

---

### Workflow 2: AI Metadata Generation
**User:** "What columns are in the orders table? Generate descriptions."

**Agent Actions:**
1. Calls `semantic_get_metadata` for orders table
2. Calls `semantic_generate_metadata` for AI descriptions
3. Synthesizes metadata with AI-generated descriptions

**Output:**
```
The orders table has 5 columns:

1. order_id (bigint, primary key)
   AI: "Unique identifier for each order transaction"

2. customer_id (bigint, foreign key)
   AI: "References the customer who placed the order"

3. amount (decimal)
   AI: "Total order amount in USD including tax"

4. order_date (date)
   AI: "Date when the order was placed"

5. region (string)
   AI: "Geographic region where order originated"

LLM Instructions: "When querying orders, use SUM(amount) for revenue 
calculations and GROUP BY region for regional analysis."
```

---

### Workflow 3: Semantic Analysis
**User:** "Analyze the orders table - what metrics can I calculate?"

**Agent Actions:**
1. Calls `semantic_auto_generate` for orders table
2. Receives inferred metrics and dimensions
3. Explains business value of each metric

**Output:**
```
I analyzed the orders table and found these metrics:

Metrics (Aggregations):
1. total_revenue = SUM(amount)
   - Calculate total sales revenue
   
2. average_order_value = AVG(amount)
   - Understand typical order size
   
3. order_count = COUNT(*)
   - Track number of orders

Dimensions (Grouping):
1. order_date (temporal)
   - Hierarchy: year → quarter → month → day
   - Use for time-series analysis
   
2. region (categorical)
   - Use for geographic analysis
   
3. customer_id (categorical)
   - Use for customer segmentation
```

---

### Workflow 4: Relationship Discovery
**User:** "Show me how orders, customers, and products are connected"

**Agent Actions:**
1. Calls `semantic_discover_relationships` for orders table
2. Receives graph of related tables
3. Visualizes relationships

**Output:**
```
I found these relationships:

orders table connects to:

1. customers (via customer_id foreign key)
   - Strength: 100%
   - Type: Many-to-One
   - Use to: Join customer details with orders
   
2. products (via product_id foreign key)
   - Strength: 100%
   - Type: Many-to-One
   - Use to: Join product details with orders

Suggested join query:
SELECT o.*, c.name, p.product_name
FROM orders o
JOIN customers c ON o.customer_id = c.customer_id
JOIN products p ON o.product_id = p.product_id
```

---

### Workflow 5: Query Generation
**User:** "Give me a SQL query to analyze customer revenue by region"

**Agent Actions:**
1. Calls `semantic_discover` to find relevant tables
2. Calls `semantic_discover_relationships` to understand joins
3. Calls `semantic_get_query_template` for each table
4. Synthesizes complete query

**Output:**
```
Here's a SQL query to analyze customer revenue by region:

SELECT 
    c.region,
    COUNT(DISTINCT o.customer_id) as customer_count,
    SUM(o.amount) as total_revenue,
    AVG(o.amount) as avg_order_value
FROM semantic_demo_db.orders o
JOIN semantic_demo_db.customers c 
    ON o.customer_id = c.customer_id
GROUP BY c.region
ORDER BY total_revenue DESC

This query:
- Joins orders with customers to get region
- Calculates total revenue per region
- Shows customer count and average order value
- Orders results by highest revenue first

Execute this via Athena MCP server.
```

---

## 🧪 Testing

### Run End-to-End Tests

```bash
python test_agent_end_to_end.py
```

This will test all 5 workflows automatically.

### Manual Testing

```bash
# Test specific scenario
python strands_semantic_agent.py
# Select option 1-5 or type custom question
```

---

## 📊 Expected Results

### Test 1: Discovery
```
✓ Agent discovers 3 tables
✓ Shows quality scores (100%)
✓ Indicates trust gate status (PASS)
```

### Test 2: AI Metadata
```
✓ Retrieves 5 columns
✓ Generates AI descriptions for each
✓ Provides LLM instructions
```

### Test 3: Auto-Generate
```
✓ Infers 3 metrics (SUM, AVG, COUNT)
✓ Infers 6 dimensions (temporal, categorical)
✓ Provides hierarchies for dates
```

### Test 4: Relationships
```
✓ Discovers 3 nodes (orders, customers, products)
✓ Finds 2 foreign key relationships
✓ Shows relationship strength (100%)
```

### Test 5: Query Template
```
✓ Generates valid SQL query
✓ Includes requested columns
✓ Provides execution instructions
```

---

## 🎤 Demo Script

### Setup (1 min)
```bash
# Start semantic layer server (if not running)
python semantic_layer_server.py

# In another terminal, start agent
python strands_semantic_agent.py
```

### Demo Flow (5 min)

**Act 1: Discovery (1 min)**
- Question: "Find all customer-related tables"
- Show: Agent discovers tables with quality scores
- Highlight: Trust gate enforcement

**Act 2: AI Metadata (1 min)**
- Question: "What columns are in orders? Generate descriptions."
- Show: AI-generated column descriptions
- Highlight: Bedrock integration

**Act 3: Auto-Generate (1 min)**
- Question: "Analyze orders table - what metrics can I calculate?"
- Show: Inferred metrics and dimensions
- Highlight: Automatic semantic inference

**Act 4: Relationships (1 min)**
- Question: "Show me how orders connects to other tables"
- Show: Foreign key relationships
- Highlight: Automatic relationship discovery

**Act 5: Query Generation (1 min)**
- Question: "Give me SQL to analyze revenue by region"
- Show: Complete query with joins
- Highlight: Query template generation

---

## 🚨 Troubleshooting

### Agent Not Responding
```bash
# Check Bedrock access
aws bedrock list-foundation-models --region us-east-1

# Verify credentials
aws sts get-caller-identity
```

### Tool Execution Errors
```bash
# Check semantic layer server
curl http://localhost:8000/health

# Verify Glue tables exist
aws glue get-tables --database-name semantic_demo_db
```

### Bedrock Throttling
```
Error: "ThrottlingException"
→ Wait 1 minute and retry
→ Bedrock has rate limits per account
```

---

## 🎯 Success Metrics

**Agent should:**
- ✅ Complete questions in 3-5 iterations
- ✅ Use appropriate tools for each task
- ✅ Provide clear, actionable answers
- ✅ Explain reasoning at each step
- ✅ Handle errors gracefully

**Integration should:**
- ✅ All 7 tools work correctly
- ✅ Trust gate enforces quality (>85%)
- ✅ AI metadata generates meaningful text
- ✅ Relationships discovered accurately
- ✅ Query templates are valid SQL

---

## 🚀 Next Steps

### For Development
1. Add more MCP tools (filters, aggregations)
2. Implement caching for faster responses
3. Add streaming for real-time updates
4. Support multi-table queries

### For Production
1. Add authentication/authorization
2. Implement rate limiting
3. Add monitoring and logging
4. Deploy as API service

### For Demo
1. Practice each workflow
2. Prepare backup screenshots
3. Test on presentation screen
4. Have fallback questions ready

---

## 📚 Related Documentation

- `MCP_SEMANTIC_LAYER_EXTENSION.md` - Protocol specification
- `SEMANTIC_LAYER_IMPLEMENTATION.md` - Implementation details
- `V0.2.0_ENHANCEMENTS.md` - AI features documentation
- `DEMO_SCENARIO.md` - Complete demo story
- `WEB_UI_GUIDE.md` - Web interface guide

---

**The agent is ready! Run `python strands_semantic_agent.py` to start! 🚀**
