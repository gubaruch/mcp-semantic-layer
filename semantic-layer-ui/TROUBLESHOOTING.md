# Troubleshooting AG-UI Integration

## HTTP 422 Error: Field Required

If you see errors like:
```
HTTP 422: {"detail":[{"type":"missing","loc":["body","threadId"],"msg":"Field required"...
```

This indicates a protocol mismatch between CopilotKit frontend and AG-UI backend.

### Solution

1. **Update dependencies to compatible versions:**

```bash
cd semantic-layer-ui

# Update Node.js packages
npm install

# Update Python agent packages
cd agent
uv sync
cd ..
```

2. **Verify environment variables:**

Check `.env.local` contains:
```
STRANDS_AGENT_URL=http://localhost:8000
```

3. **Restart both servers:**

```bash
# Terminal 1: Start the agent backend
npm run dev:agent

# Terminal 2: Start the Next.js frontend
npm run dev:ui
```

4. **Check versions match:**
   - `@ag-ui/client`: ^0.1.0 or higher
   - `ag-ui-protocol`: >=0.1.7
   - `ag_ui_strands`: >=0.1.2

## Agent Not Connecting

If the agent doesn't connect:

1. Verify the backend is running on port 8000
2. Check browser console for CORS errors
3. Ensure AWS credentials are configured
4. Check the agent logs for errors

## Quality Threshold Issues

If assets aren't passing the trust gate:

1. Check `TRUST_THRESHOLD` environment variable (default: 0.85)
2. Verify data quality scores in AWS Glue Data Quality
3. Review asset metadata completeness

## Common Issues

### Port Already in Use
```bash
# Kill process on port 8000
lsof -ti:8000 | xargs kill -9

# Or use a different port
AGENT_PORT=8001 npm run dev:agent
```

### AWS Credentials Not Found
```bash
# Configure AWS CLI
aws configure

# Or set environment variables
export AWS_ACCESS_KEY_ID=your_key
export AWS_SECRET_ACCESS_KEY=your_secret
export AWS_REGION=us-east-1
```

### Module Import Errors
```bash
# Reinstall Python dependencies
cd agent
rm -rf .venv
uv sync
```
