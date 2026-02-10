# MCP Semantic Layer Extension - Requirements

## Executive Summary

**Version**: 0.1.0  
**Goal**: Create a formal MCP protocol extension that standardizes semantic layer capabilities for AI agents.

**Key Features**:
- Unified data model for structured + unstructured data + relationships
- Trust gate for governance enforcement
- Business-first discovery (search by concepts, not technical names)
- Abstract backend interface with AWS reference implementation

**Scope for v0.1.0**:
- ✅ Structured data (tables, views) with quality assessment
- ✅ Unstructured data (documents only: PDF, TXT, DOCX, MD)
- ✅ Relationship discovery (FK + semantic via embeddings)
- ✅ Unified search across all data types
- ✅ Trust gate with basic quality checks
- ❌ Trust gate bypass (deferred to v0.2.0)
- ❌ Images, video, audio (deferred)
- ❌ Advanced NLP quality metrics (deferred)

## Overview

Create a formal MCP protocol extension (`ext-semantic`) that standardizes semantic layer capabilities for AI agents, supporting structured data, unstructured data, and their relationships with built-in governance.

## Problem Statement

Current MCP servers lack standardized mechanisms for:
- **Business context**: Agents must understand technical infrastructure (tables, schemas)
- **Data governance**: No standard way to enforce quality gates
- **Unified data access**: Structured and unstructured data handled separately
- **Relationship discovery**: No standard for discovering data relationships
- **Quality metadata**: Quality information is ad-hoc or missing

This leads to:
- AI hallucinations from low-quality data
- Fragmented implementations across semantic layer providers
- Poor agent experience (technical vs business language)
- No interoperability between semantic layer servers

## Goals

1. **Standardize semantic layer protocol** - Define MCP extension like `ext-apps` did for UI
2. **Unified data model** - Handle structured, unstructured, and relationships uniformly
3. **Trust gate primitive** - Protocol-level governance enforcement (simplified in v0.1.0)
4. **Business-first API** - Agents think in business terms, not technical terms
5. **Interoperability** - Abstract backend interface, AWS as reference implementation

## Design Decisions (v0.1.0)

- **Backend Architecture**: Abstract interface with AWS reference implementation
- **Unstructured Data**: Documents only (PDF, TXT, DOCX, MD) - images/video in future
- **Vector Embeddings**: Optional - servers can work without embeddings
- **Quality Assessment**: Content completeness for unstructured (basic validation)
- **Relationship Discovery**: Hybrid - pre-compute FK, lazy compute semantic
- **Caching**: Not included in reference implementation
- **Quality Scores**: Computed fresh on every request (simple average)
- **Trust Gate Bypass**: Deferred to v0.2.0
- **Metadata Extraction**: Synchronous during discovery
- **Query Execution**: Semantic layer returns templates only, never executes
- **Localization**: English only
- **Scale**: Optimized for < 1,000 assets initially

## User Stories

### Epic 1: Protocol Extension Foundation

#### Story 1.1: Capability Declaration
**As a** semantic layer server developer  
**I want to** declare semantic capabilities in my MCP server  
**So that** clients know what semantic features are supported

**Acceptance Criteria:**
- Server can declare `semantic` capability with version
- Capability includes supported features (discovery, trust_gate, relationships, etc.)
- Capability includes trust threshold configuration
- Capability includes supported data formats and asset types
- Clients can query capabilities during initialization

#### Story 1.2: Semantic Metadata Format
**As a** tool developer  
**I want to** include semantic metadata in tool responses  
**So that** agents receive business context and governance info with every result

**Acceptance Criteria:**
- Tools can include `_meta.semantic` in responses
- Metadata includes asset information (name, description, glossary terms)
- Metadata includes governance information (quality score, trust gate status)
- Metadata includes lineage information (source systems, refresh times)
- Format is consistent across all semantic layer servers

#### Story 1.3: Standard Error Codes
**As a** client developer  
**I want to** receive standardized error codes for semantic operations  
**So that** I can handle errors consistently across different servers

**Acceptance Criteria:**
- Standard error codes defined (trust_gate_failed, access_denied, etc.)
- Errors include corrective actions
- Errors include detailed context (quality scores, failed rules)
- Error format is consistent with MCP error handling

### Epic 2: Structured Data Support

