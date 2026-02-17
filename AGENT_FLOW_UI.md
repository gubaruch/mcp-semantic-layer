# MCP Semantic Layer - AG-UI Integration Guide

Complete guide for running the Strands Agent with AG-UI and CopilotKit frontend.

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    CopilotKit Frontend                       │
│  (React/Next.js with AG-UI Protocol Support)                │
│                                                              │
│  - Chat Interface                                           │
│  - Tool-based Generative UI                                 │
│  - Shared State Management                                  │
│  - Real-time Streaming                                      │
└──────────────────┬──────────────────────────────────────────┘
                   │ AG-UI Protocol (SSE)
                   │ POST /copilotkit
                   ▼
┌─────────────────────────────────────────────────────────────┐
│              Strands Agent Backend (Flask)                   │
│                                                              │
│  ┌────────────────────────────────────────────────────┐    │
│  │  AGUIAdapter.dispatch_request()                    │    │
│  │  - Handles AG-UI protocol                          │    │
│  │  - Streams events to frontend                      │    │
│  └────────────────┬───────────────────────────────────┘    │
│                   │                                          │
│  ┌────────────────▼───────────────────────────────────┐    │
│  │  Strands Agent                                      │    │
│  │  - Model: Claude Sonnet 4.5                        │    │
│  │  - 7 Semantic Layer Tools                          │    │
│  └────────────────┬───────────────────────────────────┘    │
│                   │                                          │
│  ┌────────────────▼───────────────────────────────────┐    │
│  │  Semantic Layer Tools (@tool decorators)           │    │
│  │  1. semantic_discover                              │    │
│  │  2. semantic_validate                              │    │
│  │  3. semantic_get_metadata                          │    │
│  │  4. semantic_generate_metadata                     │    │
│  │  5. semantic_auto_generate                         │    │
│  │  6. semantic_discover_relationships                │    │
│  │  7. semantic_get_query_template                    │    │
│  └────────────────┬───────────────────────────────────┘    │
└───────────────────┼──────────────────────────────────────────┘
                    │
┌───────────────────▼──────────────────────────────────────────┐
│              MCP Semantic Layer Server                        │
│                                                               │
│  - Discovery Engine                                          │
│  - Trust Gate (85% threshold)                                │
│  - Quality Framework                                         │
│  - AI Metadata Generator (Bedrock)                           │
│  - Relationship Engine                                       │
└───────────────────┬──────────────────────────────────────────┘
                    │
┌───────────────────▼──────────────────────────────────────────┐
│                    AWS Services                               │
│                                                               │
│  - AWS Glue Data Catalog                                     │
│  - Amazon S3                                                 │
│  - Amazon Bedrock (Claude 4.5)                               │
│  - Amazon DataZone (optional)                                │
└──────────────────────────────────────────────────────────────┘
```

## Prerequisites

1. **Python Environment**
   ```bash
   python3 --version  # 3.10+
   ```

2. **Node.js Environment**
   ```bash
   node --version  # 18+
   npm --version   # 9+
   ```

3. **AWS Credentials**
   - Configured via `aws configure` or environment variables
   - Permissions for Bedrock, Glue, S3

4. **Python Dependencies**
   ```bash
   pip install strands-agents flask flask-cors python-dotenv
   ```

## Quick Start

### Step 1: Start the Backend

```bash
# From project root
python strands_agui_agent.py
```

Expected output:
```
======================================================================
MCP Semantic Layer Extension - AG-UI Server
======================================================================

AWS Region: us-east-1
Glue Catalog: 125622521991
S3 Bucket: semantic-layer-demo-1770888457
Model: Claude Sonnet 4.5

AG-UI Backend: http://localhost:8000/copilotkit

Next steps:
1. Install frontend: npx copilotkit create -f aws-strands-py
2. Configure frontend to point to http://localhost:8000/copilotkit
3. Start frontend: npm run dev

Press Ctrl+C to stop
======================================================================
 * Running on http://0.0.0.0:8000
