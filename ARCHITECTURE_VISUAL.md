# MCP Semantic Layer - Architecture Visual

## 🎯 High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                         USER INTERFACE                               │
│                    http://localhost:8080                             │
│                                                                       │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │  Chat UI (templates/bedrock_chat.html)                       │  │
│  │  • Message input/output                                       │  │
│  │  • Streaming responses                                        │  │
│  │  • Tool call visualization                                    │  │
│  └──────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────┘
                              ↓ HTTP POST /api/chat
                              ↓ (SSE Streaming)
┌─────────────────────────────────────────────────────────────────────┐
│                      FLASK APPLICATION                               │
│                   (bedrock_chat_ui.py)                              │
│                                                                       │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │  Chat Endpoint                                                │  │
│  │  • Receives user messages                                     │  │
│  │  • Manages conversation history                               │  │
│  │  • Streams responses back to UI                               │  │
│  └──────────────────────────────────────────────────────────────┘  │
│                              ↓                                        │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │  Tool Executor                                                │  │
│  │  • semantic_discover()                                        │  │
│  │  • semantic_validate()                                        │  │
│  │  • semantic_get_metadata()                                    │  │
│  └──────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────┘
                              ↓
                    ┌─────────┴─────────┐
                    ↓                   ↓
┌──────────────────────────┐  ┌──────────────────────────┐
│   AWS BEDROCK            │  │  SEMANTIC LAYER          │
│                          │  │  COMPONENTS              │
│  Model:                  │  │                          │
│  Claude Sonnet 4         │  │  ┌────────────────────┐ │
│  (Inference Profile)     │  │  │ Discovery Engine   │ │
│                          │  │  │ • Asset search     │ │
│  Features:               │  │  │ • Glossary match   │ │
│  • Tool calling          │  │  └────────────────────┘ │
│  • Streaming responses   │  │                          │
│  • Context management    │  │  ┌────────────────────┐ │
│                          │  │  │ Quality Framework  │ │
│  Tools Defined:          │  │  │ • Score calc       │ │
│  1. semantic_discover    │  │  │ • Rule evaluation  │ │
│  2. semantic_validate    │  │  └────────────────────┘ │
│  3. semantic_get_metadata│  │                          │
│                          │  │  ┌────────────────────┐ │
└──────────────────────────┘  │  │ Trust Gate         │ │
                              │  │ • 85% threshold    │ │
                              │  │ • Access control   │ │
                              │  └────────────────────┘ │
                              └──────────────────────────┘
                                          ↓
                              ┌───────────┴───────────┐
                              ↓                       ↓
                    ┌──────────────────┐   ┌──────────────────┐
                    │  AWS GLUE        │   │  AWS S3          │
                    │                  │   │                  │
                    │  • Data Catalog  │   │  • Documents     │
                    │  • Tables        │   │  • Metadata      │
                    │  • Columns       │   │  • Unstructured  │
                    │  • Quality Rules │   │    data          │
                    └──────────────────┘   └──────────────────┘
```

## 🔄 Request Flow (Example: "Check if orders table meets quality standards")

```
1. USER TYPES QUESTION
   ┌─────────────────────────────────────┐
   │ "Check if orders table meets        │
   │  quality standards"                 │
   └─────────────────────────────────────┘
                    ↓
2. FLASK RECEIVES REQUEST
   ┌─────────────────────────────────────┐
   │ POST /api/chat                      │
   │ Body: { messages: [...] }           │
   └─────────────────────────────────────┘
                    ↓
3. BEDROCK PROCESSES WITH TOOLS
   ┌─────────────────────────────────────┐
   │ Claude analyzes question            │
   │ Decides to call:                    │
   │ 1. semantic_discover("orders")      │
   └─────────────────────────────────────┘
                    ↓
4. TOOL EXECUTION #1: DISCOVER
   ┌─────────────────────────────────────┐
   │ discovery_engine.discover()         │
   │   ↓                                 │
   │ GlueHandler.search_assets()         │
   │   ↓                                 │
   │ AWS Glue API: GetTables()           │
   │   ↓                                 │
   │ Returns: semantic_demo_db.orders    │
   └─────────────────────────────────────┘
                    ↓