#### Story 2.1: Discover Structured Assets
**As an** AI agent  
**I want to** discover structured data assets by business terms  
**So that** I can find relevant tables/views without knowing technical names

**Acceptance Criteria:**
- `semantic/discover` tool searches by business terms
- Returns assets with business metadata (name, description, glossary)
- Includes quality assessment for each asset
- Can filter by quality score, glossary terms, asset types
- Returns structured data with column metadata

#### Story 2.2: Validate Structured Data Quality
**As an** AI agent  
**I want to** validate data quality before querying  
**So that** I don't use low-quality data that could cause hallucinations

**Acceptance Criteria:**
- `semantic/validate` tool checks quality score against threshold
- Returns trust gate decision (allowed/blocked)
- Includes failed quality rules with details
- Provides corrective action if blocked
- Works for structured data (tables, views)

#### Story 2.3: Get Structured Query Template
**As an** AI agent  
**I want to** get SQL query templates for assets  
**So that** I can execute queries via data processing MCP servers

**Acceptance Criteria:**
- `semantic/query_template` returns SQL template
- Includes database, table, and column information
- Includes sample filters and parameters
- Includes execution notes (which MCP server to use)
- Template is ready to execute

### Epic 3: Unstructured Data Support

#### Story 3.1: Discover Unstructured Assets
**As an** AI agent  
**I want to** discover unstructured data (documents, images, videos)  
**So that** I can find relevant content beyond structured tables

**Acceptance Criteria:**
- `semantic/discover` returns unstructured assets
- Includes content metadata (mime type, size, language)
- Includes extracted entities and topics
- Includes vector embedding information
- Can search by semantic similarity

#### Story 3.2: Extract Content Metadata
**As a** semantic layer server  
**I want to** automatically extract metadata from unstructured content  
**So that** agents can understand and search unstructured data

**Acceptance Criteria:**
- Extracts entities (people, organizations, locations, products)
- Detects topics and key phrases
- Generates summaries
- Creates vector embeddings for semantic search
- Detects language and encoding

#### Story 3.3: Validate Unstructured Data Quality
**As an** AI agent  
**I want to** validate quality of unstructured data  
**So that** I can trust the content I'm using

**Acceptance Criteria:**
- Quality score based on content completeness (file exists, readable, not corrupted)
- Quality score based on file size (not empty, not too large)
- Quality score based on format validity (valid PDF, valid text encoding)
- Basic metadata presence (creation date, file type)
- Trust gate works for unstructured data with simplified quality checks

### Epic 4: Unified Search

#### Story 4.1: Search Across All Data Types
**As an** AI agent  
**I want to** search across structured and unstructured data in one query  
**So that** I can find all relevant information regardless of format

**Acceptance Criteria:**
- `semantic/search_unified` searches all data types
- Combines keyword search, semantic search, and SQL queries
- Returns unified results with relevance scores
- Indicates match type (exact, semantic, keyword, relationship)
- Includes related assets in results

#### Story 4.2: Hybrid Search Strategy
**As a** semantic layer server  
**I want to** intelligently combine search strategies  
**So that** agents get the most relevant results

**Acceptance Criteria:**
- Detects query intent (find data, find relationships, etc.)
- Chooses appropriate search strategy (hybrid, structured-only, etc.)
- Extracts entities from query
- Provides query refinement suggestions
- Ranks results by relevance

### Epic 5: Relationship Discovery

#### Story 5.1: Discover Asset Relationships
**As an** AI agent  
**I want to** discover relationships between assets  
**So that** I can understand how data is connected

**Acceptance Criteria:**
- `semantic/discover_relationships` returns relationship graph
- Includes nodes (assets) and edges (relationships)
- Supports multiple relationship types (FK, references, derived_from, etc.)
- Can traverse relationships to specified depth
- Can filter by relationship strength

#### Story 5.2: Foreign Key Relationships
**As a** semantic layer server  
**I want to** detect foreign key relationships in structured data  
**So that** agents can automatically join related tables

**Acceptance Criteria:**
- Detects foreign keys from database metadata (pre-computed)
- Includes source and target columns
- Marks as bidirectional when appropriate
- Relationship strength is 1.0 (definitive)
- Works with Glue, DataZone, and other catalogs
- Cached for performance (no lazy computation needed)

