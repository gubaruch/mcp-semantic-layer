# 🤖 Agent Chat UI - Complete Guide

## 🎉 What's New

A beautiful web interface where you can chat with an AI agent (Claude Sonnet 4.5) that uses the MCP Semantic Layer Extension to answer questions about your data.

---

## 🚀 Quick Start

### Start the Agent UI

```bash
python web_agent_demo.py
```

### Open Your Browser

Navigate to: **http://localhost:5001**

### Ask Questions

Click a suggestion or type your own question:
- "Find all customer-related tables and show their quality scores"
- "What columns are in the orders table? Generate AI descriptions."
- "What metrics can I calculate from the orders table?"
- "Show me how orders connects to other tables"
- "Give me SQL to analyze revenue by region"

---

## 🏗️ Architecture

```
User Question (Web UI)
        ↓
Flask Server (Port 5001)
        ↓
Strands Agent (Claude Sonnet 4.5)
        ↓
7 MCP Semantic Layer Tools
        ↓
Semantic Layer Server
        ↓
AWS Services (Glue, S3, Bedrock, Athena)
```

---

## 💬 Chat Interface Features

### 1. Real-Time Streaming
- See agent thinking in real-time
- Watch tool calls as they happen
- View results immediately

### 2. Visual Feedback
- **Iteration Markers** - Shows agent reasoning loops
- **Thinking Blocks** - Agent's reasoning (blue)
- **Tool Calls** - Tools being used (purple)
- **Tool Results** - Success/failure (green)
- **Final Answer** - Agent's response (gray)

### 3. Quick Suggestions
Five pre-built questions you can click:
- 🔍 Find customer tables
- 📊 Analyze orders table
- 📈 Infer metrics
- 🔗 Discover relationships
- 📝 Generate query

### 4. Conversation History
- All messages persist in the chat
- Scroll to see previous interactions
- Clear visual distinction between user/agent

---

## 🔧 Available Tools

The agent has access to 7 semantic layer tools:

### 1. semantic_discover
**Purpose:** Find data assets by business terms

**Example:**
```
User: "Find all customer-related tables"
Agent: Uses semantic_discover with search_query="customer"
Result: Lists tables with quality scores
```

### 2. semantic_validate
**Purpose:** Check data quality (trust gate)

**Example:**
```
User: "Is the orders table high quality?"
Agent: Uses semantic_validate for orders table
Result: Quality score 100%, Trust Gate PASS
```

### 3. semantic_get_metadata
**Purpose:** Get detailed asset information

**Example:**
```
User: "What columns are in the customers table?"
Agent: Uses semantic_get_metadata
Result: Lists 7 columns with data types
```

### 4. semantic_generate_metadata
**Purpose:** Generate AI descriptions using Bedrock

**Example:**
```
User: "Generate descriptions for orders columns"
Agent: Uses semantic_generate_metadata
Result: AI-generated descriptions for each column
```

### 5. semantic_auto_generate
**Purpose:** Infer metrics and dimensions

**Example:**
```
User: "What metrics can I calculate?"
Agent: Uses semantic_auto_generate
Result: Infers SUM(amount), AVG(amount), COUNT(*)
```

### 6. semantic_discover_relationships
**Purpose:** Find foreign keys and connections

**Example:**
```
User: "How does orders connect to other tables?"
Agent: Uses semantic_discover_relationships
Result: Shows foreign keys to customers, products
```

### 7. semantic_get_query_template
**Purpose:** Generate SQL query templates

**Example:**
```
User: "Give me SQL to analyze revenue"
Agent: Uses semantic_get_query_template
Result: Complete SQL query with joins
```

---

## 🎯 Example Conversations

### Conversation 1: Data Discovery

**User:** "Find all customer-related tables and show their quality scores"

