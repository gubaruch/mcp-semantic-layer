# End-to-End Demo Scenario: AI Agent with Governed Data Access

## Story: "Revenue Analysis Gone Wrong... Then Right"

This demo shows how the MCP Semantic Layer Extension prevents AI hallucinations and ensures trusted data access.

---

## 🎬 Act 1: The Problem (Without Semantic Layer)

**Scenario:** Business analyst asks AI agent for revenue analysis

```
👤 User: "Show me total revenue by customer segment for Q1 2024"

🤖 AI Agent (without semantic layer):
   - Guesses table names: "revenue_table"? "sales"? "transactions"?
   - Finds "orders" table but doesn't know if it's trustworthy
   - Doesn't know which columns to use
   - Generates query with wrong aggregations
   - Returns incorrect results
   
❌ Result: $45,000 (WRONG - used wrong table with old data)
```

**The Issues:**
1. No business context - agent guesses technical names
2. No quality validation - uses low-quality data
3. No semantic understanding - wrong aggregations
4. No relationship discovery - misses foreign keys

---

## 🎬 Act 2: The Solution (With Semantic Layer)

### Step 1: Discovery by Business Terms

```python
# AI Agent uses semantic layer
result = semantic_discover(
    search_query="customer revenue",
    glossary_terms=["customer", "revenue"],
    min_quality_score=0.85
)
```

**Response:**
```json
{
  "total_count": 3,
  "assets": [
    {
      "id": "semantic_demo_db.orders",
      "name": "orders",
      "description": "Sales orders with customer and product references",
      "asset_type": "table",
      "glossary_terms": ["sales", "revenue", "customer"],
      "governance_metadata": {
        "quality_score": 1.00,
        "trust_gate_passed": true,
        "completeness": 1.0,
        "freshness_score": 1.0
      }
    },
    {
      "id": "semantic_demo_db.customers",
      "name": "customers",
      "description": "Customer master data including segmentation",
      "governance_metadata": {
        "quality_score": 1.00,
        "trust_gate_passed": true
      }
    }
  ]
}
```

✅ **Agent found the right tables using business terms!**

---

### Step 2: Trust Gate Validation

```python
# Validate before querying
validation = semantic_validate(
    asset_id="semantic_demo_db.orders",
    operation="read"
)
```

**Response:**
```json
{
  "allowed": true,
  "governance": {
    "quality_score": 1.00,
    "trust_gate_passed": true,
    "completeness": 1.0,
    "accuracy_score": 1.0,
    "freshness_score": 1.0
  },
  "message": "Access granted - quality threshold met"
}
```

✅ **Trust gate passed - data is trustworthy!**

---

### Step 3: AI-Generated Metadata (v0.2.0)

```python
# Get AI-generated metadata for better understanding
metadata = semantic_generate_metadata(
    asset_id="semantic_demo_db.orders",
    generate_llm_instructions=true
)
```

**Response:**
```json
{
  "asset_id": "semantic_demo_db.orders",
  "generated_metadata": {
    "columns": [
      {
        "column_name": "amount",
        "generated_description": "Total order amount in USD, representing the final transaction value after all calculations",
        "suggested_glossary_terms": ["revenue", "sales_amount"]
      },
      {
        "column_name": "customer_id",
        "generated_description": "Foreign key reference to customers table, uniquely identifying the customer who placed the order",
        "suggested_glossary_terms": ["customer", "customer_reference"]
      }
    ],
    "llm_instructions": "Use this table for revenue and sales analysis. Always aggregate 'amount' column using SUM() for total revenue. Join with customers table using customer_id for customer segmentation. Filter by order_date for time-based analysis. Only include orders with status='completed' for accurate revenue calculations.",
    "verified_queries": [
      "Show total revenue by customer segment",
      "What was revenue for Q1 2024?",
      "Which customers generated the most revenue?"
    ]
  }
}
```

✅ **Agent now knows exactly how to use this data!**

---

### Step 4: Auto-Generate Metrics (v0.2.0)

```python
# Automatically infer business metrics
semantics = semantic_auto_generate(
    database="semantic_demo_db",
    include_metrics=true,
    include_dimensions=true
)
```

**Response:**
```json
{
  "database": "semantic_demo_db",
  "tables_analyzed": 3,
  "generated_semantics": [
    {
      "table_name": "orders",
      "suggested_metrics": [
        {
          "name": "total_revenue",
          "expression": "SUM(amount)",
          "aggregation": "SUM",
          "description": "Total revenue from all completed orders"
        },
        {
          "name": "avg_order_value",
          "expression": "AVG(amount)",
          "aggregation": "AVG",
          "description": "Average order value"
        },
        {
          "name": "order_count",
          "expression": "COUNT(*)",
          "aggregation": "COUNT",
          "description": "Total number of orders"
        }
      ],
      "suggested_dimensions": [
        {
          "name": "order_date",
          "type": "temporal",
          "hierarchy": ["year", "quarter", "month", "day"]
        },
        {
          "name": "status",
          "type": "categorical"
        }
      ]
    },
    {
      "table_name": "customers",
      "suggested_dimensions": [
        {
          "name": "customer_segment",
          "type": "categorical"
        },
        {
          "name": "country",
          "type": "categorical",
          "hierarchy": ["country", "region", "city"]
        }
      ]
    }
  ]
}
```

