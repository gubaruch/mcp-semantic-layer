# DataZone Native Support for Unstructured Data

## Executive Summary

After exploring AWS documentation, we've discovered that **Amazon DataZone natively supports publishing unstructured data (S3 documents) to the catalog** without requiring Textract or Comprehend for basic cataloging. This significantly simplifies our architecture.

## Key Findings

### 1. S3 Object Collection Asset Type

DataZone provides a built-in asset type called **S3ObjectCollectionAssetType** specifically designed for unstructured data:

- **Direct S3 Publishing**: You can publish S3 buckets, folders, or prefixes directly to DataZone
- **Business Metadata**: Assets can be enriched with:
  - Custom names and descriptions
  - Glossary terms
  - Metadata forms (custom fields)
  - README files
- **Governance**: Full subscription workflow with access control
- **Discovery**: Searchable in the DataZone catalog with semantic search

### 2. SageMaker Catalog Integration (July 2025)

Amazon SageMaker Catalog added support for S3 general purpose buckets:

- **S3 Object Collections**: Data producers can share unstructured data as managed assets
- **Business Context**: Can be curated with business metadata
- **Read/Write Access**: Supports both read-only and read-write subscriptions (November 2025)
- **Cross-Team Sharing**: Efficient data sharing with governance at scale

### 3. Manual Asset Creation

DataZone allows manual creation of S3 assets:

```
Asset Type: S3 object collection
S3 Location ARN: arn:aws:s3:::bucket-name/prefix/
Publishing: Immediate or inventory-first
```

### 4. Metadata Enrichment

Once published, assets can be enriched with:

- **Metadata Forms**: Custom fields for business context
- **Glossary Terms**: Business vocabulary associations
- **Descriptions**: AI-generated or manual descriptions
- **Quality Scores**: Integration with AWS Glue Data Quality
- **Lineage**: Data lineage tracking (preview)

## Architecture Implications

### What We DON'T Need (for basic cataloging):

1. **Textract**: Not required for basic S3 document cataloging
2. **Comprehend**: Not required for basic entity extraction
3. **Custom S3Handler**: DataZone handles S3 metadata natively

### What We STILL NEED (for semantic relationships):

1. **Textract/Comprehend**: ONLY if we want to:
   - Extract text content from PDFs for semantic search
   - Find entities within documents
   - Create relationships between table columns and document content
   - Enable cross-format semantic queries

2. **Custom Relationship Handler**: To discover semantic relationships between:
   - Structured data (Glue tables)
   - Unstructured data (S3 documents)
   - Based on content analysis

## Recommended Architecture

### Phase 1: Basic Cataloging (Simplified)

```
┌─────────────────────────────────────────────────────────────┐
│                    MCP Semantic Layer                        │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  ┌──────────────────┐         ┌──────────────────┐         │
│  │ DataZone Handler │         │ Relationship     │         │
│  │                  │         │ Handler          │         │
│  │ - Structured     │◄────────┤                  │         │
│  │ - Unstructured   │         │ - FK Discovery   │         │
│  │ - Glossaries     │         │ - Lazy Semantic  │         │
│  │ - Lineage        │         │                  │         │
│  └──────────────────┘         └──────────────────┘         │
│           │                            │                     │
└───────────┼────────────────────────────┼─────────────────────┘
            │                            │
            ▼                            ▼
   ┌────────────────┐          ┌────────────────┐
   │ Amazon         │          │ AWS Glue       │
   │ DataZone       │          │ Data Catalog   │
   │                │          │                │
   │ - Glue Tables  │          │ - FK Metadata  │
   │ - S3 Objects   │          │ - Constraints  │
   │ - Glossaries   │          │                │
   │ - Lineage      │          │                │
   └────────────────┘          └────────────────┘
            │
            ▼
   ┌────────────────┐
   │ Amazon S3      │
   │                │
   │ - Documents    │
   │ - Data Files   │
   └────────────────┘
```

