# 🎯 Demo Quick Reference Card

## 🚀 READY TO DEMO!

**Web UI:** http://localhost:5000  
**Status:** ✅ All 5 endpoints tested and working  
**AWS Account:** 125622521991  
**Region:** us-east-1  
**Bucket:** semantic-layer-demo-1770888457

---

## ⚡ 5-Minute Demo Flow

### 1. Discover (30 sec)
- Tab: **Discover**
- Search: `customer revenue`
- Click: **Discover Assets**
- Result: 3 tables with quality badges
- **Click orders card** → auto-fills asset ID

### 2. Validate (30 sec)
- Tab: **Validate** (already filled)
- Click: **Validate Quality**
- Result: 100% quality, Trust Gate PASS

### 3. AI Metadata (1 min)
- Tab: **AI Features** (already filled)
- Click: **Generate Metadata**
- Result: AI-generated column descriptions + LLM instructions

### 4. Auto-Generate (1 min)
- Click: **Auto-Generate Semantics**
- Result: Metrics (total_revenue, avg_order_value) + Dimensions (order_date hierarchy)

### 5. Relationships (30 sec)
- Click: **Discover Relationships**
- Result: Foreign keys to customers, products

### 6. Query Template (30 sec)
- Tab: **Query**
- Columns: `customer_id, amount, order_date`
- Click: **Get Query Template**
- Result: SQL ready for Athena

---

## 🎤 Key Talking Points

### Problem Statement
"Data catalogs are noisy. Analysts waste hours finding trustworthy data and understanding relationships."

### Solution
"MCP Semantic Layer Extension adds AI-powered metadata, trust gates, and relationship discovery to any data catalog."

### Innovation (v0.2.0)
1. **AI-Generated Metadata** - Bedrock generates column descriptions
2. **LLM Instructions** - Guides AI agents to reduce hallucinations
3. **Auto-Generate Semantics** - Infers metrics and dimensions automatically

### AWS Integration
- **DataZone** for business glossaries and lineage
- **Glue** for technical metadata
- **Bedrock** for AI-powered features
- **Athena** for query execution

---

## 📊 Expected Results

### Discover
```
Found: 3 assets (orders, customers, products)
Quality: 100% (all green badges)
```

### Validate
```
Quality Score: 100%
Trust Gate: PASS
Allowed: true
```

### AI Generate
```
Columns: 5 descriptions generated
LLM Instructions: "Use SUM(amount) for revenue..."
```

### Auto-Generate
```
Metrics: 3 found (total_revenue, avg_order_value, order_count)
Dimensions: 6 found (order_date, customer_id, product_id...)
```

### Relationships
```
Nodes: 3 (orders, customers, products)
Edges: 2 (foreign keys)
```

---

## 🛠️ Troubleshooting

### Server Not Responding
```bash
# Check status
curl http://localhost:5000

# Restart if needed
python web_demo.py
```

### Bedrock Errors
```
"Could not connect to Bedrock"
→ OK! Falls back to heuristics
→ Still works, just without AI text
```

### Slow Response
```
AI features: 3-5 seconds (normal)
Other features: <2 seconds
```

---

## 🎯 Success Indicators

✅ All tabs work smoothly  
✅ Asset cards are clickable  
✅ Results display in <5 seconds  
✅ No error messages  
✅ Quality badges show green  
✅ AI generates meaningful text

---

## 📱 Presentation Tips

1. **Full screen** (F11) for clean look
2. **Zoom 125%** for visibility
3. **Keep terminal visible** to show logs
4. **Have screenshots** as backup
5. **Practice once** before presenting

---

## 🚨 Emergency Backup

If web UI fails:
```bash
python demo_interactive.py
```

If everything fails:
- Show screenshots from DEMO_SCENARIO.md
- Walk through architecture diagrams
- Discuss innovations from V0.2.0_ENHANCEMENTS.md

---

## 🎉 Closing Statement

"This MCP extension brings governed AI to data discovery. It's open source, AWS-native, and ready for production with DataZone integration."

**Next Steps:**
- Try it: github.com/gubaruch/mcp-semantic-layer
- Deploy: Follow AWS_DEPLOYMENT_GUIDE.md
- Integrate: Use with any MCP-compatible AI agent

---

**You're ready! Open http://localhost:5000 and start the demo! 🚀**
