# Bedrock Integration Complete ✅

## What's Working

The semantic layer UI is now running with:

- **Frontend**: Next.js + CopilotKit UI at http://localhost:3000
- **AI Model**: Amazon Bedrock (Claude Sonnet 4) via LangChain adapter
- **Semantic Layer Actions**: Three CopilotKit actions integrated:
  - `semantic_discover` - Find data assets by business terms
  - `semantic_validate` - Check quality thresholds (85% trust gate)
  - `semantic_get_metadata` - Get asset metadata and governance info

## Architecture

```
┌─────────────────┐
│   Browser UI    │
│  (localhost:3000)│
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  CopilotKit     │
│  Next.js API    │
│  /api/copilotkit│
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Bedrock Adapter │
│  (LangChain)    │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Amazon Bedrock  │
│ Claude Sonnet 4 │
└─────────────────┘
         │
         ▼
┌─────────────────┐
│ Semantic Layer  │
│ Server Actions  │
│ (localhost:5000)│
└─────────────────┘
```

## Configuration

### Environment Variables (.env.local)
```bash
NEXT_PUBLIC_APP_TITLE="MCP Semantic Layer"
AWS_REGION=us-east-1
# AWS credentials from ~/.aws/credentials
```

### AWS Credentials
The app uses your AWS CLI credentials automatically from `~/.aws/credentials`.

## Running the Application

Both servers are currently running:

1. **Next.js Frontend**: http://localhost:3000
   - Process ID: 24
   - Command: `npm run dev:ui`

2. **Python Agent Backend**: http://localhost:8000 (not currently used)
   - Process ID: 19
   - Command: `npm run dev:agent`

## Testing

Open http://localhost:3000 and try:

1. **Discover Assets**:
   - "Find all customer-related tables"
   - "Show me high-quality data assets"

2. **Validate Quality**:
   - "Check if the orders table meets quality standards"
   - "What's the quality score for the customers table?"

3. **Get Metadata**:
   - "Show me the columns in the products table"
   - "What data types are in the transactions table?"

## How It Works

1. User types a message in the CopilotKit chat
2. Message goes to `/api/copilotkit` endpoint
3. Bedrock adapter sends to Claude Sonnet 4 with available tools
4. Claude decides which semantic layer action to call
5. Server action makes HTTP request to semantic layer server (port 5000)
6. Results are returned to Claude
7. Claude formats response for user

## Next Steps

To fully integrate with the semantic layer:

1. Start the semantic layer server on port 5000:
   ```bash
   python semantic_layer_server.py
   ```

2. Or update `SEMANTIC_LAYER_URL` in `src/actions/semantic-layer.ts` to point to your deployed server

## Troubleshooting

### No response from AI
- Check AWS credentials: `aws sts get-caller-identity`
- Verify Bedrock model access in your region
- Check browser console for errors

### Semantic layer actions failing
- Ensure semantic layer server is running on port 5000
- Check server logs for errors
- Verify AWS Glue catalog is configured

### Port conflicts
- Next.js: Change port with `PORT=3001 npm run dev:ui`
- Agent: Change port with `AGENT_PORT=8001 npm run dev:agent`
