# AWS Deployment Guide - MCP Semantic Layer Extension

Complete guide to deploy and test the MCP Semantic Layer Extension with real AWS services.

## Prerequisites

- AWS Account with admin access
- AWS CLI configured (`aws configure`)
- Python 3.9+
- Sufficient AWS permissions for:
  - AWS Glue Data Catalog
  - Amazon S3
  - Amazon Textract (optional)
  - Amazon Comprehend (optional)
  - Amazon Bedrock (for v0.2.0 AI features)

**Note:** For v0.2.0 AI-powered metadata generation, you need access to Amazon Bedrock with Claude 3 Sonnet model enabled in your region.

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                  MCP Semantic Layer Server                   │
│                  (semantic_layer_server.py)                  │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                    Backend Handlers                          │
├─────────────────────────────────────────────────────────────┤
│  GlueStructuredHandler  │  S3UnstructuredHandler  │  ...    │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                      AWS Services                            │
├──────────────┬──────────────┬──────────────┬───────────────┤
│  Glue Data   │  Amazon S3   │   Textract   │  Comprehend   │
│   Catalog    │              │              │               │
└──────────────┴──────────────┴──────────────┴───────────────┘
```

## Step 1: Create S3 Bucket

```bash
# Set your region and bucket name
export AWS_REGION=us-east-1
export BUCKET_NAME=semantic-layer-demo-$(date +%s)

# Create bucket
aws s3 mb s3://${BUCKET_NAME} --region ${AWS_REGION}

echo "Bucket created: ${BUCKET_NAME}"
```

## Step 2: Upload Sample Data

### Structured Data (CSV files)

Create sample CSV files:

```bash
# Create data directory
mkdir -p sample_data

# Create customers.csv
cat > sample_data/customers.csv << 'EOF'
customer_id,customer_name,email,country,signup_date,status
1,Acme Corp,contact@acme.com,USA,2023-01-15,active
2,TechStart Inc,info@techstart.com,Canada,2023-02-20,active
3,Global Solutions,hello@global.com,UK,2023-03-10,active
4,DataCo,support@dataco.com,Germany,2023-04-05,inactive
5,CloudVentures,team@cloudventures.com,USA,2023-05-12,active
EOF

# Create orders.csv
cat > sample_data/orders.csv << 'EOF'
order_id,customer_id,product_name,quantity,amount,order_date,status
1001,1,Widget Pro,5,2500.00,2023-06-01,completed
1002,2,Service Plan,1,999.00,2023-06-02,completed
1003,1,Widget Basic,10,1500.00,2023-06-05,completed
1004,3,Enterprise License,1,5000.00,2023-06-10,pending
1005,5,Widget Pro,3,1500.00,2023-06-15,completed
1006,2,Support Package,1,1200.00,2023-06-20,completed
EOF

# Create products.csv
cat > sample_data/products.csv << 'EOF'
product_id,product_name,category,price,stock_quantity,supplier
P001,Widget Pro,Hardware,500.00,150,Supplier A
P002,Widget Basic,Hardware,150.00,300,Supplier A
P003,Service Plan,Software,999.00,999,Internal
P004,Enterprise License,Software,5000.00,50,Internal
P005,Support Package,Service,1200.00,999,Internal
EOF

# Upload to S3
aws s3 cp sample_data/ s3://${BUCKET_NAME}/data/ --recursive

echo "Structured data uploaded to s3://${BUCKET_NAME}/data/"
```

### Unstructured Data (Documents)

Create sample documents:

```bash
# Create documents directory
mkdir -p sample_documents

# Create customer_agreement.txt
cat > sample_documents/customer_agreement.txt << 'EOF'
CUSTOMER SERVICE AGREEMENT

Agreement Date: June 1, 2023
Customer: Acme Corp
Customer ID: 1

This agreement outlines the terms of service between our company and Acme Corp.

Services Provided:
- Widget Pro maintenance and support
- 24/7 technical assistance
- Quarterly business reviews

Contract Terms:
- Duration: 12 months
- Renewal: Automatic unless cancelled 30 days prior
- Payment Terms: Net 30

Contact Information:
Primary Contact: John Smith
Email: contact@acme.com
Phone: +1-555-0100

Quality Standards:
All services will be delivered according to ISO 9001 standards with 99.9% uptime guarantee.
EOF

# Create product_specifications.md
cat > sample_documents/product_specifications.md << 'EOF'
# Product Specifications

## Widget Pro (P001)

