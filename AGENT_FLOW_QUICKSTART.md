# Quick Start: AG-UI Integration

Get the MCP Semantic Layer running with AG-UI in 5 minutes.

## Terminal 1: Backend

```bash
# Install dependencies
pip install -r requirements.txt

# Start the AG-UI backend
python strands_agui_agent.py
```

You should see:
```
======================================================================
MCP Semantic Layer Extension - AG-UI Server
======================================================================

AWS Region: us-east-1
Glue Catalog: 125622521991
S3 Bucket: semantic-layer-demo-1770888457
Model: Claude Sonnet 4.5

AG-UI Backend: http://localhost:8000/copilotkit
======================================================================
 * Running on http://0.0.0.0:8000
```

## Terminal 2: Frontend

```bash
# Create CopilotKit app
npx copilotkit create -f aws-strands-py

# When prompted:
# - Project name: semantic-layer-ui
# - Install dependencies: Yes

# Navigate to project
cd semantic-layer-ui

# Configure backend URL
echo 'NEXT_PUBLIC_COPILOT_CLOUD_PUBLIC_API_KEY=http://localhost:8000/copilotkit' > .env.local

# Start frontend
npm run dev
```

## Open Browser

Navigate to: http://localhost:3000

## Try It Out

Ask the agent:

1. "Find all customer-related tables"
2. "Check the quality of the orders table"
3. "Generate AI descriptions for the products table columns"
4. "Show me relationships between orders and customers"

## What You Get

- ✅ Rich chat interface with streaming
- ✅ Tool execution visualization
- ✅ Quality score badges
- ✅ Real-time agent thinking
- ✅ Error handling with corrective actions
- ✅ Shared state between frontend and agent
- ✅ Custom tool rendering

## Architecture

```
Browser (localhost:3000)
    ↓ AG-UI Protocol
Flask Backend (localhost:8000)
    ↓ Strands SDK
Bedrock Claude 4.5
    ↓ Tool Calls
Semantic Layer
    ↓ AWS APIs
Glue + S3 + DataZone
```

## Next Steps

- Read [AGENT_FLOW_UI.md](AGENT_FLOW_UI.md) for detailed guide
- Customize the frontend UI
- Add custom tool renderers
- Deploy to production

## Troubleshooting

**Backend won't start?**
```bash
pip install --upgrade strands-agents flask-cors
```

**Frontend can't connect?**
- Check backend is running on port 8000
- Verify `.env.local` has correct URL
- Check browser console for errors

**CORS errors?**
- Ensure `flask-cors` is installed
- Check `CORS(app)` is in `strands_agui_agent.py`

---

**Need help?** Check [AGENT_FLOW_UI.md](AGENT_FLOW_UI.md) for detailed documentation.
