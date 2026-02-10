# AWS Semantic Layer MCP Server - Testing Guide

## Testing Options

We have 3 ways to test the semantic layer:

1. **Direct Python Test** - Test the orchestrator directly
2. **MCP Server Test** - Test via MCP protocol
3. **Agent Integration Test** - Test with a real AI agent

---

## Option 1: Direct Python Test (Fastest)

This tests the orchestrator logic directly without MCP protocol overhead.

### Run the Test

```bash
cd governed-truth-mcp
python test_semantic_layer.py
```

### What It Tests

✅ Asset discovery by business terms
✅ Trust Gate validation (PASS and BLOCK scenarios)
✅ SQL template generation
✅ Complete metadata retrieval
✅ Quality assessment

### Expected Output

```
======================================================================
  AWS SEMANTIC LAYER MCP SERVER - TEST
======================================================================

✓ Found 4 assets:
  ✅ Customers Good (quality: 0.95, TRUSTED)
  ❌ Customers Bad (quality: 0.62, UNSAFE)
  ✅ Products (quality: 0.95, TRUSTED)
  ✅ Transactions (quality: 0.95, TRUSTED)

✅ TRUST GATE PASSED for customers_good
❌ TRUST GATE BLOCKED for customers_bad

✓ SQL Template Generated
✓ Complete Metadata Retrieved
```

---

## Option 2: MCP Server Test (Protocol Level)

This tests the MCP server via the MCP protocol.

### Start the MCP Server

```bash
cd governed-truth-mcp
python server.py
```

The server will start and listen for MCP protocol messages.

### Test with MCP Inspector

Use the MCP Inspector tool to test the server:

```bash
# Install MCP Inspector (if not already installed)
npm install -g @modelcontextprotocol/inspector

# Run inspector
mcp-inspector python server.py
```

This opens a web UI where you can:
- See all available tools
- Test each tool with different inputs
- View responses in real-time

### Test with Python MCP Client

Create a test client:

```python
# test_mcp_client.py
import asyncio
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def test_semantic_layer():
    server_params = StdioServerParameters(
        command="python",
        args=["server.py"],
        env=None
    )
    
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            
            # Test discover_assets
            result = await session.call_tool(
                "discover_assets",
                arguments={"search_query": "customer"}
            )
            print("Discover Assets:", result)
            
            # Test validate_query_access
            result = await session.call_tool(
                "validate_query_access",
                arguments={"asset_id": "customers_good"}
            )
            print("Validate Access:", result)

asyncio.run(test_semantic_layer())
```

---

## Option 3: Agent Integration Test (End-to-End)

This tests with a real AI agent using the semantic layer.

### Create Agent Test Script

