# Using Bedrock with CopilotKit via LiteLLM Proxy

CopilotKit doesn't natively support AWS Bedrock. To use Bedrock, you need a proxy that translates OpenAI API calls to Bedrock API calls.

## Option 1: Use OpenAI (Simplest)

1. Get an OpenAI API key from https://platform.openai.com/api-keys
2. Add to `.env.local`:
   ```bash
   OPENAI_API_KEY=sk-your-actual-key-here
   ```
3. Restart the dev server

## Option 2: Use LiteLLM Proxy for Bedrock

LiteLLM provides an OpenAI-compatible proxy for Bedrock.

### Install LiteLLM

```bash
pip install litellm[proxy]
```

### Create LiteLLM Config

Create `litellm_config.yaml`:

```yaml
model_list:
  - model_name: claude-sonnet
    litellm_params:
      model: bedrock/anthropic.claude-sonnet-4-20250514-v1:0
      aws_region_name: us-east-1
      # AWS credentials from ~/.aws/credentials

general_settings:
  master_key: sk-1234  # Any string, used as API key
```

### Start LiteLLM Proxy

```bash
litellm --config litellm_config.yaml --port 8080
```

### Configure CopilotKit

Update `.env.local`:

```bash
OPENAI_API_KEY=sk-1234  # Must match master_key in config
OPENAI_BASE_URL=http://localhost:8080
```

Update `src/lib/bedrock-adapter.ts`:

```typescript
import { OpenAIAdapter } from "@copilotkit/runtime";
import OpenAI from "openai";

export function createBedrockAdapter() {
  const openai = new OpenAI({
    apiKey: process.env.OPENAI_API_KEY!,
    baseURL: process.env.OPENAI_BASE_URL || "https://api.openai.com/v1",
  });

  return new OpenAIAdapter({ 
    openai,
    model: "claude-sonnet",  // Matches model_name in litellm_config.yaml
  });
}
```

### Restart Next.js

```bash
npm run dev:ui
```

## Option 3: Use Anthropic Directly

If you have an Anthropic API key:

```bash
npm install @anthropic-ai/sdk
```

Update `src/lib/bedrock-adapter.ts`:

```typescript
import { AnthropicAdapter } from "@copilotkit/runtime";
import Anthropic from "@anthropic-ai/sdk";

export function createBedrockAdapter() {
  const anthropic = new Anthropic({
    apiKey: process.env.ANTHROPIC_API_KEY!,
  });

  return new AnthropicAdapter({ 
    anthropic,
    model: "claude-sonnet-4-20250514",
  });
}
```

Add to `.env.local`:
```bash
ANTHROPIC_API_KEY=your_anthropic_key_here
```

## Current Status

The app is currently configured for OpenAI. You need to either:
- Add an OpenAI API key to `.env.local`
- Or set up one of the alternatives above

Without a valid API key, the chat will not work.
