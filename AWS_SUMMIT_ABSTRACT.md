# AWS Tel Aviv Summit 2026 - Session Abstract

## Title (70 characters max)
**Governed AI: MCP Semantic Layer Extension for Trusted Data Access**

## Abstract (100 words max)

AI agents need governed data access, not just raw database connections. We present the first formal MCP protocol extension for semantic layers—standardizing how AI agents discover, validate, and query data with built-in quality gates. Our reference implementation uses AWS Glue, S3, Textract, and Comprehend to unify structured and unstructured data behind a business-first API. Agents search by business terms ("customer revenue"), validate quality thresholds before querying, and discover relationships automatically. Live demo shows Claude accessing governed AWS data through trust gates, preventing AI hallucinations from low-quality data. Open-source implementation ready for production deployment.

---

## Extended Details (for organizers)

### Session Type
Technical Deep Dive / Live Demo

### Duration
45 minutes (30 min presentation + 15 min demo/Q&A)

### Target Audience
- Data engineers building AI-ready data platforms
- Solutions architects designing governed data access
- AI/ML practitioners integrating LLMs with enterprise data
- Data governance teams enabling AI adoption

### Key Takeaways
1. How to extend MCP protocol for domain-specific capabilities
2. Building semantic layers that AI agents can understand
3. Implementing trust gates to prevent AI hallucinations
4. AWS services for governed AI data access (Glue, DataZone, S3, Bedrock)
5. Production-ready patterns for AI + data governance

### AWS Services Featured
- AWS Glue Data Catalog
- Amazon DataZone
- Amazon S3
- Amazon Textract
- Amazon Comprehend
- Amazon Bedrock (optional)
- Amazon Athena

### Demo Flow (15 minutes)
1. **Problem**: Show AI agent hallucinating from low-quality data
2. **Solution**: Introduce semantic layer with trust gate
3. **Discovery**: Agent finds "customer revenue" data by business terms
4. **Validation**: Trust gate blocks low-quality data (72% quality score)
5. **Alternative**: Agent uses high-quality alternative (95% quality score)
6. **Query**: Agent gets SQL template and executes via Athena
7. **Relationships**: Agent discovers related data automatically
8. **Unified Search**: Agent searches across tables and documents

### Innovation Highlights
- **First formal MCP extension for semantic layers** (like MCP Apps for UI)
- **Protocol-level governance** (not application-level)
- **Backend-agnostic design** (AWS reference, works with Snowflake/Databricks)
- **Production-ready** (open-source, 3,500+ lines of code)
- **Business-first API** (agents think in business terms, not SQL)

### Code Repository
- GitHub: [governed-truth-mcp](https://github.com/your-org/governed-truth-mcp)
- License: MIT
- Status: Production-ready v0.1.0

### Speaker Bio
[Your name], [Your title] at [Your company]. Expert in data governance, semantic layers, and AI integration. Contributor to MCP protocol extensions. Previously [relevant experience].

---

## Alternative Titles (if needed)

1. **Building Trust Gates: AI Agents Meet Data Governance on AWS** (63 chars)
2. **MCP Semantic Layer: Preventing AI Hallucinations with AWS** (60 chars)
3. **Governed AI Data Access: A New MCP Protocol Extension** (57 chars)
4. **From Raw Data to Trusted AI: Semantic Layers on AWS** (55 chars)

## Alternative Abstracts (if word count differs)

### 75-word version
AI agents need governed data access. We present the first MCP protocol extension for semantic layers, standardizing how agents discover and query data with quality gates. Using AWS Glue, S3, and AI services, we unify structured and unstructured data behind a business-first API. Agents validate quality thresholds before querying, preventing hallucinations. Live demo shows Claude accessing governed AWS data through trust gates. Open-source, production-ready implementation included.

### 50-word version
First MCP protocol extension for semantic layers: AI agents discover data by business terms, validate quality gates, and query governed data. AWS reference implementation uses Glue, S3, Textract, Comprehend. Live demo shows Claude preventing hallucinations through trust gates. Open-source and production-ready.

---

## Session Outline (for reference)

### Part 1: The Problem (5 minutes)
- AI agents need data access
- Current approach: Direct database connections
- Problem: No governance, no quality checks
- Result: AI hallucinations from bad data

### Part 2: The Solution (10 minutes)
- Introduce semantic layer concept
- MCP protocol extension (like MCP Apps)
- Trust gate primitive
- Business-first API design

### Part 3: Architecture (10 minutes)
- Backend abstraction layer
- AWS reference implementation
- Core components (discovery, quality, trust gate)
- Standard tool signatures

### Part 4: Live Demo (15 minutes)
- Show real AWS environment
- Agent discovers data
- Trust gate blocks low-quality data
- Agent uses alternative
- Query execution
- Relationship discovery

### Part 5: Q&A (10 minutes)
- Implementation questions
- AWS integration details
- Production deployment
- Community feedback

---

## Marketing Tagline
**"Stop AI Hallucinations at the Source: Governed Data Access for AI Agents"**

## Social Media Teaser
🤖 AI agents + 🛡️ Data governance = 🎯 Trusted insights

See the first MCP protocol extension for semantic layers at #AWSSummit Tel Aviv 2026. Live demo: Claude accessing governed AWS data through trust gates.

#AI #DataGovernance #AWS #MCP #SemanticLayer