5. BEDROCK RECEIVES RESULT
   ┌─────────────────────────────────────┐
   │ Tool result: {                      │
   │   assets: [{                        │
   │     id: "semantic_demo_db.orders",  │
   │     name: "orders",                 │
   │     quality_score: 1.0              │
   │   }]                                │
   │ }                                   │
   └─────────────────────────────────────┘
                    ↓
6. BEDROCK CALLS SECOND TOOL
   ┌─────────────────────────────────────┐
   │ Claude decides to validate:         │
   │ semantic_validate(                  │
   │   "semantic_demo_db.orders"         │
   │ )                                   │
   └─────────────────────────────────────┘
                    ↓
7. TOOL EXECUTION #2: VALIDATE
   ┌─────────────────────────────────────┐
   │ trust_gate.validate()               │
   │   ↓                                 │
   │ quality_framework.assess_quality()  │
   │   ↓                                 │
   │ GlueHandler.get_quality_rules()     │
   │   ↓                                 │
   │ AWS Glue Data Quality API           │
   │   ↓                                 │
   │ Returns: {                          │
   │   quality_score: 1.0,               │
   │   trust_gate_passed: true,          │
   │   access_level: "GRANTED"           │
   │ }                                   │
   └─────────────────────────────────────┘
                    ↓
8. BEDROCK GENERATES RESPONSE
   ┌─────────────────────────────────────┐
   │ "The orders table has a quality     │
   │  score of 100% (1.0/1.0) which      │
   │  exceeds the trust gate threshold   │
   │  of 85%. Access is GRANTED."        │
   └─────────────────────────────────────┘
                    ↓
