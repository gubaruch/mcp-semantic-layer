#!/bin/bash
# Quick test runner for AWS Semantic Layer MCP Server

# Get script directory
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

echo "========================================================================"
echo "  AWS SEMANTIC LAYER MCP SERVER - TEST SUITE"
echo "========================================================================"
echo ""

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Test 1: Orchestrator
echo "Test 1: Semantic Layer Orchestrator"
echo "------------------------------------"
python test_semantic_layer.py
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓ Orchestrator tests passed${NC}"
else
    echo -e "${RED}✗ Orchestrator tests failed${NC}"
    exit 1
fi
echo ""

# Test 2: MCP Server
echo "Test 2: MCP Server Configuration"
echo "---------------------------------"
python -c "
from server import mcp
print(f'Server Name: {mcp.name}')
print(f'Tools: {len(mcp._tool_manager._tools)}')
assert mcp.name == 'aws-semantic-layer', 'Wrong server name'
assert len(mcp._tool_manager._tools) == 4, 'Wrong number of tools'
print('✓ MCP server configured correctly')
"
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓ MCP server tests passed${NC}"
else
    echo -e "${RED}✗ MCP server tests failed${NC}"
    exit 1
fi
echo ""

# Test 3: Agent Integration (optional)
echo "Test 3: Agent Integration (Optional)"
echo "------------------------------------"
echo -e "${YELLOW}This test requires AWS Bedrock access.${NC}"
read -p "Run agent integration test? (y/n): " -n 1 -r
echo ""
if [[ $REPLY =~ ^[Yy]$ ]]; then
    python test_agent_integration.py
    if [ $? -eq 0 ]; then
        echo -e "${GREEN}✓ Agent integration tests passed${NC}"
    else
        echo -e "${YELLOW}⚠ Agent integration tests skipped or failed${NC}"
    fi
else
    echo -e "${YELLOW}⚠ Agent integration tests skipped${NC}"
fi
echo ""

# Summary
echo "========================================================================"
echo "  TEST SUMMARY"
echo "========================================================================"
echo -e "${GREEN}✓ Semantic Layer Orchestrator: PASSED${NC}"
echo -e "${GREEN}✓ MCP Server Configuration: PASSED${NC}"
echo ""
echo "All core tests passed! The semantic layer is ready to use."
echo ""
echo "Next steps:"
echo "1. Start the MCP server: python server.py"
echo "2. Connect an AI agent to the server"
echo "3. Test the full workflow with real queries"
echo ""