### Overview
Widget Pro is our flagship hardware product designed for enterprise customers.

### Technical Specifications
- Dimensions: 10" x 8" x 4"
- Weight: 2.5 lbs
- Power: 110-240V AC
- Connectivity: WiFi, Ethernet, Bluetooth

### Features
- Advanced processing capabilities
- Cloud integration
- Real-time monitoring
- Automated alerts

### Supplier Information
- Primary Supplier: Supplier A
- Lead Time: 2-3 weeks
- Minimum Order: 10 units

### Quality Certifications
- ISO 9001:2015
- CE Marking
- FCC Compliant

### Pricing
- Unit Price: $500.00
- Volume Discount: 10% for orders over 50 units
- Enterprise Pricing: Contact sales

### Related Products
- Widget Basic (P002) - Entry-level version
- Support Package (P005) - Recommended add-on
EOF

# Create supplier_contract.txt
cat > sample_documents/supplier_contract.txt << 'EOF'
SUPPLIER AGREEMENT

Contract Number: SUP-2023-001
Supplier: Supplier A
Effective Date: January 1, 2023

Products Covered:
- Widget Pro (P001)
- Widget Basic (P002)

Terms and Conditions:
1. Supplier agrees to provide products meeting all quality specifications
2. Lead time: 2-3 weeks from order placement
3. Payment terms: Net 45 days
4. Quality guarantee: 99.5% defect-free rate

Pricing:
- Widget Pro: $250.00 per unit (wholesale)
- Widget Basic: $75.00 per unit (wholesale)
- Minimum order quantity: 50 units

Quality Standards:
All products must meet ISO 9001:2015 standards and pass our quality inspection process.

Contact:
Supplier A Representative: Jane Doe
Email: jane@suppliera.com
Phone: +1-555-0200
EOF

# Upload documents to S3
aws s3 cp sample_documents/ s3://${BUCKET_NAME}/documents/ --recursive

echo "Unstructured data uploaded to s3://${BUCKET_NAME}/documents/"
```

## Step 3: Create Glue Database and Tables

```bash
# Set Glue database name
export GLUE_DATABASE=semantic_layer_demo

# Create Glue database
aws glue create-database \
  --database-input "{
    \"Name\": \"${GLUE_DATABASE}\",
    \"Description\": \"Demo database for MCP Semantic Layer Extension\"
  }" \
  --region ${AWS_REGION}

# Create customers table
aws glue create-table \
  --database-name ${GLUE_DATABASE} \
  --table-input "{
    \"Name\": \"customers\",
    \"Description\": \"Customer master data with contact information and status\",
    \"StorageDescriptor\": {
      \"Columns\": [
        {\"Name\": \"customer_id\", \"Type\": \"int\", \"Comment\": \"Unique customer identifier\"},
        {\"Name\": \"customer_name\", \"Type\": \"string\", \"Comment\": \"Company or individual name\"},
        {\"Name\": \"email\", \"Type\": \"string\", \"Comment\": \"Primary contact email\"},
        {\"Name\": \"country\", \"Type\": \"string\", \"Comment\": \"Customer country\"},
        {\"Name\": \"signup_date\", \"Type\": \"date\", \"Comment\": \"Date customer signed up\"},
        {\"Name\": \"status\", \"Type\": \"string\", \"Comment\": \"Account status: active or inactive\"}
      ],
      \"Location\": \"s3://${BUCKET_NAME}/data/customers.csv\",
      \"InputFormat\": \"org.apache.hadoop.mapred.TextInputFormat\",
      \"OutputFormat\": \"org.apache.hadoop.hive.ql.io.HiveIgnoreKeyTextOutputFormat\",
      \"SerdeInfo\": {
        \"SerializationLibrary\": \"org.apache.hadoop.hive.serde2.lazy.LazySimpleSerDe\",
        \"Parameters\": {
          \"field.delim\": \",\",
          \"skip.header.line.count\": \"1\"
        }
      }
    },
    \"Parameters\": {
      \"classification\": \"csv\",
      \"glossary_terms\": \"customer, contact, account\",
      \"data_owner\": \"Sales Team\",
      \"data_quality_score\": \"0.95\"
    }
  }" \
  --region ${AWS_REGION}

