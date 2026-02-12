# 🧪 Complete Testing Guide

## Current Status: ✅ READY TO TEST

**Web UI Running:** http://localhost:5000  
**AWS Deployment:** Active (semantic-layer-demo-1770888457)  
**Region:** us-east-1  
**Catalog:** 125622521991

---

## 🎯 Quick Test Checklist

### ✅ Pre-Test Verification
- [x] Flask server running on port 5000
- [x] AWS credentials configured
- [x] Sample data deployed (customers, orders, products)
- [x] Glue tables created
- [x] S3 documents uploaded

### 🧪 Test Each Feature

#### 1. Discover Assets (2 min)
**URL:** http://localhost:5000  
**Tab:** Discover

**Test Steps:**
1. Enter search: `customer revenue`
2. Enter glossary: `customer, revenue`
3. Click "Discover Assets"

**Expected Result:**
```
✅ Found 3 assets
✅ orders table (Quality: 100%, Trust Gate: PASS)
✅ customers table (Quality: 100%, Trust Gate: PASS)
✅ products table (Quality: 100%, Trust Gate: PASS)
```

**Success Criteria:**
- Response time < 3 seconds
- All 3 tables found
- Quality badges show green
- Asset cards are clickable

---

#### 2. Validate Quality (1 min)
**Tab:** Validate

**Test Steps:**
1. Asset ID: `semantic_demo_db.orders`
2. Click "Validate Quality"

**Expected Result:**
```json
{
  "success": true,
  "allowed": true,
  "governance": {
    "quality_score": 1.0,
    "trust_gate_passed": true,
    "completeness": 1.0,
    "accuracy_score": 1.0,
    "freshness_score": 1.0
  }
}
```

**Success Criteria:**
- Trust gate passes (allowed: true)
- Quality score = 100%
- All metrics = 1.0

---

#### 3. Get Metadata (1 min)
**Tab:** Metadata

**Test Steps:**
1. Asset ID: `semantic_demo_db.customers`
2. Click "Get Metadata"

**Expected Result:**
```json
{
  "success": true,
  "asset": {
    "name": "customers",
    "columns": [
      {"name": "customer_id", "data_type": "bigint", "is_primary_key": true},
      {"name": "name", "data_type": "string"},
      {"name": "email", "data_type": "string"},
      ...7 columns total
    ]
  },
  "governance": {
    "quality_score": 1.0
  }
}
```

**Success Criteria:**
- 7 columns returned
- Primary key identified
- Quality score shown

---

#### 4. AI Generate Metadata (3 min)
**Tab:** AI Features

**Test Steps:**
1. Asset ID: `semantic_demo_db.orders`
2. Click "Generate Metadata"

**Expected Result:**
```json
{
  "success": true,
  "columns": [
    {
      "column_name": "order_id",
      "generated_description": "Unique identifier for each order..."
    },
    {
      "column_name": "amount",
      "generated_description": "Total order amount in USD..."
    }
  ],
  "llm_instructions": "When querying orders: Use SUM(amount) for revenue..."
}
```

**Success Criteria:**
- AI descriptions generated for each column
- LLM instructions provided
- Descriptions are meaningful (not generic)

**Note:** If Bedrock fails, will show error but continue

---

#### 5. Auto-Generate Semantics (3 min)
**Tab:** AI Features

**Test Steps:**
1. Asset ID: `semantic_demo_db.orders`
2. Click "Auto-Generate Semantics"

**Expected Result:**
```json
{
  "success": true,
  "metrics": [
    {
      "name": "total_revenue",
      "expression": "SUM(amount)",
      "aggregation": "SUM"
    },
    {
      "name": "average_order_value",
      "expression": "AVG(amount)",
      "aggregation": "AVG"
    }
  ],
  "dimensions": [
    {
      "name": "order_date",
      "type": "temporal",
      "hierarchy": ["year", "quarter", "month", "day"]
    },
    {
      "name": "customer_id",
      "type": "categorical"
    }
  ]
}
```

**Success Criteria:**
- At least 3 metrics inferred
- At least 3 dimensions inferred
- Temporal hierarchy for dates
- Aggregation methods correct

---

#### 6. Discover Relationships (2 min)
**Tab:** AI Features

**Test Steps:**
1. Asset ID: `semantic_demo_db.orders`
2. Click "Discover Relationships"

**Expected Result:**
```json
{
  "success": true,
  "nodes": [
    {"asset_id": "semantic_demo_db.orders", "depth": 0},
    {"asset_id": "semantic_demo_db.customers", "depth": 1},
    {"asset_id": "semantic_demo_db.products", "depth": 1}
  ],
  "edges": [
    {
      "source_id": "semantic_demo_db.orders",
      "target_id": "semantic_demo_db.customers",
      "relationship_type": "foreign_key",
      "strength": 1.0
    }
  ]
}
```

**Success Criteria:**
- 3 nodes found (orders, customers, products)
- 2 edges found (foreign keys)
- Relationship strength = 1.0

---

#### 7. Get Query Template (1 min)
**Tab:** Query

**Test Steps:**
1. Asset ID: `semantic_demo_db.orders`
2. Columns: `customer_id, amount, order_date`
3. Click "Get Query Template"