✅ **Agent knows the business metrics and how to calculate them!**

---

### Step 5: Discover Relationships

```python
# Find related tables automatically
relationships = semantic_discover_relationships(
    asset_id="semantic_demo_db.orders",
    relationship_types=["foreign_key"],
    max_depth=1
)
```

**Response:**
```json
{
  "source_asset": {
    "id": "semantic_demo_db.orders",
    "name": "orders"
  },
  "relationships": {
    "nodes": [
      {
        "asset_id": "semantic_demo_db.orders",
        "asset_name": "orders",
        "depth": 0
      },
      {
        "asset_id": "semantic_demo_db.customers",
        "asset_name": "customers",
        "depth": 1
      },
      {
        "asset_id": "semantic_demo_db.products",
        "asset_name": "products",
        "depth": 1
      }
    ],
    "edges": [
      {
        "source_id": "semantic_demo_db.orders",
        "target_id": "semantic_demo_db.customers",
        "relationship_type": "foreign_key",
        "strength": 1.0,
        "description": "orders.customer_id -> customers.customer_id"
      },
      {
        "source_id": "semantic_demo_db.orders",
        "target_id": "semantic_demo_db.products",
        "relationship_type": "foreign_key",
        "strength": 1.0,
        "description": "orders.product_id -> products.product_id"
      }
    ]
  }
}
```

✅ **Agent found the foreign key relationships automatically!**

---

### Step 6: Get Query Template

```python
# Get query template with business context
template = semantic_query_template(
    asset_id="semantic_demo_db.orders",
    columns=["customer_id", "amount", "order_date"],
    include_related=true
)
```

**Response:**
```json
{
  "template": {
    "query_type": "sql",
    "query": "SELECT customer_id, amount, order_date FROM semantic_demo_db.orders",
    "joined_assets": [
      {
        "asset_id": "semantic_demo_db.customers",
        "asset_name": "customers",
        "relationship_type": "foreign_key",
        "join_condition": "customer_id = customer_id",
        "semantic_similarity": 1.0
      }
    ]
  },
  "asset": {
    "name": "orders",
    "description": "Sales orders with customer and product references",
    "columns": [...]
  },
  "governance": {
    "quality_score": 1.00,
    "trust_gate_passed": true
  },
  "execution_note": "Execute SQL query via Athena MCP server"
}
```

✅ **Agent has the query template and knows how to join tables!**

---

### Step 7: Agent Constructs Final Query

Using all the semantic information, the AI agent constructs:

```sql
-- AI Agent's final query (informed by semantic layer)
SELECT 
    c.customer_segment,
    SUM(o.amount) as total_revenue,
    COUNT(o.order_id) as order_count,
    AVG(o.amount) as avg_order_value
FROM semantic_demo_db.orders o
JOIN semantic_demo_db.customers c 
    ON o.customer_id = c.customer_id
WHERE o.order_date >= '2024-01-01' 
    AND o.order_date < '2024-04-01'
    AND o.status = 'completed'
GROUP BY c.customer_segment
ORDER BY total_revenue DESC
```

**Why this query is correct:**
1. ✅ Used correct table (validated by trust gate)
2. ✅ Used correct metric (SUM(amount) from AI-generated metadata)
3. ✅ Joined correctly (foreign key from relationship discovery)
4. ✅ Filtered correctly (status='completed' from LLM instructions)
5. ✅ Grouped correctly (customer_segment from dimension inference)

---

### Step 8: Execute and Get Results

```
👤 User: "Show me total revenue by customer segment for Q1 2024"

🤖 AI Agent (with semantic layer):
   ✓ Discovered tables using business terms
   ✓ Validated data quality (100% score)
   ✓ Read AI-generated instructions
   ✓ Used auto-generated metrics
   ✓ Found relationships automatically
   ✓ Generated correct query
   
✅ Result:
   Enterprise: $23,000 (3 orders)
   Mid-Market: $10,500 (1 order)
   SMB: $5,800 (3 orders)
   
   Total: $39,300 (CORRECT!)
```

---

## 🎯 Key Differentiators Demonstrated

### 1. Business-First Discovery
- **Before:** Agent guesses "revenue_table", "sales_data"
- **After:** Agent searches "customer revenue" and finds correct tables

### 2. Trust Gate Protection
- **Before:** Agent uses any data, even if low quality
- **After:** Agent only uses data that passes quality threshold (85%+)

### 3. AI-Generated Metadata (v0.2.0)
- **Before:** Agent doesn't know how to use columns
- **After:** Agent reads LLM instructions: "Use SUM(amount) for revenue"

### 4. Auto-Generated Semantics (v0.2.0)
- **Before:** Agent guesses aggregations
- **After:** Agent uses inferred metrics: "total_revenue = SUM(amount)"

