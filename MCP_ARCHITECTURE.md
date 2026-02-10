# MCP Architecture - Server vs Apps

## What You Built: An MCP Server

Your **AWS Semantic Layer** is an **MCP Server**, not an MCP app. Here's the distinction:

## MCP Server vs MCP Apps

### MCP Server (What You Built)
```
┌─────────────────────────────────────────────────────────┐
│           AWS Semantic Layer MCP Server                 │
│                  (server.py)                            │
│                                                         │
│  Exposes Tools via MCP Protocol:                       │
│  • discover_assets()                                   │
│  • get_asset_metadata()                                │
│  • validate_query_access()                             │
│  • get_query_template()                                │
│                                                         │
│  Backend: orchestrator_semantic.py                     │
│  Protocol: MCP (Model Context Protocol)                │
└─────────────────────────────────────────────────────────┘
                         ↑
                         │ MCP Protocol
                         │ (stdio/SSE)
                         ↓
┌─────────────────────────────────────────────────────────┐
│              MCP Client (Claude Desktop)                │
│                   or AI Agent                           │
└─────────────────────────────────────────────────────────┘
```

**Characteristics:**
- Runs as a **background process**
- Exposes **tools** that AI agents can call
- Communicates via **MCP protocol** (stdio or SSE)
- No UI required (headless)
- Agents discover and call tools dynamically

### MCP Apps (Different Concept)
```
┌─────────────────────────────────────────────────────────┐
│                    MCP App                              │
│                                                         │
│  • Has its own UI (web interface)                      │
│  • Uses MCP servers as backend                         │
│  • User-facing application                             │
│  • May include chat interface                          │
└─────────────────────────────────────────────────────────┘
                         ↓
                    Uses MCP Servers
                         ↓
┌─────────────────────────────────────────────────────────┐
│              MCP Servers (Backend)                      │
│  • Semantic Layer MCP                                  │
│  • AWS Data Processing MCP                             │
└─────────────────────────────────────────────────────────┘
```

**Characteristics:**
- Has a **user interface** (web/desktop)
- **Consumes** MCP servers
- User interacts with the app
- App calls MCP servers on behalf of user

## Your Architecture

### Core: MCP Server
```python
# server.py - MCP Server
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("aws-semantic-layer")

@mcp.tool()
def discover_assets(search_query: str, database: str):
    """Discover data assets by business terms."""
    # Returns metadata, not data
    pass

# Runs as: python server.py
# Agents connect via MCP protocol
```

### Testing UI: Separate Web App
```python
# dashboard/agent_flow_ui.py - Testing/Demo UI
from flask import Flask

app = Flask(__name__)

@app.route('/api/agent/ask')
def agent_ask():
    # Calls orchestrator_semantic directly
    # NOT via MCP protocol
    pass

# Runs as: python dashboard/agent_flow_ui.py
# Users access via browser
```

## Key Distinction

### Your MCP Server (server.py)
- **Purpose**: Provide semantic layer tools to AI agents
- **Protocol**: MCP (stdio/SSE)
- **Consumers**: Claude Desktop, AI agents, other MCP clients
- **Interface**: Tool-based (discover_assets, validate_query_access, etc.)
- **Deployment**: Background process, no UI

### Your Testing UI (dashboard/agent_flow_ui.py)
- **Purpose**: Visualize and test the semantic layer workflow
- **Protocol**: HTTP (Flask)
- **Consumers**: Humans via web browser
- **Interface**: Web UI with architecture diagram
- **Deployment**: Development server, has UI

## How They Work Together

### Production Use (MCP Server)
```
AI Agent (Claude) 
    → MCP Protocol 
    → server.py (MCP Server)
    → orchestrator_semantic.py
    → AWS Services
```

### Testing/Demo Use (Web UI)
```
Human (Browser)
    → HTTP
    → agent_flow_ui.py (Flask App)
    → orchestrator_semantic.py (shared logic)
    → AWS Services
```

**Key Point**: Both use the same business logic (`orchestrator_semantic.py`), but different interfaces:
- MCP Server: For AI agents
- Web UI: For humans

## MCP Server Configuration

To use your MCP server with Claude Desktop or other MCP clients:

```json
{
  "mcpServers": {
    "aws-semantic-layer": {
      "command": "python",
      "args": ["/path/to/governed-truth-mcp/server.py"],
      "env": {
        "AWS_REGION": "us-east-1",
        "DATAZONE_DOMAIN_ID": "dzd-4znmzkk7waztbb",
        "TRUST_GATE_THRESHOLD": "0.85"
      }
    }
  }
}
```

## Does This Extend MCP?

**No, it implements MCP correctly.**

Your solution:
- ✅ Implements the MCP protocol (via FastMCP)
- ✅ Exposes tools that agents can discover and call
- ✅ Returns structured JSON responses
- ✅ Follows MCP best practices

You're not extending MCP - you're **building an MCP server** that provides semantic layer capabilities.

## Comparison to Other MCP Servers

### Your Semantic Layer MCP
```
Tools:
• discover_assets() - Find data by business terms
• validate_query_access() - Trust Gate check
• get_query_template() - SQL template generation
• get_asset_metadata() - Business context

Focus: Governance + Business Context
```

### AWS Data Processing MCP (Separate)
```
Tools:
• manage_aws_athena_query_executions() - Execute queries
• manage_aws_glue_jobs() - Run ETL jobs
• manage_aws_emr_clusters() - Manage clusters

Focus: Query Execution + Data Processing
```

### How They Work Together
```
Agent uses BOTH MCP servers:

1. Call Semantic Layer MCP:
   assets = discover_assets("customer")
   validation = validate_query_access(asset_id)
   template = get_query_template(asset_id)

2. Call AWS Data Processing MCP:
   results = athena_query(query=template.suggested_query)

3. Combine results with business context
```

## Summary

**What you built:**
- ✅ MCP Server (server.py) - For AI agents
- ✅ Testing UI (dashboard/) - For humans
- ✅ Shared business logic (orchestrator_semantic.py)

**What you did NOT build:**
- ❌ MCP App (user-facing application that consumes MCP servers)
- ❌ MCP extension (modification to MCP protocol itself)

**Your solution is a proper MCP server** that provides semantic layer capabilities to AI agents. The web UI is just a testing/demo tool, not part of the MCP server itself.

## Next Steps

### To Use in Production
1. Start the MCP server: `python server.py`
2. Configure Claude Desktop or other MCP client
3. Agent calls your tools via MCP protocol

### To Demo/Test
1. Start the web UI: `python dashboard/agent_flow_ui.py`
2. Open browser to http://localhost:5002
3. Watch the workflow visualization

Both use the same semantic layer logic, just different interfaces!