```python
# test_agent_integration.py
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from dotenv import load_dotenv
load_dotenv()

from strands import Agent, tool
from orchestrator_semantic import SemanticLayerOrchestrator

# Initialize semantic layer
semantic_layer = SemanticLayerOrchestrator(trust_threshold=0.85)

@tool
def discover_data_assets(search_query: str) -> dict:
    """
    Discover data assets by business terms.
    
    Args:
        search_query: Business terms to search for (e.g., "customer", "revenue")
    
    Returns:
        List of assets with business metadata and quality scores
    """
    print(f"\n🔧 Tool: discover_data_assets(search_query='{search_query}')")
    
    try:
        assets = semantic_layer.discover_assets(search_query=search_query)
        
        result = {
            "success": True,
            "asset_count": len(assets),
            "assets": [
                {
                    "asset_id": a.asset_id,
                    "name": a.name,
                    "description": a.description,
                    "quality_score": a.quality_assessment.score,
                    "quality_status": "TRUSTED" if a.quality_assessment.passed else "UNSAFE",
                    "glossary_terms": a.glossary_terms,
                }
                for a in assets
            ]
        }
        
        print(f"   ✓ Found {len(assets)} assets")
        return result
        
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return {"success": False, "error": str(e)}

@tool
def validate_data_quality(asset_id: str) -> dict:
    """
    Check if data quality meets trust threshold (Trust Gate).
    
    Args:
        asset_id: Asset identifier from discover_data_assets
    
    Returns:
        Trust Gate decision with quality score and corrective actions
    """
    print(f"\n🔧 Tool: validate_data_quality(asset_id='{asset_id}')")
    
    try:
        validation = semantic_layer.validate_query_access(asset_id)
        
        print(f"   {'✓' if validation['allowed'] else '❌'} Trust Gate: {'PASSED' if validation['allowed'] else 'BLOCKED'}")
        return validation
        
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return {"success": False, "error": str(e)}

@tool
def get_sql_template(asset_id: str) -> dict:
    """
    Get SQL query template for an asset.
    
    Args:
        asset_id: Asset identifier from discover_data_assets
    
    Returns:
        SQL template ready for execution via AWS Data Processing MCP
    """
    print(f"\n🔧 Tool: get_sql_template(asset_id='{asset_id}')")
    
    try:
        template = semantic_layer.get_query_template(asset_id)
        
        result = {
            "success": True,
            "database": template.database,
            "table": template.table,
            "suggested_query": template.suggested_query,
            "columns": [c["name"] for c in template.available_columns],
        }
        
        print(f"   ✓ Generated SQL template")
        return result
        
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return {"success": False, "error": str(e)}

# Create agent
agent = Agent(
    model="us.anthropic.claude-3-5-sonnet-20241022-v2:0",
    tools=[discover_data_assets, validate_data_quality, get_sql_template],
    system_prompt="""
    You are a data analyst with access to a semantic layer for governed data access.
    
    IMPORTANT WORKFLOW:
    1. Use discover_data_assets() to find data by business terms
    2. Use validate_data_quality() to check Trust Gate before querying
    3. If quality passes, use get_sql_template() to get SQL
    4. Explain the SQL template and what data it would return
    
    The semantic layer provides:
    - Business metadata (descriptions, glossary terms)
    - Quality scores (trust gate at 0.85 threshold)
    - SQL templates (for execution via AWS Data Processing MCP)
    
    You do NOT execute queries - you only get templates and explain them.
    """
)

def test_agent():
    """Test the agent with semantic layer."""
    
    print("=" * 70)
    print("🤖 AGENT INTEGRATION TEST - AWS SEMANTIC LAYER")
    print("=" * 70)
    
    test_questions = [
        "What customer data is available? Check the quality of each dataset.",
        "I want to analyze customer revenue. Which dataset should I use and why?",
        "Try to access the customers_bad dataset. What happens?",
    ]
    
    for i, question in enumerate(test_questions, 1):
        print(f"\n{'=' * 70}")
        print(f"TEST {i}: {question}")
        print("=" * 70)
        
        response = agent(question)
        
        print(f"\n🤖 AGENT RESPONSE:")
        print(response)
        print()

if __name__ == "__main__":
    test_agent()
```

### Run Agent Test

```bash
cd governed-truth-mcp
python test_agent_integration.py
```

### Expected Agent Behavior

The agent should:
1. ✅ Discover assets by calling `discover_data_assets()`
2. ✅ Check quality by calling `validate_data_quality()`
3. ✅ Respect Trust Gate (avoid customers_bad)
4. ✅ Get SQL templates for trusted data
5. ✅ Explain what the SQL would return

---

## Option 4: Interactive Testing

### Start Python REPL

```bash
cd governed-truth-mcp
python -i test_semantic_layer.py
```

This runs the test and drops you into a REPL where you can interact:

```python
# You now have 'orchestrator' available

# Try different searches
assets = orchestrator.discover_assets(search_query="revenue")
print(f"Found {len(assets)} revenue-related assets")

# Check specific asset
validation = orchestrator.validate_query_access("customers_good")
print(f"Allowed: {validation['allowed']}")

# Get template
template = orchestrator.get_query_template("transactions")
print(f"SQL: {template.suggested_query}")
```

---

## Option 5: Dashboard Testing (Visual)

### Start the Dashboard

```bash
cd governed-truth-mcp/dashboard
python app.py
```