**Agent Response:**
```
━━━ Iteration 1 ━━━

💭 Agent Thinking:
I'll use semantic_discover to find customer-related tables

🔧 Tool: semantic_discover
{
  "search_query": "customer",
  "glossary_terms": ["customer"]
}

✓ Result: Found 2 assets

━━━ Iteration 2 ━━━

I found 2 customer-related tables in your data catalog:

1. **customers** (semantic_demo_db.customers)
   - Quality Score: 100%
   - Trust Gate: ✅ PASS
   - Contains customer information including ID, name, email, region

2. **orders** (semantic_demo_db.orders)
   - Quality Score: 100%
   - Trust Gate: ✅ PASS
   - Contains customer_id foreign key linking to customers

Both tables meet the quality threshold (>85%) and are approved for use.

✅ Completed in 2 iterations
```

---

### Conversation 2: AI Metadata Generation

**User:** "What columns are in the orders table? Generate AI descriptions."

**Agent Response:**
```
━━━ Iteration 1 ━━━

💭 Agent Thinking:
I'll first get the metadata, then generate AI descriptions

🔧 Tool: semantic_get_metadata
{"asset_id": "semantic_demo_db.orders"}

✓ Result: Retrieved 5 columns

🔧 Tool: semantic_generate_metadata
{"asset_id": "semantic_demo_db.orders"}

✓ Result: Retrieved 3 columns

━━━ Iteration 2 ━━━

The orders table has 5 columns:

1. **order_id** (bigint, primary key)
   AI: "The order_id column represents a unique identifier for each order transaction in the system"

2. **customer_id** (bigint, foreign key)
   AI: "References the customer who placed the order, linking to the customers table"

3. **amount** (decimal)
   AI: "Total order amount in USD including all items and applicable taxes"

4. **order_date** (date)
   AI: "Date when the order was placed by the customer"

5. **region** (string)
   AI: "Geographic region where the order originated"

✅ Completed in 2 iterations
```

---

### Conversation 3: Metric Inference

**User:** "What metrics can I calculate from the orders table?"

**Agent Response:**
```
━━━ Iteration 1 ━━━

💭 Agent Thinking:
I'll use semantic_auto_generate to infer metrics and dimensions

🔧 Tool: semantic_auto_generate
{"asset_id": "semantic_demo_db.orders"}

✓ Result: Inferred 3 metrics, 6 dimensions

━━━ Iteration 2 ━━━

I analyzed the orders table and found these metrics you can calculate:

**Metrics (Aggregations):**
1. **total_revenue** = SUM(amount)
   - Calculate total sales revenue across all orders

2. **average_order_value** = AVG(amount)
   - Understand typical order size

3. **order_count** = COUNT(*)
   - Track total number of orders

**Dimensions (Grouping):**
1. **order_date** (temporal)
   - Hierarchy: year → quarter → month → day
   - Use for time-series analysis

2. **region** (categorical)
   - Use for geographic analysis

3. **customer_id** (categorical)
   - Use for customer segmentation

✅ Completed in 2 iterations
```

---

## 🎨 UI Components

### Header
- Shows configuration (region, catalog, model)
- Displays trust threshold
- Clean, professional design

### Chat Area
- Scrollable message history
- Color-coded message types
- Smooth animations
- Auto-scroll to latest message

### Input Area
- Text input with Enter key support
- Send button with loading state
- Disabled during processing

### Message Types
- **User Messages** (blue, right-aligned)
- **Agent Messages** (gray, left-aligned)
- **System Messages** (yellow, centered)
- **Thinking** (light blue with border)
- **Tool Calls** (purple with border)
- **Tool Results** (green with border)

---

## 🧪 Testing

### Test the UI

1. Open http://localhost:5001
2. Click each suggestion button
3. Verify agent responds correctly
4. Check tool calls appear
5. Confirm final answers are clear

### Expected Behavior

