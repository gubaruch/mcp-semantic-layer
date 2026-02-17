# Bedrock Chat UI - Quick Start Guide

## ✅ What We Built

A clean, simple chat interface that uses AWS Bedrock (Claude Sonnet 4) directly with the semantic layer - no CopilotKit, no AG-UI dependencies.

## 🚀 Running the Application

The server is already running on: **http://localhost:8080**

Open your browser and navigate to that URL to start chatting!

## 🎯 Features

### Direct Bedrock Integration
- Uses AWS Bedrock's native API with streaming
- Claude Sonnet 4 model
- Tool calling for semantic layer operations

### Three Semantic Layer Tools
1. **semantic_discover** - Find data assets by business terms
2. **semantic_validate** - Check quality thresholds (85% trust gate)
3. **semantic_get_metadata** - Get complete asset metadata

### Real-time Streaming
- See Claude's responses as they're generated
- Watch tool calls happen in real-time
- View tool results inline

## 💬 Try These Questions

### Basic Discovery
```
Find all customer-related tables
```

### Quality Check
```
Check if the orders table meets quality standards
```

### Metadata Request
```
Show me the columns in the orders table
```

### Complex Query
```
What tables are available and which ones have the best quality scores?
```

## 🔧 How It Works

```
Browser (localhost:8080)
  ↓
Flask Server (bedrock_chat_ui.py)
  ↓
AWS Bedrock API (Claude Sonnet 4)
  ↓
Tool Calls → Semantic Layer Functions
  ↓
AWS Glue / S3
```

### Tool Execution Flow

1. User asks a question
2. Claude decides which tool(s) to call
3. Flask server executes the tool
4. Results are sent back to Claude
5. Claude formats a natural language response
6. Response streams to the browser

## 📁 Files

- `bedrock_chat_ui.py` - Flask server with Bedrock integration
- `templates/bedrock_chat.html` - Chat UI
- `BEDROCK_CHAT_GUIDE.md` - This guide

## 🎨 UI Features

- Clean, modern design
- Gradient background
- Message bubbles for user/assistant
- Tool call indicators (yellow boxes)
- Tool result displays (blue boxes)
- Typing indicator
- Suggestion chips
- Auto-scroll

## 🔍 Debugging

### Check Server Logs
The Flask server shows:
- Tool calls being made
- Results being returned
- Any errors

### Browser Console
Open DevTools (F12) to see:
- Network requests to `/api/chat`
- Streaming events
- JavaScript errors

## 📊 Example Interaction

**You:** Check if the orders table meets quality standards

**Claude:** 
🔧 Calling tool: semantic_discover
[Shows discovery results]

🔧 Calling tool: semantic_validate  
[Shows validation results]

The orders table has a quality score of 100% (1.0/1.0) which exceeds the trust gate threshold of 85%. Access is GRANTED. The table has 7 columns including order_id, customer_id, order_date, product_id, quantity, amount, and status.

## 🛠️ Technical Details

### Bedrock Model
- Model ID: `anthropic.claude-sonnet-4-20250514-v1:0`
- Max tokens: 4096
- Temperature: 0.7
- Streaming: Yes

### AWS Configuration
- Region: us-east-1 (from .env)
- Credentials: Loaded from ~/.aws/credentials
- Glue Catalog: Default
- Trust Threshold: 85%

## 🎉 Advantages Over CopilotKit

1. **No Provider Issues** - Direct Bedrock API, no adapter needed
2. **Simpler Stack** - Just Flask + Bedrock, no complex dependencies
3. **Full Control** - Complete control over tool execution
4. **Better Debugging** - Clear logs and error messages
5. **Faster** - No intermediate layers

## 🚦 Next Steps

1. Open http://localhost:8080
2. Try the suggested questions
3. Explore your data with natural language
4. Watch the tools execute in real-time

Enjoy your governed AI-enhanced data access! 🛡️