# Create orders table
aws glue create-table \
  --database-name ${GLUE_DATABASE} \
  --table-input "{
    \"Name\": \"orders\",
    \"Description\": \"Customer orders with product and payment information\",
    \"StorageDescriptor\": {
      \"Columns\": [
        {\"Name\": \"order_id\", \"Type\": \"int\", \"Comment\": \"Unique order identifier\"},
        {\"Name\": \"customer_id\", \"Type\": \"int\", \"Comment\": \"Foreign key to customers table\"},
        {\"Name\": \"product_name\", \"Type\": \"string\", \"Comment\": \"Product ordered\"},
        {\"Name\": \"quantity\", \"Type\": \"int\", \"Comment\": \"Number of units ordered\"},
        {\"Name\": \"amount\", \"Type\": \"decimal(10,2)\", \"Comment\": \"Total order amount\"},
        {\"Name\": \"order_date\", \"Type\": \"date\", \"Comment\": \"Date order was placed\"},
        {\"Name\": \"status\", \"Type\": \"string\", \"Comment\": \"Order status: pending, completed, cancelled\"}
      ],
      \"Location\": \"s3://${BUCKET_NAME}/data/orders.csv\",
      \"InputFormat\": \"org.apache.hadoop.mapred.TextInputFormat\",
      \"OutputFormat\": \"org.apache.hadoop.hive.ql.io.HiveIgnoreKeyTextOutputFormat\",
      \"SerdeInfo\": {
        \"SerializationLibrary\": \"org.apache.hadoop.hive.serde2.lazy.LazySimpleSerDe\",
        \"Parameters\": {
          \"field.delim\": \",\",
          \"skip.header.line.count\": \"1\"
        }
      }
    },
    \"Parameters\": {
      \"classification\": \"csv\",
      \"glossary_terms\": \"order, transaction, revenue\",
      \"data_owner\": \"Sales Team\",
      \"data_quality_score\": \"0.92\"
    }
  }" \
  --region ${AWS_REGION}

# Create products table
aws glue create-table \
  --database-name ${GLUE_DATABASE} \
  --table-input "{
    \"Name\": \"products\",
    \"Description\": \"Product catalog with pricing and inventory\",
    \"StorageDescriptor\": {
      \"Columns\": [
        {\"Name\": \"product_id\", \"Type\": \"string\", \"Comment\": \"Unique product identifier\"},
        {\"Name\": \"product_name\", \"Type\": \"string\", \"Comment\": \"Product name\"},
        {\"Name\": \"category\", \"Type\": \"string\", \"Comment\": \"Product category\"},
        {\"Name\": \"price\", \"Type\": \"decimal(10,2)\", \"Comment\": \"Unit price\"},
        {\"Name\": \"stock_quantity\", \"Type\": \"int\", \"Comment\": \"Available inventory\"},
        {\"Name\": \"supplier\", \"Type\": \"string\", \"Comment\": \"Primary supplier name\"}
      ],
      \"Location\": \"s3://${BUCKET_NAME}/data/products.csv\",
      \"InputFormat\": \"org.apache.hadoop.mapred.TextInputFormat\",
      \"OutputFormat\": \"org.apache.hadoop.hive.ql.io.HiveIgnoreKeyTextOutputFormat\",
      \"SerdeInfo\": {
        \"SerializationLibrary\": \"org.apache.hadoop.hive.serde2.lazy.LazySimpleSerDe\",
        \"Parameters\": {
          \"field.delim\": \",\",
          \"skip.header.line.count\": \"1\"
        }
      }
    },
    \"Parameters\": {
      \"classification\": \"csv\",
      \"glossary_terms\": \"product, inventory, catalog\",
      \"data_owner\": \"Product Team\",
      \"data_quality_score\": \"0.98\"
    }
  }" \
  --region ${AWS_REGION}

echo "Glue database and tables created successfully"
```

## Step 4: Configure Environment

```bash
# Get AWS account ID
export AWS_ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)

# Create .env file
cat > .env << EOF
# AWS Configuration
AWS_REGION=${AWS_REGION}
GLUE_CATALOG_ID=${AWS_ACCOUNT_ID}
S3_BUCKET=${BUCKET_NAME}

# Semantic Layer Configuration
TRUST_THRESHOLD=0.85
ENABLE_VECTOR_SEARCH=false
LOG_LEVEL=INFO
EOF

echo "Environment configured in .env file"
```

## Step 5: Install Dependencies

```bash
# Install Python dependencies
pip install -r requirements.txt

echo "Dependencies installed"
```

## Step 6: Test the Semantic Layer

### Test 1: Discover Structured Data

```bash
python << 'PYTHON_EOF'
import os
from semantic_layer.models.config import SemanticLayerConfig
from semantic_layer.aws.glue_handler import GlueStructuredHandler
from semantic_layer.core.discovery import AssetDiscoveryEngine
from semantic_layer.core.quality import QualityAssessmentFramework

