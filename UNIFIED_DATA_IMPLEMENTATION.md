# Implementing Unified Data Support (Structured + Unstructured + Relationships)

This guide shows how to extend the semantic layer to handle structured data, unstructured data, and their relationships.

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                    SEMANTIC LAYER MCP SERVER                    │
│                                                                 │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │              Unified Discovery Engine                    │  │
│  │  • Search across all data types                         │  │
│  │  • Hybrid search (keyword + semantic)                   │  │
│  │  • Relationship traversal                               │  │
│  └──────────────────────────────────────────────────────────┘  │
│                                                                 │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐   │
│  │ Structured  │  │Unstructured │  │  Relationship       │   │
│  │ Handler     │  │ Handler     │  │  Graph Engine       │   │
│  │             │  │             │  │                     │   │
│  │ • Glue      │  │ • S3 docs   │  │  • FK detection     │   │
│  │ • Athena    │  │ • Bedrock   │  │  • Semantic links   │   │
│  │ • DataZone  │  │ • Textract  │  │  • Graph traversal  │   │
│  └─────────────┘  └─────────────┘  └─────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│                      AWS SERVICES                               │
│                                                                 │
│  Structured:          Unstructured:         Relationships:      │
│  • Glue Catalog       • S3                  • Glue Lineage      │
│  • Athena             • Bedrock             • DataZone          │
│  • DataZone           • Textract            • Knowledge Bases   │
│                       • Comprehend                              │
│                       • Kendra                                  │
└─────────────────────────────────────────────────────────────────┘
```

## Step 1: Extend Data Types


Create `unified_types.py`:

```python
from dataclasses import dataclass, field
from typing import Literal, Optional
from datetime import datetime

@dataclass
class ContentMetadata:
    """Metadata for unstructured content."""
    mime_type: str
    size_bytes: int
    language: Optional[str] = None
    encoding: Optional[str] = None
    
    # Document-specific
    page_count: Optional[int] = None
    word_count: Optional[int] = None
    
    # Media-specific
    dimensions: Optional[dict] = None  # width, height, duration_seconds
    
    # Extracted information
    extracted_entities: list[dict] = field(default_factory=list)
    topics: list[str] = field(default_factory=list)
    summary: Optional[str] = None
    
    # Vector embeddings
    embedding_model: Optional[str] = None
    embedding_dimensions: Optional[int] = None
    embedding_vector: Optional[list[float]] = None

@dataclass
class AssetRelationship:
    """Relationship between assets."""
    relationship_type: Literal[
        "foreign_key", "references", "derived_from", 
        "contains", "related_to", "embedded_in"
    ]
    target_asset_id: str
    target_asset_name: str
    
    # For structured relationships
    source_columns: Optional[list[str]] = None
    target_columns: Optional[list[str]] = None
    
    # For unstructured relationships
    relationship_strength: Optional[float] = None  # 0.0 to 1.0
    relationship_description: Optional[str] = None
    
    is_bidirectional: bool = False

@dataclass
class UnifiedAsset:
    """Unified asset supporting all data types."""
    id: str
    name: str
    description: str
    asset_type: Literal[
        "table", "view", "metric", "dashboard",
        "document", "image", "video", "audio", "model"
    ]
    data_format: Literal["structured", "semi-structured", "unstructured"]
    owner: str
    glossary_terms: list[str]
    
    # For structured data
    columns: Optional[list[dict]] = None
    
    # For unstructured data
    content_metadata: Optional[ContentMetadata] = None
    
    # Relationships
    relationships: list[AssetRelationship] = field(default_factory=list)
    
    tags: dict[str, str] = field(default_factory=dict)
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    updated_at: str = field(default_factory=lambda: datetime.now().isoformat())
```

## Step 2: Implement Unstructured Data Handler



Create `unstructured_handler.py`:

```python
import boto3
import json
from typing import Optional
from unified_types import ContentMetadata, UnifiedAsset

