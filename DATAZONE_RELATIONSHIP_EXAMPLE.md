# DataZone Relationship Discovery: Complete Example

## DataZone vs SageMaker Catalog

**Key Finding:** They're the SAME thing now!

### The Evolution

**Before (2024):**
- Amazon DataZone = Standalone data catalog service
- SageMaker Catalog = Separate catalog for ML assets

**Now (2025):**
- **SageMaker Unified Studio** = New unified platform
- **DataZone domains can be upgraded** to SageMaker Unified Studio
- **Same catalog, same APIs, same features**
- Both portals remain accessible during transition

### Why Use DataZone (or SageMaker Unified Studio)?

They're the same underlying service! Choose based on:

| Use Case | Recommendation |
|----------|----------------|
| **Data governance focus** | Start with DataZone |
| **ML/AI focus** | Start with SageMaker Unified Studio |
| **Both data + ML** | Use SageMaker Unified Studio (includes DataZone) |
| **Existing DataZone** | Upgrade to SageMaker Unified Studio |

**For our semantic layer:** Use **DataZone** (or upgraded SageMaker domain) - they're interchangeable!

---

## Complete Example: Discovering Relationships in DataZone

### Scenario

You have:
- **Structured Data:** `customers` table (Glue)
- **Unstructured Data:** `customer_onboarding_guide.pdf` (S3)
- **Goal:** Discover relationships between them

### Step 1: Set Up DataZone Domain

```bash
# Create DataZone domain (one-time setup)
aws datazone create-domain \
  --name "enterprise-data-catalog" \
  --description "Unified catalog for structured and unstructured data" \
  --domain-execution-role "arn:aws:iam::123456789012:role/DataZoneDomainRole"

# Output:
# {
#   "id": "dzd_abc123xyz",
#   "status": "CREATING"
# }
```

### Step 2: Create Business Glossary

```python
import boto3

datazone = boto3.client('datazone')
domain_id = 'dzd_abc123xyz'

# Create glossary
glossary_response = datazone.create_glossary(
    domainIdentifier=domain_id,
    name='Business Glossary',
    description='Core business terms',
    owningProjectIdentifier='project_123'
)

glossary_id = glossary_response['id']

# Define glossary terms
terms = [
    {
        'name': 'Customer',
        'shortDescription': 'Individual or organization that purchases products',
        'longDescription': '''
            A customer is any individual or organization that has purchased 
            or expressed interest in purchasing our products or services. 
            Customer data includes contact information, purchase history, 
            and preferences.
        '''
    },
    {
        'name': 'Onboarding',
        'shortDescription': 'Process of integrating new customers',
        'longDescription': '''
            Onboarding is the systematic process of welcoming and integrating 
            new customers into our platform, including account setup, training, 
            and initial configuration.
        '''
    },
    {
        'name': 'Contact Information',
        'shortDescription': 'Methods to reach a customer',
        'longDescription': '''
            Contact information includes email addresses, phone numbers, 
            mailing addresses, and other communication channels for 
            reaching customers.
        '''
    }
]

# Create each term
term_ids = {}
for term in terms:
    response = datazone.create_glossary_term(
        domainIdentifier=domain_id,
        glossaryIdentifier=glossary_id,
        name=term['name'],
        shortDescription=term['shortDescription'],
        longDescription=term['longDescription']
    )
    term_ids[term['name']] = response['id']

print(f"Created {len(term_ids)} glossary terms")
```

### Step 3: Publish Structured Data (Glue Table)

