# Testing the Semantic Layer UI with Bedrock

## Current Status ✅

All services are running:
- **Next.js UI**: http://localhost:3000 (Process 25)
- **Semantic Layer Server**: Starting on port 5000 (Process 27)
- **AI Model**: AWS Bedrock Claude Sonnet 4 via LangChain

## How to Test

### 1. Open the UI

Navigate to http://localhost:3000 in your browser. You should see:
- A purple/blue themed interface
- "MCP Semantic Layer" title
- A chat sidebar on the right (open by default)
- Initial greeting message

### 2. Test Basic Chat

Try a simple question first to verify Bedrock is working:
```
Hello! Can you help me understand what you can do?
```

Expected: Claude should respond explaining it can help with data discovery, quality validation, and metadata retrieval.

### 3. Test Semantic Layer Actions

Once basic chat works, try these queries:

#### Discover Assets
```
Find all customer-related tables
```

Expected: Claude will call `semantic_discover` action and show tables with "customer" in the name, along with quality scores.

#### Validate Quality
```
Check if the orders table meets quality standards
```

Expected: Claude will call `semantic_validate` action and report:
- Quality score (0-100%)
- Trust gate status (passed/failed at 85% threshold)
- Quality dimensions (completeness, accuracy, freshness)

#### Get Metadata
```
Show me the columns in the products table
```

Expected: Claude will call `semantic_get_metadata` action and display:
- Column names and data types
- Nullable/primary key indicators
- Overall quality score

### 4. Check the Logs

Monitor the terminal outputs:

**Next.js logs** (Process 25):
```bash
# Should show successful API calls
POST /api/copilotkit 200 in XXms
```

**Semantic Layer Server logs** (Process 27):
```bash
# Should show when actions are called
INFO: Discovering assets with query: customer
INFO: Validating asset: orders_table
```

### 5. Troubleshooting

#### No Response from AI
- Check browser console (F12) for errors
- Verify AWS credentials: `aws sts get-caller-identity`
- Check Bedrock model access in us-east-1

#### Semantic Layer Actions Fail
- Ensure semantic layer server is running on port 5000
- Check AWS Glue catalog is accessible
- Verify S3 bucket exists and is accessible

#### Connection Errors
```bash
# Check if servers are running
lsof -ti:3000  # Next.js
lsof -ti:5000  # Semantic layer
```

## Expected Behavior

When you ask a question:
1. Your message appears in the chat
2. Claude (via Bedrock) processes it
3. If data-related, Claude calls semantic layer actions
4. Results are formatted and displayed
5. Claude provides a natural language summary

## Sample Conversation

```
You: Find customer tables with high quality scores

Claude: I'll search for customer-related tables and check their quality.
[Calls semantic_discover with search_query="customer"]

I found 3 customer-related tables:
1. customers_good (Quality: 92% ✅)
2. customer_orders (Quality: 88% ✅)
3. customers_bad (Quality: 45% ❌)

The first two tables pass the 85% trust gate threshold and are safe to use.
Would you like me to show you the columns in any of these tables?
```

## Quick Commands

```bash
# Restart Next.js
cd semantic-layer-ui
npm run dev:ui

# Restart Semantic Layer Server
python semantic_layer_server.py

# Check AWS credentials
aws sts get-caller-identity

# Test semantic layer directly
curl -X POST http://localhost:5000/discover \
  -H "Content-Type: application/json" \
  -d '{"search_query":"customer"}'
```

## Success Criteria

✅ Chat interface loads
✅ Can send messages
✅ Claude responds via Bedrock
✅ Semantic layer actions execute
✅ Results display in chat
✅ No errors in console/logs