### 5. Automatic Relationships
- **Before:** Agent doesn't know how to join tables
- **After:** Agent discovers foreign keys and generates correct JOINs

### 6. Unified Data Access
- **Before:** Agent only searches structured data
- **After:** Agent searches both tables AND documents (product docs, complaints)

---

## 📊 Demo Flow for Presentation

### Slide 1: The Problem
```
"AI agents hallucinate because they lack business context"
- Show failed query with wrong table
- Show incorrect results
```

### Slide 2: Discovery
```
"Semantic layer enables business-first discovery"
- Show semantic_discover() call
- Highlight glossary terms matching
```

### Slide 3: Trust Gate
```
"Built-in governance prevents bad data access"
- Show quality score: 100%
- Show trust gate: PASS
```

### Slide 4: AI-Generated Metadata (NEW!)
```
"AI generates metadata automatically"
- Show column descriptions
- Show LLM instructions
- Show verified queries
```

### Slide 5: Auto-Generated Semantics (NEW!)
```
"AI infers business metrics automatically"
- Show inferred metrics
- Show dimension hierarchies
```

### Slide 6: Relationships
```
"Automatic relationship discovery"
- Show relationship graph
- Show foreign key detection
```

### Slide 7: Query Template
```
"Agent gets query template, never executes"
- Show template with JOINs
- Show execution note
```

### Slide 8: Success
```
"Correct results, every time"
- Show final query
- Show correct revenue numbers
- Show comparison: Before vs After
```

---

## 🎤 Demo Script

**[1 minute] Introduction**
> "Today I'll show you how the MCP Semantic Layer Extension solves AI hallucinations in data access. Let's start with a common problem..."

**[2 minutes] The Problem**
> "A business analyst asks: 'Show me revenue by customer segment.' Without a semantic layer, the AI agent guesses table names, uses low-quality data, and returns wrong results. Here's what happens..." [Show failed query]

**[3 minutes] Discovery & Trust Gate**
> "With the semantic layer, the agent discovers data using business terms like 'customer revenue.' It finds the right tables and validates quality before querying. Quality score: 100%. Trust gate: PASS." [Show discovery + validation]

**[3 minutes] AI-Generated Metadata (v0.2.0)**
> "Here's what's new in v0.2.0. The semantic layer uses Amazon Bedrock to automatically generate metadata. It tells the agent: 'Use SUM(amount) for revenue. Filter by status=completed.' No more guessing!" [Show AI metadata]

**[2 minutes] Auto-Generated Semantics (v0.2.0)**
> "It also infers business metrics automatically. It found 'total_revenue = SUM(amount)' and dimension hierarchies like 'country > region > city.' This is inspired by Databricks and Google Dataplex." [Show metrics]

**[2 minutes] Relationships & Query**
> "The agent discovers foreign keys automatically and generates the correct JOIN. Here's the final query - notice it's using the right tables, metrics, and relationships." [Show query]

**[2 minutes] Results & Comparison**
> "And here are the results: $39,300 total revenue. Compare this to the wrong answer we got before: $45,000. The semantic layer prevented a costly mistake." [Show comparison]

**[1 minute] Conclusion**
> "The MCP Semantic Layer Extension brings governance to AI agents. It's protocol-level, backend-agnostic, and production-ready. Try it today at github.com/gubaruch/mcp-semantic-layer"

---

## 🚀 Running the Demo

### Option 1: Live Demo
```bash
# Deploy infrastructure
python deploy_and_test.py

# Run interactive demo
python demo_interactive.py
```

### Option 2: Pre-recorded
```bash
# Generate demo output
python demo_interactive.py --record > demo_output.txt

# Show in presentation
cat demo_output.txt
```

### Option 3: Jupyter Notebook
```bash
# Interactive notebook with visualizations
jupyter notebook demo_notebook.ipynb
```

---

## 📈 Expected Outcomes

**Audience Takeaways:**
1. ✅ Understand the AI hallucination problem
2. ✅ See how semantic layer solves it
3. ✅ Learn about v0.2.0 AI features
4. ✅ Understand protocol extension concept
5. ✅ Want to try it themselves

**Call to Action:**
- GitHub: github.com/gubaruch/mcp-semantic-layer
- Documentation: See README.md
- Try it: Follow QUICKSTART.md
- Contribute: Add your backend implementation

---

## 🎁 Bonus: Extended Scenarios

### Scenario 2: Document Search
```
User: "Find customer complaints about billing"
→ Semantic layer searches both tables AND documents
→ Returns: complaint_cust002.txt + related order records
```

### Scenario 3: Quality Gate Blocks Bad Data
```
User: "Show me data from old_customers table"
→ Quality score: 45% (below threshold)
→ Trust gate: FAIL
→ Agent: "Cannot use this data - quality too low"
```

### Scenario 4: Cross-Format Relationships
```
User: "Show me product revenue with documentation"
→ Finds: products table + product_docs/
→ Returns: Revenue numbers + product descriptions
```

---

**This demo tells a complete story and showcases all the key features!** 🎉