```python
# Assume you already have a Glue table
# Now publish it to DataZone

# Create DataZone project
project_response = datazone.create_project(
    domainIdentifier=domain_id,
    name='Customer Data Project',
    description='Project for customer-related data assets'
)
project_id = project_response['id']

# Create Glue data source
data_source_response = datazone.create_data_source(
    domainIdentifier=domain_id,
    projectIdentifier=project_id,
    name='Glue Customer Tables',
    type='GLUE',
    configuration={
        'glueRunConfiguration': {
            'catalogId': '123456789012',
            'databaseName': 'customer_db',
            'tableNames': ['customers']
        }
    },
    enableSetting='ENABLED'
)

data_source_id = data_source_response['id']

# Run data source to import table
run_response = datazone.start_data_source_run(
    domainIdentifier=domain_id,
    dataSourceIdentifier=data_source_id
)

print(f"Data source run started: {run_response['id']}")

# Wait for completion...
# Once complete, the table is in project inventory

# Get the asset
search_response = datazone.search(
    domainIdentifier=domain_id,
    searchScope='ASSET',
    searchText='customers',
    owningProjectIdentifier=project_id
)

customers_asset = search_response['items'][0]['assetItem']
customers_asset_id = customers_asset['identifier']

# Add glossary terms to the table
datazone.update_asset(
    domainIdentifier=domain_id,
    identifier=customers_asset_id,
    glossaryTerms=[
        term_ids['Customer'],
        term_ids['Contact Information']
    ]
)

# Publish to catalog
datazone.create_asset_revision(
    domainIdentifier=domain_id,
    identifier=customers_asset_id,
    name='Customer Master Table',
    description='Master table containing all customer information including contact details and demographics',
    typeRevision='1'
)

print(f"Published customers table with glossary terms: Customer, Contact Information")
```

### Step 4: Publish Unstructured Data (S3 Document)

```python
# Create S3 asset manually
s3_asset_response = datazone.create_asset(
    domainIdentifier=domain_id,
    owningProjectIdentifier=project_id,
    name='Customer Onboarding Guide',
    description='Comprehensive guide for onboarding new customers',
    typeIdentifier='S3ObjectCollectionAssetType',
    formsInput=[
        {
            'formName': 'S3ObjectCollectionForm',
            'content': json.dumps({
                's3Location': 'arn:aws:s3:::my-docs-bucket/guides/customer_onboarding_guide.pdf'
            })
        }
    ],
    glossaryTerms=[
        term_ids['Customer'],
        term_ids['Onboarding']
    ]
)

s3_asset_id = s3_asset_response['id']

# Publish to catalog
datazone.create_asset_revision(
    domainIdentifier=domain_id,
    identifier=s3_asset_id,
    name='Customer Onboarding Guide',
    description='Step-by-step guide for customer onboarding process, including data entry procedures',
    typeRevision='1'
)

print(f"Published S3 document with glossary terms: Customer, Onboarding")
```

### Step 5: Discover Relationships via Glossary Terms

```python
def discover_relationships(domain_id, asset_id):
    """
    Discover relationships between assets based on shared glossary terms.
    """
    # Get the source asset
    asset = datazone.get_asset(
        domainIdentifier=domain_id,
        identifier=asset_id
    )
    
    # Extract glossary terms
    glossary_terms = asset.get('glossaryTerms', [])
    term_names = [term['name'] for term in glossary_terms]
    
    print(f"\nAsset: {asset['name']}")
    print(f"Glossary Terms: {term_names}")
    
    # Search for other assets with same terms
    relationships = []
    
    for term in glossary_terms:
        # Search by glossary term
        search_response = datazone.search(
            domainIdentifier=domain_id,
            searchScope='ASSET',
            filters={
                'filter': {
                    'attribute': 'GLOSSARY_TERM',
                    'value': term['name']
                }
            }
        )
        
        for item in search_response.get('items', []):
            related_asset = item['assetItem']
            
            # Skip self
            if related_asset['identifier'] == asset_id:
                continue
            
            relationships.append({
                'related_asset_id': related_asset['identifier'],
                'related_asset_name': related_asset['name'],
                'related_asset_type': related_asset['typeName'],
                'relationship_type': 'related_to',
                'shared_term': term['name'],
                'confidence': 1.0,  # High confidence - curated by business
                'method': 'glossary_term'
            })
    
    return relationships

# Discover relationships for customers table
print("\n=== Discovering Relationships for Customers Table ===")
table_relationships = discover_relationships(domain_id, customers_asset_id)

for rel in table_relationships:
    print(f"\n✓ Related Asset: {rel['related_asset_name']}")
    print(f"  Type: {rel['related_asset_type']}")
    print(f"  Shared Term: {rel['shared_term']}")
    print(f"  Confidence: {rel['confidence']}")

# Output:
# === Discovering Relationships for Customers Table ===
# Asset: Customer Master Table
# Glossary Terms: ['Customer', 'Contact Information']
#
# ✓ Related Asset: Customer Onboarding Guide
#   Type: S3ObjectCollectionAssetType
#   Shared Term: Customer
#   Confidence: 1.0

# Discover relationships for document
print("\n=== Discovering Relationships for Onboarding Guide ===")
doc_relationships = discover_relationships(domain_id, s3_asset_id)

for rel in doc_relationships:
    print(f"\n✓ Related Asset: {rel['related_asset_name']}")
    print(f"  Type: {rel['related_asset_type']}")
    print(f"  Shared Term: {rel['shared_term']}")
    print(f"  Confidence: {rel['confidence']}")

# Output:
# === Discovering Relationships for Onboarding Guide ===
# Asset: Customer Onboarding Guide
# Glossary Terms: ['Customer', 'Onboarding']
#
# ✓ Related Asset: Customer Master Table
#   Type: GlueTableAssetType
#   Shared Term: Customer
#   Confidence: 1.0
```

