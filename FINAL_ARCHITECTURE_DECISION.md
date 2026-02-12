# Final Architecture Decision: DataZone + Glue for Semantic Layer

## Executive Summary

After comprehensive analysis, we've determined that **AWS Glue Data Catalog + Amazon DataZone** is the optimal architecture for the MCP Semantic Layer Extension. This provides everything needed for semantic layer functionality (discovery, metadata, relationships, governance) without the overhead of query execution tools that are outside the semantic layer's scope.

## Key Decisions

### 1. Use DataZone + Glue (Not SageMaker Unified Studio) ✅

**Rationale:**
- **Semantic layer scope**: Discovery, metadata, relationships, governance only
- **No query execution**: Semantic layer returns templates, doesn't execute
- **Native S3 support**: S3 Object Collections for unstructured data
- **Business glossaries**: Relationship discovery via shared terms
- **Subscription governance**: Access control and validation
- **Lineage tracking**: Data flow and dependencies
- **Simpler positioning**: Clear data catalog use case
- **Lower cost**: $160-320/month vs $3K+/month

**No need for:**
- ❌ Custom S3Handler (DataZone has native S3 Object Collections)
- ❌ Textract/Comprehend (for basic cataloging)
- ❌ Bedrock Knowledge Bases (for basic relationships)
- ❌ SageMaker Unified Studio (query execution not in semantic layer scope)

### 2. Relationship Discovery via Glossaries ✅

**How it works:**
1. Business users define glossary terms in DataZone
2. Assets tagged with relevant terms
3. Semantic layer discovers shared terms
4. Returns relationships with high confidence

**Example:**
```
customers_table → tagged with ["Customer", "Contact"]
customer_guide.pdf → tagged with ["Customer", "Onboarding"]

Relationship: Both share "Customer" term
Confidence: 1.0 (curated by business)
```

### 3. Optional Enhancements (Phase 2+)

**Add only if needed:**
- Textract/Comprehend: For content-based relationships
- Bedrock KB: For semantic similarity search
- Vector embeddings: For advanced ML use cases

## Simplified Architecture