class UnstructuredDataHandler:
    """Handle unstructured data discovery and metadata extraction."""
    
    def __init__(self, region: str = "us-east-1"):
        self.s3 = boto3.client("s3", region_name=region)
        self.bedrock_runtime = boto3.client("bedrock-runtime", region_name=region)
        self.comprehend = boto3.client("comprehend", region_name=region)
        self.textract = boto3.client("textract", region_name=region)
    
    def discover_documents(
        self,
        bucket: str,
        prefix: str = "",
        search_query: Optional[str] = None
    ) -> list[UnifiedAsset]:
        """Discover documents in S3."""
        assets = []
        
        # List objects in S3
        paginator = self.s3.get_paginator("list_objects_v2")
        for page in paginator.paginate(Bucket=bucket, Prefix=prefix):
            for obj in page.get("Contents", []):
                # Skip non-document files
                if not self._is_document(obj["Key"]):
                    continue
                
                # Get object metadata
                metadata = self.s3.head_object(Bucket=bucket, Key=obj["Key"])
                
                # Extract content metadata
                content_metadata = self._extract_content_metadata(
                    bucket, obj["Key"], metadata
                )
                
                # Create unified asset
                asset = UnifiedAsset(
                    id=f"s3://{bucket}/{obj['Key']}",
                    name=obj["Key"].split("/")[-1],
                    description=f"Document: {obj['Key']}",
                    asset_type="document",
                    data_format="unstructured",
                    owner=metadata.get("Owner", {}).get("DisplayName", "Unknown"),
                    glossary_terms=self._extract_glossary_terms(content_metadata),
                    content_metadata=content_metadata,
                    tags=metadata.get("Metadata", {}),
                    created_at=obj["LastModified"].isoformat(),
                    updated_at=obj["LastModified"].isoformat()
                )
                
                # Filter by search query if provided
                if search_query and not self._matches_query(asset, search_query):
                    continue
                
                assets.append(asset)
        
        return assets
    
    def _extract_content_metadata(
        self,
        bucket: str,
        key: str,
        s3_metadata: dict
    ) -> ContentMetadata:
        """Extract metadata from document."""
        
        # Get content type
        content_type = s3_metadata.get("ContentType", "application/octet-stream")
        size = s3_metadata.get("ContentLength", 0)
        
        # Download and analyze content
        obj = self.s3.get_object(Bucket=bucket, Key=key)
        content = obj["Body"].read()
        
        # Extract text (using Textract for PDFs, direct read for text)
        if content_type == "application/pdf":
            text = self._extract_text_from_pdf(bucket, key)
        else:
            text = content.decode("utf-8", errors="ignore")
        
        # Extract entities using Comprehend
        entities = self._extract_entities(text)
        
        # Detect topics
        topics = self._detect_topics(text)
        
        # Generate summary
        summary = self._generate_summary(text)
        
        # Generate embeddings
        embedding_vector = self._generate_embedding(text)
        
        return ContentMetadata(
            mime_type=content_type,
            size_bytes=size,
            language=self._detect_language(text),
            word_count=len(text.split()),
            extracted_entities=entities,
            topics=topics,
            summary=summary,
            embedding_model="amazon.titan-embed-text-v2:0",
            embedding_dimensions=1024,
            embedding_vector=embedding_vector
        )
    
    def _extract_entities(self, text: str) -> list[dict]:
        """Extract entities using AWS Comprehend."""
        if len(text) > 5000:
            text = text[:5000]  # Comprehend limit
        
        try:
            response = self.comprehend.detect_entities(
                Text=text,
                LanguageCode="en"
            )
            
            return [
                {
                    "entity_type": entity["Type"].lower(),
                    "value": entity["Text"],
                    "confidence": entity["Score"]
                }
                for entity in response["Entities"]
            ]
        except Exception as e:
            print(f"Entity extraction failed: {e}")
            return []
    
    def _detect_topics(self, text: str) -> list[str]:
        """Detect topics using keyword extraction."""
        if len(text) > 5000:
            text = text[:5000]
        
        try:
            response = self.comprehend.detect_key_phrases(
                Text=text,
                LanguageCode="en"
            )
            
            # Return top 5 key phrases as topics
            phrases = sorted(
                response["KeyPhrases"],
                key=lambda x: x["Score"],
                reverse=True
            )[:5]
            
            return [phrase["Text"] for phrase in phrases]
        except Exception as e:
            print(f"Topic detection failed: {e}")
            return []
    
    def _generate_summary(self, text: str, max_length: int = 200) -> str:
        """Generate summary using Bedrock."""
        if len(text) > 10000:
            text = text[:10000]
        
        try:
            prompt = f"Summarize the following text in 2-3 sentences:\n\n{text}"
            
            response = self.bedrock_runtime.invoke_model(
                modelId="anthropic.claude-3-haiku-20240307-v1:0",
                body=json.dumps({
                    "anthropic_version": "bedrock-2023-05-31",
                    "max_tokens": 200,
                    "messages": [
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ]
                })
            )
            
            result = json.loads(response["body"].read())
            return result["content"][0]["text"]
        except Exception as e:
            print(f"Summary generation failed: {e}")
            return text[:200] + "..."
    
    def _generate_embedding(self, text: str) -> list[float]:
        """Generate embedding using Bedrock Titan."""
        if len(text) > 8000:
            text = text[:8000]  # Titan limit
        
        try:
            response = self.bedrock_runtime.invoke_model(
                modelId="amazon.titan-embed-text-v2:0",
                body=json.dumps({
                    "inputText": text
                })
            )
            
            result = json.loads(response["body"].read())
            return result["embedding"]
        except Exception as e:
            print(f"Embedding generation failed: {e}")
            return []
    
    def _detect_language(self, text: str) -> str:
        """Detect language using Comprehend."""
        if len(text) > 5000:
            text = text[:5000]
        
        try:
            response = self.comprehend.detect_dominant_language(Text=text)
            languages = response["Languages"]
            if languages:
                return languages[0]["LanguageCode"]
        except Exception:
            pass
        
        return "en"
    
    def _extract_text_from_pdf(self, bucket: str, key: str) -> str:
        """Extract text from PDF using Textract."""
        try:
            response = self.textract.detect_document_text(
                Document={"S3Object": {"Bucket": bucket, "Name": key}}
            )
            
            text = ""
            for block in response["Blocks"]:
                if block["BlockType"] == "LINE":
                    text += block["Text"] + "\n"
            
            return text
        except Exception as e:
            print(f"PDF text extraction failed: {e}")
            return ""
    
    def _is_document(self, key: str) -> bool:
        """Check if file is a document."""
        extensions = [".txt", ".pdf", ".doc", ".docx", ".md", ".json", ".xml"]
        return any(key.lower().endswith(ext) for ext in extensions)
    
    def _extract_glossary_terms(self, content_metadata: ContentMetadata) -> list[str]:
        """Extract glossary terms from content metadata."""
        terms = set()
        
        # Add topics as glossary terms
        terms.update(content_metadata.topics)
        
        # Add entity types as glossary terms
        for entity in content_metadata.extracted_entities:
            if entity["confidence"] > 0.8:
                terms.add(entity["entity_type"].title())
        
        return list(terms)
    
    def _matches_query(self, asset: UnifiedAsset, query: str) -> bool:
        """Check if asset matches search query."""
        query_lower = query.lower()
        
        # Check name and description
        if query_lower in asset.name.lower() or query_lower in asset.description.lower():
            return True
        
        # Check glossary terms
        if any(query_lower in term.lower() for term in asset.glossary_terms):
            return True
        
        # Check topics
        if asset.content_metadata and asset.content_metadata.topics:
            if any(query_lower in topic.lower() for topic in asset.content_metadata.topics):
                return True
        
        return False
```

## Step 3: Implement Relationship Discovery