### Step 6: Enhanced Discovery with Metadata Forms

```python
# Create custom metadata form for relationships
form_response = datazone.create_form_type(
    domainIdentifier=domain_id,
    name='RelationshipMetadata',
    description='Metadata for documenting relationships between assets',
    owningProjectIdentifier=project_id,
    model={
        'smithy': json.dumps({
            'fields': [
                {
                    'fieldName': 'relatedAssets',
                    'typeName': 'String',
                    'description': 'Comma-separated list of related asset IDs',
                    'required': False
                },
                {
                    'fieldName': 'relationshipType',
                    'typeName': 'String',
                    'description': 'Type of relationship (references, derived_from, related_to)',
                    'required': False
                },
                {
                    'fieldName': 'relationshipDescription',
                    'typeName': 'String',
                    'description': 'Description of how assets are related',
                    'required': False
                }
            ]
        })
    }
)

# Add relationship metadata to customers table
datazone.update_asset(
    domainIdentifier=domain_id,
    identifier=customers_asset_id,
    formsInput=[
        {
            'formName': 'RelationshipMetadata',
            'content': json.dumps({
                'relatedAssets': s3_asset_id,
                'relationshipType': 'documented_in',
                'relationshipDescription': 'Customer onboarding guide documents the process for entering data into this table'
            })
        }
    ]
)

print("Added explicit relationship metadata")
```

### Step 7: Query Relationships via MCP Semantic Layer

```python
# This is what the MCP server would do

class DataZoneRelationshipHandler:
    def __init__(self, domain_id):
        self.datazone = boto3.client('datazone')
        self.domain_id = domain_id
    
    def discover_relationships(self, asset_id, relationship_types=None):
        """
        Discover relationships for an asset.
        
        Returns relationships discovered through:
        1. Shared glossary terms
        2. Explicit relationship metadata
        3. DataZone lineage (if available)
        """
        relationships = []
        
        # Get asset details
        asset = self.datazone.get_asset(
            domainIdentifier=self.domain_id,
            identifier=asset_id
        )
        
        # 1. Glossary-based relationships
        glossary_rels = self._find_glossary_relationships(asset)
        relationships.extend(glossary_rels)
        
        # 2. Metadata-based relationships
        metadata_rels = self._find_metadata_relationships(asset)
        relationships.extend(metadata_rels)
        
        # 3. Lineage-based relationships (if available)
        lineage_rels = self._find_lineage_relationships(asset)
        relationships.extend(lineage_rels)
        
        # Filter by relationship type if specified
        if relationship_types:
            relationships = [
                r for r in relationships 
                if r['type'] in relationship_types
            ]
        
        return relationships
    
    def _find_glossary_relationships(self, asset):
        """Find assets sharing glossary terms."""
        relationships = []
        
        glossary_terms = asset.get('glossaryTerms', [])
        
        for term in glossary_terms:
            # Search for assets with this term
            search_response = self.datazone.search(
                domainIdentifier=self.domain_id,
                searchScope='ASSET',
                filters={
                    'filter': {
                        'attribute': 'GLOSSARY_TERM',
                        'value': term['name']
                    }
                }
            )
            
            for item in search_response.get('items', []):
                related = item['assetItem']
                
                if related['identifier'] != asset['id']:
                    relationships.append({
                        'source_id': asset['id'],
                        'source_name': asset['name'],
                        'target_id': related['identifier'],
                        'target_name': related['name'],
                        'target_type': related['typeName'],
                        'type': 'related_to',
                        'confidence': 1.0,
                        'method': 'glossary_term',
                        'metadata': {
                            'shared_term': term['name'],
                            'term_definition': term.get('shortDescription', '')
                        }
                    })
        
        return relationships
    
    def _find_metadata_relationships(self, asset):
        """Find explicitly documented relationships."""
        relationships = []
        
        # Check for RelationshipMetadata form
        forms = asset.get('formsOutput', [])
        
        for form in forms:
            if form['formName'] == 'RelationshipMetadata':
                content = json.loads(form['content'])
                
                related_ids = content.get('relatedAssets', '').split(',')
                rel_type = content.get('relationshipType', 'related_to')
                description = content.get('relationshipDescription', '')
                
                for related_id in related_ids:
                    if related_id.strip():
                        # Get related asset details
                        try:
                            related = self.datazone.get_asset(
                                domainIdentifier=self.domain_id,
                                identifier=related_id.strip()
                            )
                            
                            relationships.append({
                                'source_id': asset['id'],
                                'source_name': asset['name'],
                                'target_id': related['id'],
                                'target_name': related['name'],
                                'target_type': related['typeName'],
                                'type': rel_type,
                                'confidence': 1.0,
                                'method': 'explicit_metadata',
                                'metadata': {
                                    'description': description
                                }
                            })
                        except Exception as e:
                            print(f"Error getting related asset {related_id}: {e}")
        
        return relationships
    
    def _find_lineage_relationships(self, asset):
        """Find relationships through data lineage."""
        # DataZone lineage API (preview feature)
        # This would query upstream/downstream relationships
        # Not fully implemented in this example
        return []

# Usage in MCP server
handler = DataZoneRelationshipHandler(domain_id='dzd_abc123xyz')

# Discover relationships for customers table
relationships = handler.discover_relationships(
    asset_id=customers_asset_id,
    relationship_types=['related_to', 'documented_in']
)

print(f"\nFound {len(relationships)} relationships:")
for rel in relationships:
    print(f"\n{rel['source_name']} --[{rel['type']}]--> {rel['target_name']}")
    print(f"  Method: {rel['method']}")
    print(f"  Confidence: {rel['confidence']}")
    if 'metadata' in rel:
        print(f"  Metadata: {rel['metadata']}")
```