# Load config
config = SemanticLayerConfig.from_env()

# Initialize handlers
glue_handler = GlueStructuredHandler(
    catalog_id=config.glue_catalog_id,
    region=config.aws_region
)

# Create mock unstructured handler for discovery engine
class MockUnstructuredHandler:
    def search_assets(self, **kwargs):
        return []

quality_framework = QualityAssessmentFramework(
    structured_handler=glue_handler,
    unstructured_handler=MockUnstructuredHandler(),
    trust_threshold=config.trust_threshold
)

discovery_engine = AssetDiscoveryEngine(
    structured_handler=glue_handler,
    unstructured_handler=MockUnstructuredHandler(),
    quality_framework=quality_framework
)

# Test discovery
print("=" * 60)
print("TEST 1: Discover Assets by Business Terms")
print("=" * 60)

result = discovery_engine.discover(
    search_query="customer",
    glossary_terms=["customer", "order"],
    min_quality_score=0.85
)

print(f"\nFound {result['total_count']} assets:")
for asset in result['assets']:
    print(f"\n  Asset: {asset['name']}")
    print(f"  Description: {asset['description']}")
    print(f"  Quality Score: {asset.get('governance_metadata', {}).get('quality_score', 'N/A')}")
    print(f"  Glossary Terms: {', '.join(asset.get('glossary_terms', []))}")

PYTHON_EOF
```

### Test 2: Discover Unstructured Data

```bash
python << 'PYTHON_EOF'
import os
from semantic_layer.models.config import SemanticLayerConfig
from semantic_layer.aws.s3_handler import S3UnstructuredHandler

# Load config
config = SemanticLayerConfig.from_env()

# Initialize S3 handler
s3_handler = S3UnstructuredHandler(
    bucket=config.s3_bucket,
    region=config.aws_region
)

print("=" * 60)
print("TEST 2: Discover Unstructured Data (Documents)")
print("=" * 60)

# Search for documents
assets = s3_handler.search_assets(
    search_query="customer",
    max_results=10
)

print(f"\nFound {len(assets)} documents:")
for asset in assets:
    print(f"\n  Document: {asset.name}")
    print(f"  Location: {asset.storage_location}")
    print(f"  Type: {asset.asset_type}")
    print(f"  Size: {asset.content_metadata.size_bytes if asset.content_metadata else 'N/A'} bytes")

PYTHON_EOF
```

### Test 3: Extract Metadata from Documents

```bash
python << 'PYTHON_EOF'
import os
from semantic_layer.models.config import SemanticLayerConfig
from semantic_layer.aws.s3_handler import S3UnstructuredHandler

# Load config
config = SemanticLayerConfig.from_env()

# Initialize S3 handler
s3_handler = S3UnstructuredHandler(
    bucket=config.s3_bucket,
    region=config.aws_region
)

print("=" * 60)
print("TEST 3: Extract Metadata from Document")
print("=" * 60)

# Extract metadata from customer agreement
try:
    metadata = s3_handler.extract_metadata(
        asset_id="documents/customer_agreement.txt",
        extract_entities=True,
        extract_topics=True,
        generate_summary=True
    )
    
    print(f"\nDocument: customer_agreement.txt")
    print(f"MIME Type: {metadata.mime_type}")
    print(f"Size: {metadata.size_bytes} bytes")
    print(f"Word Count: {metadata.word_count}")
    
    if metadata.extracted_entities:
        print(f"\nExtracted Entities ({len(metadata.extracted_entities)}):")
        for entity in metadata.extracted_entities[:5]:
            print(f"  - {entity.entity_type}: {entity.value} (confidence: {entity.confidence:.2f})")
    
    if metadata.topics:
        print(f"\nTopics ({len(metadata.topics)}):")
        for topic in metadata.topics[:5]:
            print(f"  - {topic}")
    
    if metadata.summary:
        print(f"\nSummary:")
        print(f"  {metadata.summary}")

except Exception as e:
    print(f"Error: {e}")

PYTHON_EOF
```

### Test 4: Trust Gate Validation

```bash
python << 'PYTHON_EOF'
import os
from semantic_layer.models.config import SemanticLayerConfig
from semantic_layer.aws.glue_handler import GlueStructuredHandler
from semantic_layer.core.quality import QualityAssessmentFramework
from semantic_layer.core.trust_gate import TrustGateEnforcer
from semantic_layer.models.asset import SemanticAsset

