# Quick Start - AG-UI Integration

## 🎯 Access Your Application

**Open your browser to**: http://localhost:3001

## ✅ What's Running

### Backend (Port 8000)
```
✅ Strands Agent with Claude Sonnet 4.5
✅ 7 semantic layer tools
✅ Flask server with AG-UI protocol
✅ Connected to AWS (Glue, S3, Bedrock)
```

### Frontend (Port 3001)
```
✅ Next.js with CopilotKit
✅ Rich chat interface
✅ Real-time streaming
✅ Connected to backend at localhost:8000
```

## 💬 Try These Queries

1. **"Find all customer-related tables and show their quality scores"**
   - Tests: semantic_discover tool
   - Shows: Asset discovery with quality metrics

2. **"Check if the orders table meets quality standards"**
   - Tests: semantic_validate tool
   - Shows: Trust gate validation (85% threshold)

3. **"Generate AI descriptions for the products table columns"**
   - Tests: semantic_generate_metadata tool
   - Shows: Bedrock-powered metadata generation

4. **"What metrics and dimensions can you infer from the orders table?"**
   - Tests: semantic_auto_generate tool
   - Shows: Automatic semantic definition inference

5. **"Show me relationships between orders, customers, and products"**
   - Tests: semantic_discover_relationships tool
   - Shows: Foreign key and semantic relationship discovery

6. **"Give me a SQL query to analyze customer revenue by region"**
   - Tests: semantic_get_query_template tool
   - Shows: Query template generation (no execution)

## 🔧 Managing Services

### View Backend Logs
Check the terminal where you ran `python strands_agui_agent.py`

### View Frontend Logs
Check the terminal where you ran `npm run dev --prefix semantic-layer-ui`

### Restart Backend
```bash
# Stop: Ctrl+C in backend terminal
# Start:
python strands_agui_agent.py
```

### Restart Frontend
```bash
# Stop: Ctrl+C in frontend terminal
# Start:
npm run dev --prefix semantic-layer-ui
```

## 🐛 Troubleshooting

### "Cannot connect to backend"
1. Check backend is running: `curl http://localhost:8000/copilotkit`
2. Check CORS is enabled in `strands_agui_agent.py`
3. Check browser console for errors

### "Tool not found"
1. Verify all 7 tools are registered in backend
2. Check backend logs for errors
3. Restart backend

### "AWS credentials error"
```bash
aws configure
# Enter your credentials
```

### "Port already in use"
```bash
# Kill process on port 8000
lsof -ti:8000 | xargs kill -9

# Kill process on port 3001
lsof -ti:3001 | xargs kill -9
```

## 📚 Documentation

- **Deployment Guide**: [AGUI_DEPLOYMENT_SUCCESS.md](AGUI_DEPLOYMENT_SUCCESS.md)
- **Full Documentation**: [AGENT_FLOW_UI.md](AGENT_FLOW_UI.md)
- **Implementation Details**: [IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md)
- **Testing**: [test_agui_integration.py](test_agui_integration.py)

## 🎉 You're Ready!

Your MCP Semantic Layer with AG-UI is fully operational. Start chatting at http://localhost:3001!