#### Story 5.3: Semantic Relationships
**As a** semantic layer server  
**I want to** discover semantic relationships between unstructured assets  
**So that** agents can find related documents, images, etc.

**Acceptance Criteria:**
- Uses vector embeddings to find similar content (lazy computation)
- Calculates relationship strength (0.0 to 1.0)
- Includes relationship description
- Can link structured and unstructured data
- Filters by minimum strength threshold (default: 0.7)
- Only computed when `semantic/discover_relationships` is called

#### Story 5.4: Cross-Format Relationships
**As an** AI agent  
**I want to** discover relationships between structured and unstructured data  
**So that** I can get complete context (e.g., customer record + support tickets)

**Acceptance Criteria:**
- Links structured data to unstructured via entity extraction
- Example: customer_id in table → customer_id in documents
- Relationship type is "references"
- Includes confidence score (0.0 to 1.0)
- Works bidirectionally
- Returns low-confidence relationships (agent decides whether to use)
- Logs entity extraction failures for debugging

### Epic 6: Multi-Asset Query Planning

#### Story 6.1: Query Plan with Related Assets
**As an** AI agent  
**I want to** get a query plan that includes related assets  
**So that** I know how to retrieve complete context

**Acceptance Criteria:**
- `semantic/query_template` supports `include_related` parameter
- Returns query PLAN for multiple assets (not execution)
- Includes join conditions for structured data
- Includes retrieval strategy for unstructured data
- Specifies which MCP servers to use for execution (Athena, Bedrock, S3)
- Agent is responsible for executing the plan via appropriate MCP servers
- Maintains governance metadata for all assets in plan

**Note**: Semantic layer NEVER executes queries - it only provides templates and plans.

### Epic 7: Quality Assessment

#### Story 7.1: Structured Data Quality Rules
**As a** semantic layer server  
**I want to** evaluate quality rules for structured data  
**So that** trust gate can make informed decisions

**Acceptance Criteria:**
- Evaluates completeness rules (no nulls in required fields)
- Evaluates uniqueness rules (primary key validation)
- Evaluates validity rules (enum values, date ranges)
- Evaluates consistency rules (referential integrity)
- Returns detailed rule results

#### Story 7.2: Unstructured Data Quality Rules
**As a** semantic layer server  
**I want to** evaluate quality rules for unstructured data  
**So that** trust gate works for all data types

**Acceptance Criteria:**
- Evaluates content completeness (file exists, readable, not corrupted)
- Evaluates file size validity (not empty, within reasonable limits)
- Evaluates format validity (valid PDF, valid text encoding)
- Evaluates metadata presence (creation date, file type)
- Returns quality dimensions separately
- Simple quality checks only (no NLP accuracy metrics in v0.1.0)

#### Story 7.3: Quality Score Calculation
**As a** semantic layer server  
**I want to** calculate overall quality score from individual rules  
**So that** trust gate has a single decision metric

**Acceptance Criteria:**
- Aggregates individual rule scores using simple average
- Returns score between 0.0 and 1.0
- Includes breakdown by rule type
- Consistent calculation across data types
- Computed fresh on every request (no caching)

### Epic 8: Trust Gate Enforcement

#### Story 8.1: Trust Gate Decision
**As an** AI agent  
**I want to** get a clear allowed/blocked decision from trust gate  
**So that** I know whether to proceed with querying

**Acceptance Criteria:**
- Returns boolean `allowed` field
- Compares quality score to threshold
- Checks access control
- Returns immediately (no query execution)
- Includes governance metadata

#### Story 8.2: Corrective Actions
**As an** AI agent  
**I want to** receive corrective actions when trust gate blocks access  
**So that** I know what to do next

**Acceptance Criteria:**
- Includes error message explaining why blocked
- Provides corrective action (what to do next)
- Includes full quality assessment details (all failed rules)
- Does NOT include alternative asset suggestions (requires additional discovery)
- English language only

**Note**: Trust Gate Bypass (admin override) is deferred to v0.2.0

## Non-Functional Requirements

### Performance
- Discovery queries return within 2 seconds (for < 1,000 assets)
- Validation checks complete within 500ms
- Relationship traversal (depth 2) completes within 3 seconds
- Unified search returns within 5 seconds
- Pagination supported for large result sets

### Scalability
- Optimized for < 1,000 assets initially
- Handles 100+ concurrent agent requests
- Relationship graphs up to 1,000 nodes
- Vector search optional (not required for basic functionality)