# Load config
config = SemanticLayerConfig.from_env()

# Initialize handlers
glue_handler = GlueStructuredHandler(
    catalog_id=config.glue_catalog_id,
    region=config.aws_region
)

class MockUnstructuredHandler:
    def search_assets(self, **kwargs):
        return []
    def evaluate_quality(self, asset_id):
        return []

quality_framework = QualityAssessmentFramework(
    structured_handler=glue_handler,
    unstructured_handler=MockUnstructuredHandler(),
    trust_threshold=config.trust_threshold
)

trust_gate = TrustGateEnforcer(
    quality_framework=quality_framework,
    trust_threshold=config.trust_threshold
)

print("=" * 60)
print("TEST 4: Trust Gate Validation")
print("=" * 60)

# Get customers table
structured_asset = glue_handler.get_asset("semantic_layer_demo.customers")
asset = SemanticAsset.from_structured(structured_asset)

# Validate
result = trust_gate.validate(asset, "read")

print(f"\nAsset: {asset.name}")
print(f"Quality Score: {result['governance']['quality_score']}")
print(f"Access Allowed: {result['allowed']}")
print(f"Reason: {result['reason']}")

if not result['allowed']:
    print(f"Corrective Action: {result['corrective_action']}")

PYTHON_EOF
```

### Test 5: Relationship Discovery

```bash
python << 'PYTHON_EOF'
import os
from semantic_layer.models.config import SemanticLayerConfig
from semantic_layer.aws.glue_handler import GlueStructuredHandler
from semantic_layer.aws.s3_handler import S3UnstructuredHandler
from semantic_layer.aws.relationship_handler import AWSRelationshipHandler
from semantic_layer.core.relationships import RelationshipDiscoveryEngine

# Load config
config = SemanticLayerConfig.from_env()

# Initialize handlers
glue_handler = GlueStructuredHandler(
    catalog_id=config.glue_catalog_id,
    region=config.aws_region
)

s3_handler = S3UnstructuredHandler(
    bucket=config.s3_bucket,
    region=config.aws_region
)

relationship_handler = AWSRelationshipHandler(
    structured_handler=glue_handler,
    unstructured_handler=s3_handler
)

relationship_engine = RelationshipDiscoveryEngine(
    relationship_handler=relationship_handler
)

print("=" * 60)
print("TEST 5: Relationship Discovery")
print("=" * 60)

# Discover relationships from customers table
graph = relationship_engine.discover(
    asset_id="semantic_layer_demo.customers",
    relationship_types=["foreign_key", "related_to"],
    max_depth=2,
    min_strength=0.5
)

print(f"\nRelationship Graph for 'customers' table:")
print(f"Total Nodes: {len(graph.nodes)}")
print(f"Total Edges: {len(graph.edges)}")

if graph.nodes:
    print(f"\nNodes:")
    for node in graph.nodes:
        print(f"  - {node.asset_name} ({node.asset_type}, depth: {node.depth})")

if graph.edges:
    print(f"\nRelationships:")
    for edge in graph.edges:
        print(f"  - {edge.source_id} → {edge.target_id}")
        print(f"    Type: {edge.relationship_type}, Strength: {edge.strength:.2f}")
        if edge.description:
            print(f"    Description: {edge.description}")

PYTHON_EOF
```

### Test 6: Unified Search

```bash
python << 'PYTHON_EOF'
import os
from semantic_layer.models.config import SemanticLayerConfig
from semantic_layer.aws.glue_handler import GlueStructuredHandler
from semantic_layer.aws.s3_handler import S3UnstructuredHandler
from semantic_layer.aws.relationship_handler import AWSRelationshipHandler
from semantic_layer.core.discovery import AssetDiscoveryEngine
from semantic_layer.core.quality import QualityAssessmentFramework
from semantic_layer.core.relationships import RelationshipDiscoveryEngine
from semantic_layer.core.search import UnifiedSearchCoordinator

# Load config
config = SemanticLayerConfig.from_env()

# Initialize all components
glue_handler = GlueStructuredHandler(
    catalog_id=config.glue_catalog_id,
    region=config.aws_region
)

s3_handler = S3UnstructuredHandler(
    bucket=config.s3_bucket,
    region=config.aws_region
)

quality_framework = QualityAssessmentFramework(
    structured_handler=glue_handler,
    unstructured_handler=s3_handler,
    trust_threshold=config.trust_threshold
)

