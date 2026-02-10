# MCP Semantic Layer Extension - Specification Summary

## What We're Building

A formal MCP protocol extension (`ext-semantic`) that standardizes how semantic layers work, similar to how `ext-apps` standardized UI capabilities.

## Key Decisions Made

### Architecture
- **Backend**: Abstract interface, AWS as reference implementation
- **Query Execution**: Semantic layer returns templates/plans only, NEVER executes
- **Caching**: Not included in reference implementation
- **Scale**: Optimized for < 1,000 assets initially

### Data Types
- **Structured**: Tables, views (full support)
- **Unstructured**: Documents only (PDF, TXT, DOCX, MD)
- **Future**: Images, video, audio in v0.2.0+

### Quality Assessment
- **Structured**: Glue DQ rules (completeness, uniqueness, validity, consistency)
- **Unstructured**: Basic validation (file exists, readable, valid format, reasonable size)
- **Calculation**: Simple average, computed fresh on every request
- **Future**: Advanced NLP metrics in v0.2.0+

### Relationships
- **Foreign Keys**: Pre-computed from catalog metadata (fast)
- **Semantic**: Lazy computed via embeddings (on-demand)
- **Cross-Format**: Entity extraction with confidence scores
- **Failures**: Return low-confidence relationships, log for debugging

### Trust Gate
- **v0.1.0**: Basic quality threshold comparison + corrective actions
- **v0.2.0**: Admin bypass, alternative asset suggestions

### Metadata Extraction
- **Timing**: Synchronous during discovery
- **Failures**: Logged but don't block discovery
- **Extensibility**: Plugin interface for custom extractors

### Search
- **Pagination**: Yes, with `max_results` and `next_token`
- **Strategy**: Hybrid (keyword + semantic when embeddings available)

### Localization
- **v0.1.0**: English only
- **v0.2.0**: Multi-language support

## What's In Scope (v0.1.0)

### Epic 1: Protocol Foundation ✅
- Capability declaration
- `_meta.semantic` format
- Standard error codes

### Epic 2: Structured Data ✅
- Discovery by business terms
- Quality validation
- Query templates

### Epic 3: Unstructured Data ✅
- Document discovery (PDF, TXT, DOCX, MD)
- Content metadata extraction
- Basic quality validation

### Epic 4: Unified Search ✅
- Search across all data types
- Hybrid search strategy
- Relevance ranking

### Epic 5: Relationships ✅
- FK relationships (pre-computed)
- Semantic relationships (lazy)
- Cross-format relationships

### Epic 6: Multi-Asset Query Planning ✅
- Query plans with related assets
- Execution strategy (which MCP servers to use)

### Epic 7: Quality Assessment ✅
- Structured data rules
- Unstructured data rules
- Score calculation

### Epic 8: Trust Gate ✅
- Allow/block decisions
- Corrective actions

## What's Out of Scope (v0.2.0+)

- Trust gate bypass (admin override)
- Alternative asset suggestions in errors
- Images, video, audio support
- Advanced NLP quality metrics
- Semantic metrics layer
- Natural language to query translation
- Data lineage visualization
- Real-time quality monitoring
- Multi-tenant isolation
- Query result caching
- PII detection and masking
- Localization (i18n)
- Telemetry and analytics
- Large-scale optimization (10,000+ assets)

## Implementation Approach

### Phase 1 (Weeks 1-2): Specification
- Write protocol spec document
- Define all data types and interfaces
- Create examples and use cases

### Phase 2 (Weeks 3-4): Structured Data
- Abstract backend interface
- AWS Glue/DataZone implementation
- Quality assessment
- Trust gate
- MCP server with standard tools

### Phase 3 (Weeks 5-6): Unstructured Data
- Document discovery (S3)
- Content metadata extraction (Textract, Comprehend, Bedrock)
- Basic quality validation
- Vector embeddings (optional)

### Phase 4 (Weeks 7-8): Relationships
- FK detection (pre-compute)
- Semantic similarity (lazy)
- Cross-format linking
- Graph traversal

### Phase 5 (Weeks 9-10): Polish
- Unified search
- Multi-asset query planning
- Testing
- Documentation
- Examples

### Phase 6 (Week 11): Community
- Feedback and refinement
- Demo and presentation

### Phase 7 (Week 12): Submission
- Official MCP extension submission

## Success Criteria

### Technical
- ✅ All 8 epics implemented
- ✅ Abstract backend interface works
- ✅ AWS reference implementation complete
- ✅ Performance targets met (< 1,000 assets)
- ✅ All acceptance criteria pass

### Documentation
- ✅ Protocol specification complete
- ✅ Implementation guide for servers
- ✅ Integration guide for clients
- ✅ Examples and use cases
- ✅ API reference

### Community
- ✅ Positive feedback from MCP maintainers
- ✅ At least 1 other provider interested in implementing
- ✅ Demo video created
- ✅ Blog post published

## Next Steps

1. **Review and approve** this requirements document
2. **Create design document** with detailed technical specifications
3. **Begin Phase 2** implementation (structured data)

---

**Status**: Requirements finalized, ready for design phase  
**Last Updated**: 2026-02-10