### Security
- All operations respect access control
- Quality scores cannot be manipulated by users
- Audit logging for all semantic operations (standard application logs)
- PII detection in unstructured content (future enhancement)

### Compatibility
- Works with MCP protocol v1.0+
- Compatible with existing MCP clients (Claude, etc.)
- Backward compatible (servers without semantic capability still work)
- Forward compatible (new features can be added)

### Interoperability
- Abstract backend interface with AWS reference implementation
- Consistent API regardless of backend
- Portable asset IDs
- Standard relationship types
- Plugin interface for custom metadata extractors

## Timeline

- **Phase 1 (Weeks 1-2)**: Design document and protocol spec
- **Phase 2 (Weeks 3-4)**: Reference implementation (structured data)
- **Phase 3 (Weeks 5-6)**: Unstructured data support (documents only)
- **Phase 4 (Weeks 7-8)**: Relationship discovery (FK + semantic)
- **Phase 5 (Weeks 9-10)**: Testing, documentation, examples
- **Phase 6 (Week 11)**: Community feedback and refinement
- **Phase 7 (Week 12)**: Official submission to MCP

## Stakeholders

### v0.2.0 and Beyond
- Trust gate bypass (admin override)
- Alternative asset suggestions in error responses
- Semantic metrics layer (calculated KPIs)
- Natural language to query translation
- Query optimization recommendations
- Data lineage visualization
- Real-time quality monitoring
- Multi-tenant isolation
- Query result caching
- Images, video, audio support
- Advanced NLP quality metrics (entity extraction accuracy, topic confidence)
- PII detection and masking
- Localization (i18n)
- Telemetry and analytics
- Large-scale optimization (10,000+ assets)

## Dependencies

- MCP protocol v1.0+
- FastMCP or equivalent MCP server framework
- Backend data catalog (AWS Glue/DataZone for reference implementation)
- Vector database for embeddings (optional - not required for basic functionality)
- Quality assessment framework (AWS Glue DQ for reference implementation)
- Document processing (AWS Textract, Comprehend, Bedrock for reference implementation)

## Implementation Notes

### Metadata Extraction
- Synchronous during asset discovery
- Extraction failures logged but don't block discovery
- Custom extractors supported via plugin interface

### Relationship Discovery
- Foreign keys: Pre-computed from catalog metadata
- Semantic relationships: Lazy computed on-demand
- Entity extraction failures: Return low-confidence relationships

### Quality Assessment
- No caching - computed fresh on every request
- Simple average for score calculation
- Structured: Glue DQ rules
- Unstructured: Basic file validation (completeness, format, size)

## Risks and Mitigations

| Risk | Impact | Mitigation |
|------|--------|------------|
| MCP community doesn't adopt | High | Engage early, show value, reference implementation |
| Performance issues with large catalogs | Medium | Start with < 1,000 assets, add pagination, defer optimization to v0.2.0 |
| Quality score calculation inconsistency | Medium | Use simple average, document clearly, provide reference |
| Relationship discovery too slow | Medium | Hybrid approach (pre-compute FK, lazy semantic), limit depth |
| Unstructured data processing costs | Low | Make optional, documents only, synchronous extraction |
| Entity extraction failures | Low | Return low-confidence relationships, log failures |
| Backend abstraction complexity | Medium | Start with AWS, design interface carefully, test with mock backend |

## Timeline

- **Phase 1 (Weeks 1-2)**: Design document and protocol spec
- **Phase 2 (Weeks 3-4)**: Reference implementation (structured data)
- **Phase 3 (Weeks 5-6)**: Unstructured data support
- **Phase 4 (Weeks 7-8)**: Relationship discovery
- **Phase 5 (Weeks 9-10)**: Testing, documentation, examples
- **Phase 6 (Week 11)**: Community feedback and refinement
- **Phase 7 (Week 12)**: Official submission to MCP

## Stakeholders

- **MCP Community**: Protocol maintainers, extension reviewers
- **Semantic Layer Providers**: AWS, Snowflake, Databricks, dbt, etc.
- **MCP Client Developers**: Claude, ChatGPT, Kiro, etc.
- **Data Teams**: Data engineers, analysts, governance teams
- **AI Agent Developers**: Building agents that need governed data access
