# Setup Guide

## Current Status

The application has been configured to use CopilotKit with OpenAI instead of the AG-UI/Strands integration due to protocol compatibility issues between `@ag-ui/client` v0.0.42 and the backend.

## Required Setup

### 1. Get an OpenAI API Key

1. Go to https://platform.openai.com/api-keys
2. Create a new API key
3. Copy the key

### 2. Configure Environment

Edit `.env.local` and add your OpenAI API key:

```bash
OPENAI_API_KEY=sk-your-actual-key-here
NEXT_PUBLIC_APP_TITLE="MCP Semantic Layer"
```

### 3. Start the Application

```bash
# The servers should already be running, but if not:

# Terminal 1: Agent backend (not currently used)
npm run dev:agent

# Terminal 2: Next.js frontend
npm run dev:ui
```

### 4. Access the Application

Open http://localhost:3000 in your browser.

## Architecture

The current setup uses:
- **Frontend**: Next.js + CopilotKit UI
- **Backend**: CopilotKit Runtime with OpenAI adapter
- **AI Model**: OpenAI GPT (via CopilotKit)

The semantic layer tools are currently not integrated. To integrate them, you would need to:

1. Convert the Python tools to TypeScript/JavaScript
2. Use CopilotKit's `useCopilotAction` hooks
3. Call the semantic layer server from the frontend actions

## Alternative: Use Native Python Backend

If you want to use the Python semantic layer agent directly, you have two options:

### Option A: Wait for AG-UI Protocol Update

Monitor for updates to `@ag-ui/client` that are compatible with `ag_ui_strands` v0.1.1+

### Option B: Use LangGraph Cloud or Custom Integration

1. Deploy the semantic layer agent to LangGraph Cloud
2. Use CopilotKit's LangGraph adapter
3. Or build a custom adapter following CopilotKit's agent protocol

## Testing Without OpenAI

If you don't have an OpenAI API key, you can test the UI without the AI functionality by commenting out the CopilotKit provider in `src/app/layout.tsx`.