**Benefits:**
- Simpler architecture
- No Textract/Comprehend costs for basic cataloging
- Faster implementation
- Native DataZone features (search, governance, subscriptions)

### Phase 2: Semantic Relationships (Optional Enhancement)

Add Textract/Comprehend ONLY when needed for:

```
┌─────────────────────────────────────────────────────────────┐
│              Enhanced Semantic Relationships                 │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  ┌──────────────────┐         ┌──────────────────┐         │
│  │ Content          │         │ Semantic         │         │
│  │ Extractor        │────────►│ Analyzer         │         │
│  │                  │         │                  │         │
│  │ - Textract       │         │ - Comprehend     │         │
│  │ - PDF Parser     │         │ - Entity Match   │         │
│  └──────────────────┘         │ - Column-Doc     │         │
│           │                   │   Relationships  │         │
│           │                   └──────────────────┘         │
│           ▼                            │                     │
│  ┌──────────────────┐                 │                     │
│  │ Document         │◄────────────────┘                     │
│  │ Content Store    │                                       │
│  │ (S3 or Vector DB)│                                       │
│  └──────────────────┘                                       │
└─────────────────────────────────────────────────────────────┘
```

**Use Cases:**
- "Find all documents mentioning customer_id"
- "Show tables and documents related to 'revenue'"
- "What documents reference this table column?"

## Implementation Strategy

### Immediate Changes

1. **Remove S3Handler** from core implementation
   - DataZone handles S3 metadata natively
   - No need for custom S3 metadata extraction

2. **Simplify DataZoneHandler**
   - Focus on unified discovery (structured + unstructured)
   - Leverage native S3 Object Collection support
   - Use DataZone metadata forms for business context

3. **Update Documentation**
   - Remove Textract/Comprehend from required services
   - Mark them as optional for semantic relationships
   - Update deployment guide with simplified setup

### Optional Enhancements (Future)

1. **Content Extraction Plugin**
   - Implement as optional plugin
   - Only activated when semantic relationships needed
   - Configurable per deployment

2. **Semantic Search**
   - Add vector embeddings for document content
   - Enable cross-format semantic queries
   - Integrate with Amazon Bedrock for embeddings

## Cost Implications

### Phase 1 (Basic Cataloging)
- **DataZone**: ~$1-2 per asset per month
- **S3**: Standard storage costs
- **Glue**: Catalog storage (minimal)
- **Total**: ~$100-500/month for typical deployment

### Phase 2 (With Semantic Relationships)
- **Textract**: ~$1.50 per 1,000 pages
- **Comprehend**: ~$0.0001 per unit (100 chars)
- **Additional**: ~$500-2,000/month depending on document volume

## Recommendations

1. **Start with Phase 1**: Use DataZone's native S3 support
2. **Validate Use Cases**: Determine if semantic relationships are needed
3. **Add Phase 2 Selectively**: Only for use cases requiring content analysis
4. **Plugin Architecture**: Keep Textract/Comprehend as optional plugins

## References

- [Implement custom subscription workflow for S3 assets](https://aws.amazon.com/blogs/big-data/implement-a-custom-subscription-workflow-for-unmanaged-amazon-s3-assets-published-with-amazon-datazone/)
- [SageMaker Catalog S3 support announcement](https://aws.amazon.com/about-aws/whats-new/2025/07/amazon-sagemaker-catalog-s3-general-purpose-buckets/)
- [Manually create assets in DataZone](https://docs.aws.amazon.com/datazone/latest/userguide/create-data-asset-manually.html)
- [DataZone metadata forms](https://docs.aws.amazon.com/datazone/latest/userguide/create-metadata-form.html)

## Next Steps

1. Review and approve simplified architecture
2. Update implementation to remove S3Handler
3. Enhance DataZoneHandler for unified discovery
4. Update deployment guide and documentation
5. Test with real AWS DataZone environment