```

### Step 2: Create the Frontend

In a new terminal:

```bash
# Create CopilotKit app with Strands template
npx copilotkit create -f aws-strands-py

# Follow the prompts:
# - Project name: semantic-layer-ui
# - Install dependencies: Yes
```

This creates a Next.js app with:
- CopilotKit components pre-configured
- AG-UI protocol support
- Strands agent integration

### Step 3: Configure the Frontend

Edit `semantic-layer-ui/.env.local`:

```bash
# Backend URL
NEXT_PUBLIC_COPILOT_CLOUD_PUBLIC_API_KEY=http://localhost:8000/copilotkit

# Optional: Add custom configuration
NEXT_PUBLIC_APP_TITLE="MCP Semantic Layer"
```

### Step 4: Start the Frontend

```bash
cd semantic-layer-ui
npm run dev
```

Open browser to: http://localhost:3000

## Features

### 1. Chat Interface

The CopilotKit frontend provides a rich chat interface:

- **Streaming responses**: Real-time agent thinking and responses
- **Tool execution visibility**: See which tools are being called
- **Quality indicators**: Visual badges for trust gate status
- **Error handling**: Clear error messages with corrective actions

### 2. Tool-Based Generative UI

AG-UI automatically renders tool results with rich UI components:

```typescript
// Example: Discovery results rendered as cards
{
  "tool": "semantic_discover",
  "result": {
    "assets": [
      {
        "name": "orders",
        "quality_score": 0.95,
        "trust_gate_passed": true
      }
    ]
  }
}
```

Renders as:
```
┌─────────────────────────────────┐
│ 📊 orders                       │
│ Quality: 95% ✅                 │
│ Trust Gate: PASSED              │
└─────────────────────────────────┘
```

### 3. Shared State

The agent can read and write shared state with the frontend:

```python
# Backend: Agent can access frontend state
@tool
def get_user_preferences() -> dict:
    """Get user's data preferences from frontend state."""
    # AG-UI automatically syncs state
    return {"theme": "dark", "region": "us-east-1"}
```

```typescript
// Frontend: React components can access agent state
const { state } = useCopilotReadable({
  description: "User preferences",
  value: { theme: "dark", region: "us-east-1" }
});
```

### 4. Custom Events

Send custom events from agent to frontend:

```python
# Backend: Emit custom event
from strands.ui.ag_ui import emit_event

@tool
def long_running_task() -> dict:
    emit_event("progress", {"percent": 50})
    # ... continue work
    emit_event("progress", {"percent": 100})
    return {"success": True}
```

```typescript
// Frontend: Listen for custom events
useCopilotAction({
  name: "progress",
  handler: ({ percent }) => {
    setProgress(percent);
  }
});
```

## Example Queries

Try these queries in the chat interface:

1. **Discovery**
   ```
   Find all customer-related tables and show their quality scores
   ```

2. **Validation**
   ```
   Check if the orders table meets quality standards
   ```

3. **AI Metadata**
   ```
   Generate AI descriptions for the columns in the products table
   ```

4. **Auto-Generate**
   ```
   What metrics and dimensions can you infer from the orders table?
   ```

5. **Relationships**
   ```
   Show me how orders, customers, and products are related
   ```

6. **Query Template**
   ```
   Give me a SQL query to analyze customer revenue by region
   ```

## Customizing the Frontend

### Add Custom Components

Edit `semantic-layer-ui/src/app/page.tsx`:

```typescript
import { CopilotKit } from "@copilotkit/react-core";
import { CopilotSidebar } from "@copilotkit/react-ui";

export default function Home() {
  return (
    <CopilotKit runtimeUrl="http://localhost:8000/copilotkit">
      <div className="flex h-screen">
        {/* Your custom UI */}
        <main className="flex-1 p-8">
          <h1>MCP Semantic Layer</h1>
          {/* Add your components */}
        </main>
        
        {/* CopilotKit sidebar */}
        <CopilotSidebar
          defaultOpen={true}
          labels={{
            title: "Data Assistant",
            initial: "Hi! I can help you discover and analyze data."
          }}
        />
      </div>
    </CopilotKit>
  );
}
```

### Custom Tool Rendering

Create custom renderers for tool results:

```typescript
import { useCopilotAction } from "@copilotkit/react-core";