discovery_engine = AssetDiscoveryEngine(
    structured_handler=glue_handler,
    unstructured_handler=s3_handler,
    quality_framework=quality_framework
)

relationship_handler = AWSRelationshipHandler(
    structured_handler=glue_handler,
    unstructured_handler=s3_handler
)

relationship_engine = RelationshipDiscoveryEngine(
    relationship_handler=relationship_handler
)

search_coordinator = UnifiedSearchCoordinator(
    discovery_engine=discovery_engine,
    relationship_engine=relationship_engine
)

print("=" * 60)
print("TEST 6: Unified Search (Structured + Unstructured)")
print("=" * 60)

# Search for "customer" across all data types
result = search_coordinator.search(
    query="customer",
    search_types=["keyword", "semantic"],
    asset_types=["table", "document"],
    min_quality_score=0.80,
    max_results=10,
    include_relationships=True
)

print(f"\nSearch Results for 'customer':")
print(f"Total Results: {result['total_results']}")

if result['structured_results']:
    print(f"\nStructured Data ({len(result['structured_results'])} results):")
    for asset in result['structured_results']:
        print(f"  - {asset['name']} (Quality: {asset.get('governance_metadata', {}).get('quality_score', 'N/A')})")

if result['unstructured_results']:
    print(f"\nUnstructured Data ({len(result['unstructured_results'])} results):")
    for asset in result['unstructured_results']:
        print(f"  - {asset['name']} ({asset['asset_type']})")

if result.get('relationships'):
    print(f"\nRelationships Found: {len(result['relationships'])}")

PYTHON_EOF
```

## Step 7: Run Full MCP Server

```bash
# Start the MCP server
python semantic_layer_server.py
```

The server will start and expose all 6 semantic layer tools via MCP.

## Step 8: Test with MCP Client

You can now test with any MCP client (Claude Desktop, etc.) by calling the semantic tools:

```json
{
  "tool": "semantic_discover",
  "arguments": {
    "search_query": "customer orders",
    "glossary_terms": ["customer", "order", "revenue"],
    "min_quality_score": 0.85
  }
}
```

## Cleanup

To remove all AWS resources:

```bash
# Delete Glue tables
aws glue delete-table --database-name ${GLUE_DATABASE} --name customers --region ${AWS_REGION}
aws glue delete-table --database-name ${GLUE_DATABASE} --name orders --region ${AWS_REGION}
aws glue delete-table --database-name ${GLUE_DATABASE} --name products --region ${AWS_REGION}

# Delete Glue database
aws glue delete-database --name ${GLUE_DATABASE} --region ${AWS_REGION}

# Delete S3 bucket and contents
aws s3 rb s3://${BUCKET_NAME} --force

# Remove local files
rm -rf sample_data sample_documents .env

echo "Cleanup complete"
```

## Troubleshooting

### Issue: "Access Denied" errors

**Solution:** Ensure your AWS credentials have permissions for:
- `glue:*` (Glue Data Catalog operations)
- `s3:*` (S3 bucket operations)
- `textract:*` (Document text extraction)
- `comprehend:*` (Entity and topic extraction)

### Issue: "Table not found" errors

**Solution:** Verify tables were created:
```bash
aws glue get-tables --database-name ${GLUE_DATABASE} --region ${AWS_REGION}
```

### Issue: Textract/Comprehend errors

**Solution:** These services may not be available in all regions. Use `us-east-1`, `us-west-2`, or `eu-west-1`.

### Issue: Quality scores not appearing

**Solution:** Quality scores are computed from Glue Data Quality rules. In this demo, we use default scores from table parameters.

## Next Steps

1. **Add Glue Data Quality Rules**: Configure real quality rules for your tables
2. **Integrate with DataZone**: Add business glossaries and governance
3. **Add More Data**: Expand with your own datasets
4. **Configure Athena**: Set up Athena for query execution
5. **Deploy to Production**: Use CloudFormation or CDK for infrastructure as code

## Cost Estimate

For this demo deployment:
- Glue Data Catalog: ~$1/month (3 tables)
- S3 Storage: ~$0.10/month (< 1 GB)
- Textract: ~$0.01 per test (3 documents)
- Comprehend: ~$0.01 per test (entity extraction)

**Total: < $5/month for demo environment**

## Support

For issues or questions:
- GitHub Issues: https://github.com/gubaruch/mcp-semantic-layer/issues
- Documentation: See README.md and QUICKSTART.md