```
┌─────────────────────────────────────────────────────────────┐
│              MCP Semantic Layer Extension                    │
│                  (Protocol Extension)                        │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  Tools:                                                      │
│  • semantic/discover                                         │
│  • semantic/validate (Trust Gate)                           │
│  • semantic/get_metadata                                     │
│  • semantic/discover_relationships                           │
│  • semantic/search_unified                                   │
│  • semantic/get_query_template (returns template only)      │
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

## Implementation Components

### Core Components (Required)

1. **DataZone Handler**
   - Unified discovery (structured + unstructured)
   - Glossary-based relationships
   - Subscription validation
   - Quality score retrieval

2. **Relationship Handler**
   - Foreign key discovery (Glue metadata)
   - Glossary term matching
   - Lineage tracking

3. **Trust Gate**
   - Quality validation
   - Subscription checks
   - Governance rules

### Optional Plugins (Phase 2+)

1. **Content Extractor** (Textract)
   - Extract text from PDFs
   - Find column mentions in documents
   - Cost: ~$500-1K/month

2. **Entity Analyzer** (Comprehend)
   - Extract entities from text
   - Match to table columns
   - Cost: ~$200-500/month

3. **Semantic Search** (Bedrock KB)
   - Vector embeddings
   - Semantic similarity
   - Cost: ~$3-5K/month

## Cost Analysis

### Phase 1: Simplified Core (DataZone + Glue)

| Service | Monthly Cost |
|---------|--------------|
| DataZone | $100-200 (100 assets × $1-2) |
| S3 | $50-100 (storage) |
| Glue Catalog | $10-20 |
| **Total** | **$160-320/month** |

### Phase 2: With Content Analysis (Optional)

| Service | Monthly Cost |
|---------|--------------|
| Phase 1 | $160-320 |
| Textract | $150 (10K pages) |
| Comprehend | $100 (1M units) |
| **Total** | **$410-570/month** |

### Phase 3: With Semantic Search (Advanced)

| Service | Monthly Cost |
|---------|--------------|
| Phase 2 | $410-570 |
| Bedrock KB | $3,000-5,000 |
| **Total** | **$3,410-5,570/month** |

### Why Not SageMaker Unified Studio?

**SageMaker adds features outside semantic layer scope:**
- Query execution (semantic layer returns templates only)
- Notebooks (not part of semantic layer)
- Visual ETL (not part of semantic layer)
- ML training (not part of semantic layer)

**Cost comparison:**
- DataZone: $160-320/month
- SageMaker Unified Studio: $160-320 (catalog) + $500-1,000 (query/compute) = $660-1,320/month

**For semantic layer: DataZone is sufficient and more cost-effective.**

## Recommendation

### For v0.1.0: Phase 1 Only (DataZone + Glue)

**Implement:**
- ✅ DataZone unified catalog
- ✅ Glossary-based relationships
- ✅ Trust Gate with subscriptions
- ✅ Quality validation
- ✅ Query template generation (no execution)

**Skip:**
- ❌ Custom S3Handler
- ❌ Textract/Comprehend
- ❌ Bedrock Knowledge Bases
- ❌ SageMaker Unified Studio
- ❌ Query execution

**Benefits:**
- Simpler implementation (6-8 days)
- Lower cost ($160-320/month)
- Business-driven relationships
- High confidence results
- Governed and auditable
- Clear separation of concerns

**Semantic Layer Scope:**
- Discovery and metadata
- Relationships and lineage
- Quality and governance
- Query template generation
- NOT query execution (that's the AI agent's job)

### For Future: Add Plugins as Needed

**Phase 2 (if customer needs content analysis):**
- Add Textract/Comprehend plugin
- Enable content-based relationships
- Additional $250/month

**Phase 3 (if customer needs semantic search):**
- Add Bedrock KB plugin
- Enable vector similarity
- Additional $3-5K/month

## Success Criteria

### Phase 1 Success Metrics

1. ✅ Discover both structured and unstructured assets
2. ✅ Find relationships via glossary terms
3. ✅ Validate subscriptions and quality
4. ✅ Return business context with results
5. ✅ Cost under $500/month
6. ✅ Implementation under 2 weeks

### Customer Validation

**Test with Ericsson use case:**
- Catalog supply chain tables
- Catalog process documents
- Tag with business glossaries
- Discover relationships
- Validate with business users

## Next Steps

1. **Approve simplified architecture** ✅
2. **Update implementation**
   - Remove S3Handler
   - Enhance DataZoneHandler
   - Update relationship discovery
3. **Update documentation**
   - Deployment guide
   - Quickstart
   - README
4. **Test with real DataZone**
   - Create test domain
   - Publish sample assets
   - Test relationship discovery
5. **Demo to stakeholders**
   - Show unified catalog
   - Demonstrate relationships
   - Explain cost savings

## Questions Answered

### Q: Do we need Textract/Comprehend?
**A:** No, not for basic cataloging. Only if you need content-based relationships.

### Q: Do we need Bedrock Knowledge Bases?
**A:** No, not for the semantic layer. Only if you need semantic similarity search.

### Q: Do we need SageMaker Unified Studio?
**A:** No. Semantic layer returns query templates only - it doesn't execute queries. SageMaker's query execution, notebooks, and ML features are outside the semantic layer's scope.

### Q: DataZone vs SageMaker Catalog?
**A:** Use DataZone. Same catalog capabilities, but SageMaker adds features (query execution, notebooks, ML) that aren't part of semantic layer functionality.

### Q: Can we discover relationships between documents and tables?
**A:** Yes! Via glossary terms (Phase 1) or content analysis (Phase 2).

### Q: What's the cost?
**A:** Phase 1: $160-320/month. Phase 2: $410-570/month. Phase 3: $3,410-5,570/month.

### Q: Who executes the queries?
**A:** The AI agent or end user. Semantic layer returns SQL templates - execution happens elsewhere (Athena, Redshift, notebooks, etc.).

## Conclusion

The simplified architecture using **AWS Glue + DataZone** provides everything needed for a production semantic layer:

- ✅ Unified catalog (structured + unstructured)
- ✅ Business glossaries for relationships
- ✅ Governance and subscriptions
- ✅ Quality validation
- ✅ Query template generation
- ✅ Low cost ($160-320/month)
- ✅ Fast implementation (6-8 days)
- ✅ Clear scope (no query execution)

Optional enhancements (Textract, Comprehend, Bedrock KB) can be added later as plugins if specific use cases require them.

**SageMaker Unified Studio is NOT needed** because:
- Semantic layer returns templates, doesn't execute
- Query execution is the AI agent's responsibility
- Notebooks and ML are outside semantic layer scope
- DataZone provides all catalog features needed

**Recommendation: Proceed with Phase 1 (DataZone + Glue) for v0.1.0**