function AssetCard({ asset }) {
  return (
    <div className="border rounded-lg p-4">
      <h3>{asset.name}</h3>
      <div className="flex items-center gap-2">
        <span>Quality: {(asset.quality_score * 100).toFixed(0)}%</span>
        {asset.trust_gate_passed && <span>✅ Trusted</span>}
      </div>
    </div>
  );
}

export function SemanticLayerTools() {
  useCopilotAction({
    name: "semantic_discover",
    render: ({ result }) => (
      <div className="grid gap-4">
        {result.assets.map(asset => (
          <AssetCard key={asset.id} asset={asset} />
        ))}
      </div>
    )
  });
}
```

## Deployment

### Deploy Backend to AWS

Use Amazon Bedrock AgentCore Runtime:

```bash
# Install AgentCore CLI
pip install bedrock-agentcore

# Deploy
cd <project-root>
bedrock-agentcore deploy
```

### Deploy Frontend to Vercel

```bash
cd semantic-layer-ui
vercel deploy
```

Update `.env.production`:
```bash
NEXT_PUBLIC_COPILOT_CLOUD_PUBLIC_API_KEY=https://your-agentcore-url.amazonaws.com/copilotkit
```

## Troubleshooting

### Backend Issues

**Error: "Module 'strands.ui.ag_ui' not found"**
```bash
# Update strands-agents to latest version
pip install --upgrade strands-agents
```

**Error: "CORS policy blocked"**
```python
# Ensure CORS is enabled in strands_agui_agent.py
from flask_cors import CORS
CORS(app)
```

### Frontend Issues

**Error: "Failed to connect to backend"**
- Check backend is running on port 8000
- Verify `.env.local` has correct URL
- Check browser console for CORS errors

**Error: "AG-UI protocol version mismatch"**
```bash
# Update CopilotKit packages
npm install @copilotkit/react-core@latest @copilotkit/react-ui@latest
```

## Advanced Features

### Add Frontend Tools

Frontend tools allow the agent to interact with the UI:

```typescript
// Frontend: Define a tool the agent can call
useCopilotAction({
  name: "highlight_asset",
  description: "Highlight an asset in the UI",
  parameters: [
    {
      name: "asset_id",
      type: "string",
      description: "Asset ID to highlight"
    }
  ],
  handler: async ({ asset_id }) => {
    // Highlight the asset in your UI
    document.getElementById(asset_id)?.scrollIntoView();
    return { success: true };
  }
});
```

The agent can now call this tool:
```python
# Backend: Agent automatically discovers frontend tools
# No code changes needed - AG-UI handles it!
```

### Shared State Example

```typescript
// Frontend: Share user context with agent
const { state, setState } = useCopilotReadable({
  description: "Current user context",
  value: {
    selectedDatabase: "semantic_demo_db",
    favoriteAssets: ["orders", "customers"],
    qualityThreshold: 0.85
  }
});
```

```python
# Backend: Agent can access this state automatically
# AG-UI injects it into the agent context
```

## Resources

- [Strands Agents Documentation](https://strandsagents.com)
- [CopilotKit Documentation](https://docs.copilotkit.ai)
- [AG-UI Protocol Specification](https://github.com/ag-ui-protocol/ag-ui)
- [Example Repository](https://github.com/CopilotKit/CopilotKit/tree/main/examples/aws-strands)

## Next Steps

1. **Customize the UI**: Add your branding and custom components
2. **Add More Tools**: Extend the semantic layer with new capabilities
3. **Deploy to Production**: Use AgentCore Runtime and Vercel
4. **Monitor Usage**: Add observability with Strands traces
5. **Optimize Performance**: Enable caching and tune model parameters

---

**Ready to build?** Start the backend and frontend, then try the example queries!