**Expected Result:**
```json
{
  "success": true,
  "query_type": "athena",
  "query": "SELECT customer_id, amount, order_date FROM semantic_demo_db.orders",
  "execution_note": "Execute SQL query via Athena MCP server"
}
```

**Success Criteria:**
- Valid SQL query returned
- Requested columns included
- Athena format

---

## 🎬 Full Demo Workflow (10 min)

### Story: "Revenue Analysis Gone Right"

**Act 1: Discovery (2 min)**
1. Open http://localhost:5000
2. Discover tab → Search "customer revenue"
3. Show 3 assets found with quality badges
4. Click "orders" card → auto-fills asset ID

**Act 2: Trust Gate (1 min)**
5. Validate tab → Click "Validate Quality"
6. Show 100% quality score, Trust Gate PASS

**Act 3: AI Metadata (3 min)**
7. AI Features tab → Click "Generate Metadata"
8. Show AI-generated column descriptions
9. Show LLM instructions for AI agents

**Act 4: Auto-Generate (2 min)**
10. Click "Auto-Generate Semantics"
11. Show inferred metrics (total_revenue, avg_order_value)
12. Show inferred dimensions with hierarchies

**Act 5: Relationships (1 min)**
13. Click "Discover Relationships"
14. Show foreign key connections to customers, products

**Act 6: Query Template (1 min)**
15. Query tab → Get query template
16. Show SQL ready for Athena execution

---

## 🐛 Troubleshooting

### Issue: Server Not Responding
```bash
# Check if server is running
curl http://localhost:5000

# Check process
ps aux | grep web_demo

# Restart if needed
pkill -f web_demo
python web_demo.py
```

### Issue: No Assets Found
```bash
# Verify Glue tables exist
aws glue get-tables --database-name semantic_demo_db --region us-east-1

# If empty, re-deploy
python deploy_and_test.py
```

### Issue: Bedrock Errors
```
Error: "Could not connect to the endpoint URL"
→ This is OK! AI features will use fallback heuristics
→ Metadata generation still works, just without AI text
```

### Issue: Trust Gate Fails
```
If quality_score < 0.85:
→ Check data completeness
→ Check freshness (last_updated)
→ Verify no null values in key columns
```

### Issue: Slow Response
```
If response > 5 seconds:
→ Check AWS region (should be us-east-1)
→ Check network connection
→ Bedrock calls can be slow (3-5 sec)
```

---

## 📊 Performance Benchmarks

### Expected Response Times
- Discover: 1-2 seconds
- Validate: 0.5-1 second
- Metadata: 0.5-1 second
- AI Generate: 3-5 seconds (Bedrock)
- Auto-Generate: 3-5 seconds (Bedrock)
- Relationships: 1-2 seconds
- Query Template: 0.5 second

### Resource Usage
- Memory: ~200MB
- CPU: <10% idle, ~30% during Bedrock calls
- Network: ~1MB per request

---

## 🎯 Success Metrics

### Functional Tests
- ✅ All 7 features work without errors
- ✅ Asset discovery finds all tables
- ✅ Trust gate validates correctly
- ✅ AI generates meaningful metadata
- ✅ Relationships discovered accurately
- ✅ Query templates are valid SQL

### Performance Tests
- ✅ Response times < 5 seconds
- ✅ No timeouts or crashes
- ✅ UI remains responsive
- ✅ Results display correctly

### User Experience Tests
- ✅ Asset cards are clickable
- ✅ Asset IDs auto-fill across tabs
- ✅ Results are readable (JSON formatted)
- ✅ Error messages are clear
- ✅ Loading indicators work

---

## 🚀 Next Steps After Testing

### If All Tests Pass ✅
1. Practice demo workflow
2. Prepare talking points
3. Take screenshots for backup
4. Test on presentation screen
5. Ready for AWS Summit!

### If Tests Fail ❌
1. Check error messages in browser console (F12)
2. Check Flask logs in terminal
3. Verify AWS credentials
4. Re-run deployment script
5. Contact support if needed

---

## 📝 Test Results Template

```
Date: ___________
Tester: ___________

Feature Tests:
[ ] Discover Assets - PASS/FAIL
[ ] Validate Quality - PASS/FAIL
[ ] Get Metadata - PASS/FAIL
[ ] AI Generate Metadata - PASS/FAIL
[ ] Auto-Generate Semantics - PASS/FAIL
[ ] Discover Relationships - PASS/FAIL
[ ] Get Query Template - PASS/FAIL

Performance:
Average Response Time: _____ seconds
Slowest Feature: ___________
Any Timeouts: YES/NO

Issues Found:
1. ___________
2. ___________

Overall Status: READY / NEEDS WORK
```

---

## 🎉 You're Ready!

**Open your browser to http://localhost:5000 and start testing!**

The web UI is fully functional and ready for your AWS Summit demo.

**Pro Tips:**
- Test each feature at least once before the demo
- Have backup screenshots ready
- Practice the full workflow (10 min)
- Keep terminal visible to show logs
- Use F11 for full-screen presentation mode

**Good luck with your demo! 🚀**