9. FLASK STREAMS TO UI
   ┌─────────────────────────────────────┐
   │ SSE Stream:                         │
   │ data: {"type":"tool_start",...}     │
   │ data: {"type":"tool_result",...}    │
   │ data: {"type":"text","content":"The│
   │ data: {"type":"text","content":" or"│
   │ data: {"type":"done"}               │
   └─────────────────────────────────────┘
                    ↓
10. USER SEES RESPONSE
   ┌─────────────────────────────────────┐
   │ 🔧 Calling tool: semantic_discover  │
   │ [Result: orders table found]        │
   │                                     │
   │ 🔧 Calling tool: semantic_validate  │
   │ [Result: quality score 100%]        │
   │                                     │
   │ The orders table has a quality      │
   │ score of 100%...                    │
   └─────────────────────────────────────┘
```

## 📦 Component Details

### Frontend Layer
```
┌─────────────────────────────────────────┐
│ templates/bedrock_chat.html             │
├─────────────────────────────────────────┤
│ • HTML/CSS/JavaScript                   │
│ • Server-Sent Events (SSE) client       │
│ • Message rendering                     │
│ • Tool call visualization               │
│ • Auto-scroll, typing indicators        │
└─────────────────────────────────────────┘
```

### Application Layer
```
┌─────────────────────────────────────────┐
│ bedrock_chat_ui.py                      │
├─────────────────────────────────────────┤
│ Flask Routes:                           │
│ • GET  /           → Serve UI           │
│ • POST /api/chat   → Handle chat        │
│                                         │
│ Bedrock Integration:                    │
│ • boto3 bedrock-runtime client          │
│ • invoke_model_with_response_stream()   │
│ • Tool definition & execution           │
│                                         │
│ Semantic Layer Init:                    │
│ • GlueStructuredHandler                 │
│ • S3UnstructuredHandler                 │
│ • QualityAssessmentFramework            │
│ • TrustGateEnforcer                     │
│ • AssetDiscoveryEngine                  │
└─────────────────────────────────────────┘
```

### Semantic Layer Core
```
┌─────────────────────────────────────────┐
│ semantic_layer/                         │
├─────────────────────────────────────────┤
│ core/                                   │
│ ├── discovery.py      → Asset search   │
│ ├── quality.py        → Score calc     │
│ ├── trust_gate.py     → Access control │
│ ├── relationships.py  → FK discovery   │
│ └── search.py         → Unified search │
│                                         │
│ aws/                                    │
│ ├── glue_handler.py   → Catalog API    │
│ ├── s3_handler.py     → Document API   │
│ ├── datazone_handler.py → Governance   │
│ └── relationship_handler.py → Links    │
│                                         │
│ models/                                 │
│ ├── asset.py          → Data models    │
│ ├── config.py         → Configuration  │
│ └── governance.py     → Quality models │
└─────────────────────────────────────────┘
```

### AWS Services
```
┌─────────────────────────────────────────┐
│ AWS Bedrock                             │
│ • Model: Claude Sonnet 4                │
│ • Inference Profile: us.anthropic...    │
│ • Streaming: Yes                        │
│ • Tool Calling: Yes                     │
└─────────────────────────────────────────┘

┌─────────────────────────────────────────┐
│ AWS Glue Data Catalog                   │
│ • Databases: semantic_demo_db           │
│ • Tables: orders, customers, products   │
│ • Columns: Metadata with descriptions   │
│ • Quality Rules: DQ rulesets            │
└─────────────────────────────────────────┘

┌─────────────────────────────────────────┐
│ AWS S3                                  │
│ • Bucket: governed-truth-demo-data-*    │
│ • Documents: Unstructured data          │
│ • Metadata: Extracted entities          │
└─────────────────────────────────────────┘
```

## 🔐 Trust Gate Flow

```
User Query → Discover Assets → Get Asset Details
                                      ↓
                            Quality Assessment
                                      ↓
                    ┌─────────────────┴─────────────────┐
                    ↓                                   ↓
            Quality Score >= 85%?              Quality Score < 85%?
                    ↓                                   ↓
              TRUST GATE PASSED                  TRUST GATE FAILED
                    ↓                                   ↓
            Access: GRANTED                      Access: DENIED
                    ↓                                   ↓
         Return asset metadata              Return corrective action
         + governance info                  + quality improvement steps
```

## 🎨 Data Flow Visualization

```
┌──────────┐     ┌──────────┐     ┌──────────┐     ┌──────────┐
│  User    │────▶│  Flask   │────▶│ Bedrock  │────▶│ Semantic │
│  Browser │     │  Server  │     │  Claude  │     │  Layer   │
└──────────┘     └──────────┘     └──────────┘     └──────────┘
     ▲                                   │                │
     │                                   │                │
     │                                   ▼                ▼
     │           ┌──────────┐     ┌──────────┐     ┌──────────┐
     └───────────│ Response │◀────│   Tool   │◀────│   AWS    │
                 │ Streaming│     │  Results │     │  Glue/S3 │
                 └──────────┘     └──────────┘     └──────────┘
```

## 📊 Technology Stack

```
┌─────────────────────────────────────────────────────────┐
│ PRESENTATION LAYER                                      │
│ • HTML5, CSS3, JavaScript (Vanilla)                     │
│ • Server-Sent Events (SSE)                              │
└─────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│ APPLICATION LAYER                                       │
│ • Python 3.12                                           │
│ • Flask 3.x (Web Framework)                             │
│ • Flask-CORS (Cross-Origin Support)                     │
└─────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│ AI/ML LAYER                                             │
│ • AWS Bedrock (Claude Sonnet 4)                         │
│ • boto3 (AWS SDK)                                       │
│ • Streaming responses                                   │
│ • Tool calling / Function calling                       │
└─────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│ DATA LAYER                                              │
│ • AWS Glue Data Catalog                                 │
│ • AWS Glue Data Quality                                 │
│ • AWS S3                                                │
│ • AWS DataZone (optional)                               │
└─────────────────────────────────────────────────────────┘
```

This architecture provides a clean, maintainable solution with clear separation of concerns and direct AWS Bedrock integration!
