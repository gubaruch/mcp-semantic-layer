# Final Architecture: MCP Semantic Layer Extension

## Executive Summary

The MCP Semantic Layer Extension uses **AWS Glue Data Catalog + Amazon DataZone** for a clean, focused semantic layer implementation that provides discovery, metadata, relationships, and governance - without the complexity of query execution.

## Core Architecture

```
┌─────────────────────────────────────────────────────────────┐
│              MCP Semantic Layer Extension                    │
│                  (Protocol Extension)                        │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  Standard Tools:                                             │
│  • semantic/discover          - Find assets by business terms│
│  • semantic/validate          - Trust gate validation        │
│  • semantic/get_metadata      - Get complete metadata        │
│  • semantic/discover_relationships - Find FK + semantic      │
│  • semantic/search_unified    - Search structured + docs     │
│  • semantic/get_query_template - Get SQL template (no exec) │
│                                                              │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                    Amazon DataZone                           │
│              (Business Catalog Layer)                        │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  ┌──────────────────────┐    ┌──────────────────────┐      │
│  │ Structured Data      │    │ Unstructured Data    │      │
│  │ (Glue Tables)        │    │ (S3 Objects)         │      │
│  │                      │    │                      │      │
│  │ • Business Names     │    │ • Business Names     │      │
│  │ • Glossary Terms     │    │ • Glossary Terms     │      │
│  │ • Quality Scores     │    │ • Metadata Forms     │      │
│  │ • Lineage            │    │ • Subscriptions      │      │
│  └──────────────────────┘    └──────────────────────┘      │
│                                                              │
│  ┌──────────────────────────────────────────────────┐      │
│  │         Business Glossaries                       │      │
│  │  • Customer: "Individual or organization..."      │      │
│  │  • Revenue: "Income from operations..."           │      │
│  │  • Relationships discovered via shared terms      │      │
│  └──────────────────────────────────────────────────┘      │
│                                                              │
└─────────────────────────────────────────────────────────────┘
                              │
                ┌─────────────┴─────────────┐
                ▼                           ▼
┌───────────────────────┐     ┌───────────────────────┐
│   AWS Glue Data       │     │   Amazon S3           │
│   Catalog             │     │                       │
│   (Technical Layer)   │     │   (Storage Layer)     │
│                       │     │                       │
│ • Tables              │     │ • Documents (PDF)     │
│ • Columns             │     │ • Reports (DOCX)      │
│ • Partitions          │     │ • Markdown files      │
│ • Foreign Keys        │     │ • Text files          │
└───────────────────────┘     └───────────────────────┘
```

## What's Included

### Phase 1: Core Semantic Layer (v0.1.0)

**AWS Services:**
- ✅ AWS Glue Data Catalog (technical metadata)
- ✅ Amazon DataZone (business context + governance)
- ✅ Amazon S3 (document storage)

**Capabilities:**
- ✅ Discover assets by business terms
- ✅ Unified catalog (structured + unstructured)
- ✅ Glossary-based relationships
- ✅ Trust gate validation
- ✅ Quality assessment
- ✅ Query template generation (no execution)
- ✅ Subscription-based access control

**Cost:** $160-320/month

### Phase 2: Enhanced Relationships (Optional)

**Additional AWS Services:**
- Textract (PDF text extraction)
- Comprehend (entity extraction)

**Additional Capabilities:**
- Content-based relationships
- "Find documents mentioning column X"
- Entity matching across formats

**Additional Cost:** +$250/month

### Phase 3: Semantic Search (Advanced)

**Additional AWS Services:**
- Bedrock Knowledge Bases (vector embeddings)

**Additional Capabilities:**
- Semantic similarity search
- Vector-based relationships
- Advanced ML features

**Additional Cost:** +$3,000-5,000/month

## What's NOT Included (By Design)

### Query Execution
- ❌ Semantic layer does NOT execute queries
- ✅ Returns SQL templates only
- ✅ AI agent executes via Athena/Redshift/etc.

**Why:** Clear separation of concerns. Semantic layer is about metadata and governance, not execution.

### SageMaker Unified Studio
- ❌ Not needed for semantic layer
- ❌ Adds query execution (outside scope)
- ❌ Adds notebooks (outside scope)
- ❌ Adds ML training (outside scope)

**Why:** DataZone provides all catalog features needed. SageMaker adds features outside semantic layer scope.

### Notebooks and Visual ETL
- ❌ Not part of semantic layer
- ✅ Users can use any tool they want
- ✅ Semantic layer just provides metadata

**Why:** Semantic layer is a metadata service, not an execution platform.

## Key Design Decisions

### 1. DataZone Over SageMaker Unified Studio

**Rationale:**
- Semantic layer returns templates, doesn't execute
- DataZone has all catalog features needed
- SageMaker adds features outside semantic layer scope
- Lower cost ($160-320 vs $660-1,320/month)
- Clearer positioning

### 2. No Custom S3Handler

**Rationale:**
- DataZone natively supports S3 Object Collections
- No need for custom S3 discovery logic
- Simpler implementation
- Leverages AWS native features

### 3. Textract/Comprehend Optional

**Rationale:**
- Not needed for basic cataloging
- Only needed for content-based relationships
- Can be added as plugin later
- Keeps Phase 1 simple and low-cost

### 4. Query Templates Only (No Execution)

**Rationale:**
- Clear separation of concerns
- Semantic layer = metadata + governance
- Execution = AI agent's responsibility
- Allows any execution engine (Athena, Redshift, Spark, etc.)

## Implementation Components

### Core Components (Required)

