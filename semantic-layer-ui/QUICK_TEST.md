# Quick Test Guide

## Services Running

✅ **Next.js UI**: http://localhost:3000 (Process 25)
✅ **Semantic Layer API**: http://localhost:5000 (Process 29)
✅ **Python Agent**: http://localhost:8000 (Process 19)

## Test the Integration

### 1. Open the UI
Open your browser to: **http://localhost:3000**

### 2. Test Questions

Try asking these questions in the chat:

#### Basic Discovery
```
Find all customer-related tables
```

#### Quality Check
```
Check if the orders table meets quality standards
```

#### Metadata Request
```
Show me the columns in the orders table
```

## What Should Happen

1. **Claude (Bedrock)** receives your question
2. **CopilotKit** determines which action to call
3. **Server Actions** make HTTP requests to semantic layer API (port 5000)
4. **Semantic Layer** queries AWS Glue and returns governed data
5. **Claude** formats the response for you

## Debugging

### Check Browser Console
Open DevTools (F12) and look for:
- Network requests to `/api/copilotkit`
- Any JavaScript errors
- Action calls being made

### Check Server Logs
The semantic layer server (Process 29) will show:
```
Discovery request: query=orders, terms=None
```

### Check Next.js Logs
Process 25 will show:
```
POST /api/copilotkit 200 in XXms
```

## Expected Results

When you ask "Check if the orders table meets quality standards":

1. Claude should call `semantic_discover` to find the orders table
2. Then call `semantic_validate` with the asset ID
3. Return something like:
   ```
   The orders table has a quality score of 100% (1.0/1.0) which exceeds 
   the trust gate threshold of 85%. Access is GRANTED.
   ```

## Troubleshooting

### No Response
- Check browser console for errors
- Verify semantic layer server is responding: `curl http://localhost:5000/health`
- Check Next.js process output for errors

### "Unknown provider" Error
- This means Bedrock adapter isn't configured correctly
- Check that AWS credentials are loaded
- Verify AWS_REGION is set in `.env.local`

### Actions Not Being Called
- Claude might not understand which action to use
- Try being more explicit: "Use semantic_discover to find orders"
- Check that actions are registered in `page.tsx`