**For each question:**
- ✅ User message appears immediately
- ✅ Iteration markers show progress
- ✅ Thinking blocks show reasoning
- ✅ Tool calls display with inputs
- ✅ Tool results show success/failure
- ✅ Final answer is clear and actionable
- ✅ Completion message shows iterations

---

## 🎤 Demo Script

### Setup (30 seconds)
```bash
# Start the agent UI
python web_agent_demo.py

# Open browser to http://localhost:5001
```

### Demo Flow (5 minutes)

**Act 1: Discovery (1 min)**
- Click "Find customer tables"
- Show: Agent discovers tables with quality scores
- Highlight: Trust gate enforcement

**Act 2: AI Metadata (1 min)**
- Click "Analyze orders table"
- Show: AI-generated column descriptions
- Highlight: Bedrock integration

**Act 3: Metrics (1 min)**
- Click "Infer metrics"
- Show: Automatically inferred metrics and dimensions
- Highlight: No manual configuration needed

**Act 4: Relationships (1 min)**
- Click "Discover relationships"
- Show: Foreign key connections
- Highlight: Automatic relationship discovery

**Act 5: Query (1 min)**
- Click "Generate query"
- Show: Complete SQL query with joins
- Highlight: Query template generation

---

## 🚨 Troubleshooting

### UI Not Loading
```bash
# Check if server is running
curl http://localhost:5001

# Check process
ps aux | grep web_agent_demo

# Restart if needed
pkill -f web_agent_demo
python web_agent_demo.py
```

### Agent Not Responding
```bash
# Check Bedrock access
aws bedrock list-foundation-models --region us-east-1

# Verify model ID
# Should be: us.anthropic.claude-sonnet-4-5-20250514-v1:0
```

### Slow Responses
```
Normal response times:
- Tool calls: 1-2 seconds each
- AI generation: 3-5 seconds
- Total conversation: 10-30 seconds

If slower:
- Check network connection
- Verify AWS region (should be us-east-1)
- Check Bedrock throttling limits
```

### Tool Errors
```bash
# Verify semantic layer is working
python test_agent_integration_quick.py

# Check Glue tables
aws glue get-tables --database-name semantic_demo_db
```

---

## 🎯 Success Metrics

**UI Performance:**
- ✅ Page loads in <2 seconds
- ✅ Messages appear instantly
- ✅ Streaming works smoothly
- ✅ No UI freezing

**Agent Performance:**
- ✅ Responds in 2-5 iterations
- ✅ Uses appropriate tools
- ✅ Provides clear answers
- ✅ Shows reasoning process

**User Experience:**
- ✅ Intuitive interface
- ✅ Clear visual feedback
- ✅ Helpful suggestions
- ✅ Professional appearance

---

## 🚀 Next Steps

### For Demo
1. ✅ Agent UI complete
2. ✅ Claude Sonnet 4.5 integrated
3. ✅ Streaming responses working
4. 🎯 Practice demo flow
5. 🎯 Prepare backup screenshots

### For Development
- Add conversation history persistence
- Implement user authentication
- Add export functionality (PDF, JSON)
- Create admin dashboard

### For Production
- Add rate limiting
- Implement caching
- Add monitoring/logging
- Deploy to AWS (ECS, Lambda)

---

## 📚 Related Files

- `web_agent_demo.py` - Flask server with agent integration
- `templates/agent_chat.html` - Chat UI
- `strands_semantic_agent.py` - CLI agent (updated to Sonnet 4.5)
- `test_agent_integration_quick.py` - Integration tests
- `AGENT_INTEGRATION_GUIDE.md` - Complete integration guide

---

## 🎉 You're Ready!

**The agent chat UI is running at: http://localhost:5001**

**Features:**
- ✅ Beautiful chat interface
- ✅ Real-time streaming responses
- ✅ Claude Sonnet 4.5 powered
- ✅ 7 semantic layer tools
- ✅ Visual feedback for all actions
- ✅ Quick suggestion buttons

**Open your browser and start chatting with your data! 🚀**