1. **DataZone Handler**
   - Unified discovery (structured + unstructured)
   - Glossary-based relationships
   - Subscription validation
   - Quality score retrieval

2. **Glue Handler**
   - Technical metadata
   - Schema information
   - Foreign key discovery

3. **Relationship Handler**
   - FK discovery (Glue metadata)
   - Glossary term matching
   - Lineage tracking

4. **Trust Gate**
   - Quality validation
   - Subscription checks
   - Governance rules

### Optional Plugins (Phase 2+)

1. **Content Extractor** (Textract)
   - Extract text from PDFs
   - Find column mentions in documents

2. **Entity Analyzer** (Comprehend)
   - Extract entities from text
   - Match to table columns

3. **Semantic Search** (Bedrock KB)
   - Vector embeddings
   - Semantic similarity

## Cost Breakdown

### Phase 1: Core (Recommended for v0.1.0)

| Service | Monthly Cost |
|---------|--------------|
| DataZone | $100-200 (100 assets × $1-2) |
| S3 | $50-100 (storage) |
| Glue Catalog | $10-20 |
| **Total** | **$160-320/month** |

### Phase 2: With Content Analysis

| Service | Monthly Cost |
|---------|--------------|
| Phase 1 | $160-320 |
| Textract | $150 (10K pages) |
| Comprehend | $100 (1M units) |
| **Total** | **$410-570/month** |

### Phase 3: With Semantic Search

| Service | Monthly Cost |
|---------|--------------|
| Phase 2 | $410-570 |
| Bedrock KB | $3,000-5,000 |
| **Total** | **$3,410-5,570/month** |

### Why Not SageMaker?

**SageMaker Unified Studio would cost:**
- Catalog: $160-320/month (same as DataZone)
- Query execution: $500-1,000/month (not needed)
- Compute: Additional costs (not needed)
- **Total: $660-1,320/month** (for features we don't use)

## Success Criteria

### Phase 1 Success Metrics

1. ✅ Discover both structured and unstructured assets
2. ✅ Find relationships via glossary terms
3. ✅ Validate subscriptions and quality
4. ✅ Return business context with results
5. ✅ Generate query templates (no execution)
6. ✅ Cost under $500/month
7. ✅ Implementation under 2 weeks

## Workflow Example

### AI Agent Using Semantic Layer

```
1. User: "Show me customer revenue by segment"

2. AI Agent → semantic/discover
   Query: "customer revenue"
   Response: Found 2 assets
     - customers_v2 (quality: 95%)
     - old_customers (quality: 72%)

3. AI Agent → semantic/validate
   Asset: customers_v2
   Response: ✅ PASS (quality 95% > threshold 85%)

4. AI Agent → semantic/get_query_template
   Asset: customers_v2
   Columns: [customer_id, segment, revenue]
   Response: SQL template with business context

5. AI Agent → Executes query via Athena
   (Semantic layer NOT involved in execution)

6. AI Agent → Returns results to user
```

## Migration Path

### From Glue-Only to DataZone

```bash
# 1. Create DataZone domain
aws datazone create-domain --name my-domain

# 2. Publish Glue tables to DataZone
python publish_datazone_assets.py

# 3. Add business glossaries
# (via DataZone portal)

# 4. Update environment variable
export DATAZONE_DOMAIN_ID=dzd_xxxxxxxxxxxxx

# 5. Restart semantic layer server
python semantic_layer_server.py
```

### From DataZone to SageMaker (If Needed Later)

```bash
# 1. Upgrade domain (one-time)
aws datazone upgrade-domain \
  --domain-identifier dzd_xxx \
  --target-platform SAGEMAKER

# 2. No code changes needed!
# Same APIs, same semantic layer
```

## Next Steps

1. ✅ Architecture finalized (DataZone + Glue)
2. ✅ Implementation complete
3. ✅ Documentation updated
4. 🔄 Test with real DataZone domain
5. 🔄 Demo to stakeholders
6. 🔄 Deploy to production

## References

- [FINAL_ARCHITECTURE_DECISION.md](FINAL_ARCHITECTURE_DECISION.md) - Detailed decision rationale
- [DATAZONE_VS_SAGEMAKER_CATALOG.md](DATAZONE_VS_SAGEMAKER_CATALOG.md) - Feature comparison
- [ARCHITECTURE_SIMPLIFICATION.md](ARCHITECTURE_SIMPLIFICATION.md) - Simplified approach
- [DATAZONE_DEPLOYMENT_GUIDE.md](DATAZONE_DEPLOYMENT_GUIDE.md) - Production deployment
- [MCP_SEMANTIC_LAYER_EXTENSION.md](MCP_SEMANTIC_LAYER_EXTENSION.md) - Protocol spec

## Questions?

### Q: Why not SageMaker Unified Studio?
**A:** Semantic layer returns templates only - doesn't execute queries. SageMaker's query execution, notebooks, and ML features are outside semantic layer scope.

### Q: Can we upgrade to SageMaker later?
**A:** Yes! DataZone domains can upgrade to SageMaker. Same APIs, no code changes.

### Q: Do we need Textract/Comprehend?
**A:** Not for Phase 1. Only if you need content-based relationships (Phase 2).

### Q: Who executes the queries?
**A:** The AI agent or end user. Semantic layer returns SQL templates - execution happens elsewhere.

### Q: What about vector embeddings?
**A:** Optional (Phase 3). Use Bedrock Knowledge Bases if needed for semantic similarity.

---

**Recommendation: Proceed with Phase 1 (DataZone + Glue) for v0.1.0**

Cost: $160-320/month | Timeline: 6-8 days | Scope: Clear and focused
