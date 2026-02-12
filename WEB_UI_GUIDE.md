# 🌐 Web UI Guide - Interactive Demo

## 🚀 Quick Start

The web UI is now running at: **http://localhost:5000**

Open your browser and start testing!

---

## 📋 Features

### 1. 🔍 Discover Tab
**Test asset discovery by business terms**

- **Search Query:** Enter business terms like "customer revenue"
- **Glossary Terms:** Add comma-separated terms like "customer, revenue"
- Click **Discover Assets** to find matching tables and documents

**What to try:**
```
Search: "customer revenue"
Glossary: customer, revenue
→ Should find: orders, customers tables
```

### 2. 🛡️ Validate Tab
**Test trust gate validation**

- **Asset ID:** Enter table name like `semantic_demo_db.orders`
- Click **Validate Quality** to check data quality

**What to try:**
```
Asset ID: semantic_demo_db.orders
→ Should show: Quality 100%, Trust Gate PASS
```

### 3. 📊 Metadata Tab
**Get complete asset metadata**

- **Asset ID:** Enter table name
- Click **Get Metadata** to see columns, governance, etc.

**What to try:**
```
Asset ID: semantic_demo_db.customers
→ Should show: 7 columns, quality scores, descriptions
```

### 4. 🤖 AI Features Tab (v0.2.0)
**Test AI-powered metadata generation**

Three buttons:
1. **Generate Metadata** - AI-generated column descriptions
2. **Auto-Generate Semantics** - Infer metrics and dimensions
3. **Discover Relationships** - Find foreign keys

**What to try:**
```
Asset ID: semantic_demo_db.orders

Generate Metadata:
→ AI describes each column
→ Provides LLM instructions

Auto-Generate Semantics:
→ Infers metrics: total_revenue = SUM(amount)
→ Infers dimensions: order_date (temporal)

Discover Relationships:
→ Finds foreign keys to customers, products
```

### 5. 📝 Query Tab
**Get SQL query templates**

- **Asset ID:** Enter table name
- **Columns:** Optional comma-separated columns
- Click **Get Query Template**

**What to try:**
```
Asset ID: semantic_demo_db.orders
Columns: customer_id, amount, order_date
→ Should show: SELECT query template
```

---

## 🎯 Demo Scenarios

### Scenario 1: Business Analyst Workflow
1. Go to **Discover** tab
2. Search: "customer revenue"
3. Click on "orders" asset card (auto-fills asset ID)
4. Go to **Validate** tab → Check quality
5. Go to **Query** tab → Get query template
6. Copy SQL and execute in Athena

### Scenario 2: AI-Powered Metadata
1. Go to **AI Features** tab
2. Asset ID: `semantic_demo_db.orders`
3. Click **Generate Metadata**
4. See AI-generated descriptions for each column
5. See LLM instructions for AI agents

### Scenario 3: Auto-Generate Semantics
1. Go to **AI Features** tab
2. Asset ID: `semantic_demo_db.orders`
3. Click **Auto-Generate Semantics**
4. See inferred metrics (SUM, AVG, COUNT)
5. See inferred dimensions with hierarchies

### Scenario 4: Relationship Discovery
1. Go to **AI Features** tab
2. Asset ID: `semantic_demo_db.orders`
3. Click **Discover Relationships**
4. See foreign key relationships
5. See relationship strength scores

---

## 🎨 UI Features

### Asset Cards
- Click any asset card to auto-fill its ID in all tabs
- Color-coded quality badges:
  - 🟢 Green: Quality ≥ 85% (Trust Gate PASS)
  - 🟠 Orange: Quality < 85% (Trust Gate FAIL)

### Results Panel
- JSON formatted with syntax highlighting
- Scrollable for large results
- Copy-paste friendly

### Tabs
- Switch between features easily
- Asset IDs persist across tabs
- Clean, organized interface

---

## 📊 Expected Results

### Discover
```json
{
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

### Validate
```json
{
  "allowed": true,
  "governance": {
    "quality_score": 1.0,
    "trust_gate_passed": true,
    "completeness": 1.0
  }
}
```

### AI Generate Metadata
```json
{
  "columns": [
    {
      "column_name": "amount",
      "generated_description": "Total order amount in USD..."
    }
  ],
  "llm_instructions": "Use SUM(amount) for revenue..."
}
```

### Auto-Generate Semantics
```json
{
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

## 🛠️ Troubleshooting

### Server Not Starting
```bash
# Check if port 5000 is in use
lsof -i :5000

# Kill existing process
kill -9 <PID>

# Restart server
python web_demo.py
```

### No Assets Found
```bash
# Verify deployment
aws glue get-tables --database-name semantic_demo_db

# Re-run deployment if needed
python deploy_and_test.py
```

### Bedrock Errors
```
Error: "Could not connect to Bedrock"
→ AI features will use fallback heuristics
→ Still works, just without AI-generated text
```

### Connection Errors
```bash
# Check AWS credentials
aws sts get-caller-identity

# Check environment variables
echo $S3_BUCKET
echo $AWS_REGION
```

---

## 🎤 Using for Presentations

### Live Demo Tips
1. **Pre-load tabs** - Have each tab ready with example data
2. **Use Discover first** - Shows the "wow" factor
3. **Show AI features** - Highlight v0.2.0 innovations
4. **Compare results** - Show before/after with trust gate

### Screen Sharing
- Use full screen mode (F11)
- Zoom browser to 125% for visibility
- Keep results panel visible
- Use asset cards for quick navigation

### Backup Plan
- Take screenshots of each feature
- Record video of successful runs
- Have demo_interactive.py as fallback
- Print key results as slides

---

## 📈 Advanced Usage

### Custom Queries
Modify `web_demo.py` to add custom endpoints:

```python
@app.route('/api/custom', methods=['POST'])
def api_custom():
    # Your custom logic here
    pass
```

### Styling
Edit `templates/demo.html` CSS section to customize:
- Colors
- Layout
- Fonts
- Animations

### Add Features
Add new tabs by:
1. Adding tab button in HTML
2. Adding tab content div
3. Adding JavaScript function
4. Adding Flask endpoint

---

## 🎉 Success Indicators

**You'll know it's working when:**
- ✅ Discover finds 3 tables
- ✅ Validate shows 100% quality
- ✅ AI generates column descriptions
- ✅ Auto-generate finds metrics
- ✅ Query template shows SQL

**Demo is ready when:**
- ✅ All tabs work smoothly
- ✅ Results display correctly
- ✅ Asset cards are clickable
- ✅ No error messages
- ✅ Fast response times

---

## 🚀 Next Steps

### For Summit Demo
1. Practice each tab workflow
2. Prepare talking points for each feature
3. Test on projector/large screen
4. Have backup screenshots ready

### For Development
1. Add more sample data
2. Implement caching for speed
3. Add data visualization
4. Add export functionality

### For Production
1. Use production WSGI server (gunicorn)
2. Add authentication
3. Add rate limiting
4. Add monitoring/logging

---

**The web UI is running at: http://localhost:5000**

**Open your browser and start testing!** 🎉
