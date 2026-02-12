"""AWS S3 implementation for unstructured data."""

import boto3
from typing import List, Optional, Dict
from datetime import datetime

from semantic_layer.backend.interfaces import IUnstructuredDataHandler
from semantic_layer.models.asset import UnstructuredAsset, ContentMetadata, ExtractedEntity
from semantic_layer.models.governance import QualityRuleResult


class S3UnstructuredHandler(IUnstructuredDataHandler):
    """AWS S3 implementation for unstructured data."""
    
    def __init__(self, bucket: str, region: str = "us-east-1"):
        self.s3 = boto3.client('s3', region_name=region)
        self.textract = boto3.client('textract', region_name=region)
        self.comprehend = boto3.client('comprehend', region_name=region)
        self.bucket = bucket
        self.region = region
    
    def search_assets(
        self,
        search_query: Optional[str] = None,
        asset_types: Optional[List[str]] = None,
        max_results: int = 50
    ) -> List[UnstructuredAsset]:
        """Search S3 for documents."""
        assets = []
        
        try:
            # List objects in bucket
            paginator = self.s3.get_paginator('list_objects_v2')
            
            for page in paginator.paginate(Bucket=self.bucket):
                if 'Contents' not in page:
                    continue
                
                for obj in page['Contents']:
                    # Filter by file type
                    if not self._is_supported_document(obj['Key']):
                        continue
                    
                    # Get object metadata
                    try:
                        metadata = self.s3.head_object(Bucket=self.bucket, Key=obj['Key'])
                        
                        # Convert to UnstructuredAsset
                        asset = self._convert_s3_object_to_asset(obj, metadata)
                        
                        # Filter by search query
                        if search_query and not self._matches_query(asset, search_query):
                            continue
                        
                        assets.append(asset)
                        
                        if len(assets) >= max_results:
                            return assets
                    except Exception as e:
                        print(f"Error processing {obj['Key']}: {e}")
                        continue
        except Exception as e:
            print(f"Error searching S3 assets: {e}")
        
        return assets
    
    def get_asset(self, asset_id: str) -> UnstructuredAsset:
        """Get specific document from S3."""
        # asset_id is S3 key
        try:
            obj = self.s3.get_object(Bucket=self.bucket, Key=asset_id)
            metadata = self.s3.head_object(Bucket=self.bucket, Key=asset_id)
            
            return self._convert_s3_object_to_asset(
                {'Key': asset_id, 'Size': obj['ContentLength']},
                metadata
            )
        except Exception as e:
            raise ValueError(f"Asset not found: {asset_id}") from e
    
    def extract_metadata(
        self,
        asset_id: str,
        extract_entities: bool = True,
        extract_topics: bool = True,
        generate_summary: bool = True
    ) -> ContentMetadata:
        """Extract metadata from document using AWS AI services."""
        # Get document text
        text = self._extract_text(asset_id)
        
        # Extract entities
        entities = []
        if extract_entities and text:
            entities = self._extract_entities(text)
        
        # Extract topics
        topics = []
        if extract_topics and text:
            topics = self._extract_topics(text)
        
        # Generate summary
        summary = None
        if generate_summary and text:
            summary = self._generate_summary(text)
        
        # Get file metadata
        obj = self.s3.head_object(Bucket=self.bucket, Key=asset_id)
        
        return ContentMetadata(
            mime_type=obj.get('ContentType', 'application/octet-stream'),
            size_bytes=obj['ContentLength'],
            language='en',  # Simplified for v0.1.0
            encoding='utf-8',
            page_count=None,  # Would need to parse PDF
            word_count=len(text.split()) if text else 0,
            extracted_entities=entities,
            topics=topics,
            summary=summary,
            embedding_model=None,
            embedding_dimensions=None,
            has_embeddings=False
        )
    
    def evaluate_quality(self, asset_id: str) -> List[QualityRuleResult]:
        """Evaluate quality for unstructured data (basic checks)."""
        results = []
        
        try:
            # Check 1: File exists and readable
            obj = self.s3.head_object(Bucket=self.bucket, Key=asset_id)
            results.append(QualityRuleResult(
                rule_name='FileExists',
                rule_type='completeness',
                passed=True,
                score=1.0,
                severity='INFO',
                message='File exists and is readable'
            ))
            
            # Check 2: File size validity
            size = obj['ContentLength']
            size_valid = 0 < size < 100_000_000  # 100MB limit
            results.append(QualityRuleResult(
                rule_name='FileSizeValidity',
                rule_type='validity',
                passed=size_valid,
                score=1.0 if size_valid else 0.0,
                severity='ERROR' if not size_valid else 'INFO',
                message=f'File size: {size} bytes'
            ))
            
            # Check 3: Format validity
            mime_type = obj.get('ContentType', '')
            format_valid = mime_type in [
                'application/pdf', 'text/plain', 'text/markdown',
                'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
            ]
            results.append(QualityRuleResult(
                rule_name='FormatValidity',
                rule_type='validity',
                passed=format_valid,
                score=1.0 if format_valid else 0.0,
                severity='ERROR' if not format_valid else 'INFO',
                message=f'MIME type: {mime_type}'
            ))
            
            # Check 4: Metadata presence
            has_metadata = 'Metadata' in obj and len(obj['Metadata']) > 0
            results.append(QualityRuleResult(
                rule_name='MetadataPresence',
                rule_type='completeness',
                passed=has_metadata,
                score=1.0 if has_metadata else 0.5,
                severity='WARNING' if not has_metadata else 'INFO',
                message='Metadata present' if has_metadata else 'No metadata'
            ))
            
        except Exception as e:
            results.append(QualityRuleResult(
                rule_name='FileAccessibility',
                rule_type='completeness',
                passed=False,
                score=0.0,
                severity='ERROR',
                message=f'Cannot access file: {str(e)}'
            ))
        
        return results
    
    def generate_embeddings(
        self,
        asset_id: str,
        model: str = "amazon.titan-embed-text-v2:0"
    ) -> Optional[List[float]]:
        """Generate embeddings using Bedrock (optional in v0.1.0)."""
        # Not implemented in v0.1.0
        return None
    
    def _is_supported_document(self, key: str) -> bool:
        """Check if file is a supported document type."""
        return key.lower().endswith(('.pdf', '.txt', '.md', '.docx'))
    
    def _extract_text(self, asset_id: str) -> Optional[str]:
        """Extract text from document."""
        try:
            if asset_id.endswith('.txt') or asset_id.endswith('.md'):
                # Plain text
                obj = self.s3.get_object(Bucket=self.bucket, Key=asset_id)
                return obj['Body'].read().decode('utf-8')
            
            elif asset_id.endswith('.pdf'):
                # Use Textract for PDF (simplified - only first page for v0.1.0)
                try:
                    response = self.textract.detect_document_text(
                        Document={'S3Object': {'Bucket': self.bucket, 'Name': asset_id}}
                    )
                    
                    text = []
                    for block in response.get('Blocks', []):
                        if block['BlockType'] == 'LINE':
                            text.append(block['Text'])
                    
                    return '\n'.join(text)
                except Exception as e:
                    print(f"Textract error: {e}")
                    return None
        except Exception as e:
            print(f"Error extracting text: {e}")
        
        return None
    
    def _extract_entities(self, text: str) -> List[ExtractedEntity]:
        """Extract entities using Comprehend."""
        if not text or len(text) == 0:
            return []
        
        # Limit text length for Comprehend
        if len(text) > 5000:
            text = text[:5000]
        
        try:
            response = self.comprehend.detect_entities(
                Text=text,
                LanguageCode='en'
            )
            
            entities = []
            for entity in response.get('Entities', []):
                entities.append(ExtractedEntity(
                    entity_type=entity['Type'].lower(),
                    value=entity['Text'],
                    confidence=entity['Score'],
                    source_location=None
                ))
            
            return entities
        except Exception as e:
            print(f"Entity extraction error: {e}")
            return []
    
    def _extract_topics(self, text: str) -> List[str]:
        """Extract topics using Comprehend."""
        if not text or len(text) == 0:
            return []
        
        if len(text) > 5000:
            text = text[:5000]
        
        try:
            response = self.comprehend.detect_key_phrases(
                Text=text,
                LanguageCode='en'
            )
            
            return [phrase['Text'] for phrase in response.get('KeyPhrases', [])[:10]]
        except Exception as e:
            print(f"Topic extraction error: {e}")
            return []
    
    def _generate_summary(self, text: str) -> Optional[str]:
        """Generate summary (simplified for v0.1.0)."""
        if not text:
            return None
        # Take first 200 characters as summary
        return text[:200] + '...' if len(text) > 200 else text
    
    def _convert_s3_object_to_asset(self, obj: Dict, metadata: Dict) -> UnstructuredAsset:
        """Convert S3 object to UnstructuredAsset."""
        key = obj['Key']
        
        # Determine asset type
        if key.endswith('.pdf'):
            asset_type = 'document'
            mime_type = 'application/pdf'
        elif key.endswith('.txt'):
            asset_type = 'document'
            mime_type = 'text/plain'
        elif key.endswith('.md'):
            asset_type = 'document'
            mime_type = 'text/markdown'
        elif key.endswith('.docx'):
            asset_type = 'document'
            mime_type = 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
        else:
            asset_type = 'document'
            mime_type = metadata.get('ContentType', 'application/octet-stream')
        
        # Create basic content metadata
        content_metadata = ContentMetadata(
            mime_type=mime_type,
            size_bytes=obj.get('Size', metadata.get('ContentLength', 0)),
            language='en',
            encoding='utf-8'
        )
        
        last_modified = metadata.get('LastModified', datetime.now())
        
        return UnstructuredAsset(
            id=key,
            name=key.split('/')[-1],  # File name
            description=f"Document stored in S3: {key}",
            asset_type=asset_type,
            storage_location=f"s3://{self.bucket}/{key}",
            content_metadata=content_metadata,
            glossary_terms=[],
            owner='unknown',
            tags=metadata.get('Metadata', {}),
            created_at=last_modified.isoformat() if hasattr(last_modified, 'isoformat') else str(last_modified),
            updated_at=last_modified.isoformat() if hasattr(last_modified, 'isoformat') else str(last_modified)
        )
    
    def _matches_query(self, asset: UnstructuredAsset, query: str) -> bool:
        """Check if asset matches search query."""
        query_lower = query.lower()
        
        # Check name
        if query_lower in asset.name.lower():
            return True
        
        # Check description
        if query_lower in asset.description.lower():
            return True
        
        return False