Open browser to `http://localhost:5000`

### What You Can Test

- Visual asset discovery
- Quality score visualization
- Trust Gate status indicators
- SQL template preview
- Execution flow diagram

---

## Test Scenarios

### Scenario 1: Happy Path (TRUSTED Data)

```python
# 1. Discover
assets = discover_assets(search_query="customer")

# 2. Pick trusted asset
trusted = [a for a in assets if a.quality_assessment.passed][0]

# 3. Validate (should PASS)
validation = validate_query_access(trusted.asset_id)
assert validation["allowed"] == True

# 4. Get template
template = get_query_template(trusted.asset_id)
assert "SELECT" in template.suggested_query

# 5. Execute via AWS Data Processing MCP (simulated)
print(f"Would execute: {template.suggested_query}")
```

### Scenario 2: Trust Gate Block (UNSAFE Data)

```python
# 1. Discover
assets = discover_assets(search_query="customer")

# 2. Pick unsafe asset
unsafe = [a for a in assets if not a.quality_assessment.passed][0]

# 3. Validate (should BLOCK)
validation = validate_query_access(unsafe.asset_id)
assert validation["allowed"] == False
assert validation["quality_score"] < 0.85

# 4. Check corrective action
print(f"Blocked: {validation['corrective_action']}")

# 5. Find alternative
alternative = [a for a in assets if a.quality_assessment.passed][0]
print(f"Use instead: {alternative.name}")
```

### Scenario 3: Business Term Discovery

```python
# Search by different business terms
revenue_assets = discover_assets(search_query="revenue")
customer_assets = discover_assets(search_query="customer")
transaction_assets = discover_assets(search_query="transaction")

# Verify semantic understanding
assert len(revenue_assets) > 0
assert len(customer_assets) > 0
assert len(transaction_assets) > 0
```

---

## Continuous Testing

### Run All Tests

```bash
# Run unit tests
python test_semantic_layer.py

# Run agent integration tests
python test_agent_integration.py

# Check MCP server starts
python -c "from server import mcp; print(f'✓ Server: {mcp.name}, Tools: {len(mcp._tool_manager._tools)}')"
```

### Automated Test Script

```bash
#!/bin/bash
# test_all.sh

echo "Running AWS Semantic Layer Tests..."

echo "1. Testing Orchestrator..."
python test_semantic_layer.py || exit 1

echo "2. Testing MCP Server..."
python -c "from server import mcp; assert mcp.name == 'aws-semantic-layer'" || exit 1

echo "3. Testing Agent Integration..."
python test_agent_integration.py || exit 1

echo "✅ All tests passed!"
```

---

## Troubleshooting

### Issue: "DATAZONE_DOMAIN_ID not set"

**Solution:**
```bash
cp .env.example .env
# Edit .env with your domain ID
```

### Issue: "Table not found"

**Solution:**
```bash
# Verify Glue tables exist
aws glue get-tables --database-name governed_truth_db --region us-east-1
```

### Issue: "DataZone search fails"

**Solution:**
This is expected if DataZone portal isn't fully configured. The semantic layer falls back to Glue catalog with default business metadata.

---

## Success Criteria

Your tests should show:

✅ Asset discovery returns 4 tables
✅ customers_good has quality 0.95 (TRUSTED)
✅ customers_bad has quality 0.62 (UNSAFE)
✅ Trust Gate blocks customers_bad
✅ Trust Gate allows customers_good
✅ SQL templates are generated correctly
✅ Business metadata includes descriptions and glossary terms

---

## Next Steps

After testing locally:

1. **Deploy MCP Server** - Make it available to agents
2. **Integrate with Agent** - Connect to Claude Desktop or other MCP clients
3. **Add AWS Data Processing MCP** - For actual query execution
4. **Monitor Usage** - Track which assets are accessed
5. **Enhance Metadata** - Add more business context to DataZone

---

## Quick Test Command

```bash
# One-line test
cd governed-truth-mcp && python test_semantic_layer.py && echo "✅ Tests passed!"
```