### Step 8: MCP Tool Response

```json
{
  "tool": "semantic/discover_relationships",
  "arguments": {
    "asset_id": "customers_table",
    "relationship_types": ["related_to", "documented_in"]
  },
  "response": {
    "asset": {
      "id": "customers_table",
      "name": "Customer Master Table",
      "type": "table",
      "database": "customer_db"
    },
    "relationships": [
      {
        "target": {
          "id": "customer_onboarding_guide",
          "name": "Customer Onboarding Guide",
          "type": "document",
          "storage_location": "s3://my-docs-bucket/guides/customer_onboarding_guide.pdf"
        },
        "relationship_type": "related_to",
        "confidence": 1.0,
        "discovery_method": "glossary_term",
        "metadata": {
          "shared_glossary_term": "Customer",
          "term_definition": "Individual or organization that purchases products"
        }
      },
      {
        "target": {
          "id": "customer_onboarding_guide",
          "name": "Customer Onboarding Guide",
          "type": "document",
          "storage_location": "s3://my-docs-bucket/guides/customer_onboarding_guide.pdf"
        },
        "relationship_type": "documented_in",
        "confidence": 1.0,
        "discovery_method": "explicit_metadata",
        "metadata": {
          "description": "Customer onboarding guide documents the process for entering data into this table"
        }
      }
    ],
    "total_relationships": 2
  }
}
```

## Summary

**How DataZone Handles Relationships:**

1. **Glossary Terms** - Primary method
   - Business users define terms
   - Assets tagged with terms
   - Automatic discovery of shared terms
   - High confidence (curated)

2. **Metadata Forms** - Explicit documentation
   - Custom forms for relationships
   - Manual documentation
   - Very high confidence

3. **Lineage** - Data flow tracking
   - Upstream/downstream dependencies
   - Automatic tracking (preview)
   - Shows data transformations

4. **Search** - Discovery by business context
   - Semantic search across catalog
   - Finds related assets
   - Business-friendly

**Key Advantages:**
- ✅ No AI services needed
- ✅ Business-driven relationships
- ✅ High confidence
- ✅ Governed and auditable
- ✅ Works for structured + unstructured
- ✅ Low cost

**When to Enhance:**
- Add Textract/Comprehend for content-based relationships
- Add Bedrock KB for semantic similarity
- Only if business glossaries insufficient
