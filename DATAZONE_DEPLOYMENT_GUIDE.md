# DataZone Integration Deployment Guide

Complete guide to deploy MCP Semantic Layer Extension with Amazon DataZone for business context and governance.

## Why DataZone?

Amazon DataZone provides:
- **Business Glossaries**: Define business terms and their meanings
- **Data Catalog**: Business-friendly asset discovery
- **Governance**: Subscription-based access control
- **Lineage**: Track data flow and transformations
- **Quality Metadata**: Store and track data quality scores

This is the **recommended approach** for production deployments.

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│              MCP Semantic Layer Server                       │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│         DataZoneEnhancedGlueHandler                          │
│  (Merges technical + business metadata)                     │
└─────────────────────────────────────────────────────────────┘
                              │
                ┌─────────────┴─────────────┐
                ▼                           ▼
┌───────────────────────┐     ┌───────────────────────┐
│   Amazon DataZone     │     │   AWS Glue Data       │
│                       │     │   Catalog             │
│ • Business Names      │     │ • Technical Metadata  │
│ • Glossary Terms      │     │ • Column Definitions  │
│ • Descriptions        │     │ • Storage Details     │
│ • Ownership           │     │ • Partitions          │
│ • Subscriptions       │     │                       │
│ • Quality Scores      │     │                       │
└───────────────────────┘     └───────────────────────┘
```

## Prerequisites

- AWS Account with admin access
- AWS CLI configured
- Python 3.9+
- Permissions for:
  - Amazon DataZone
  - AWS Glue Data Catalog
  - Amazon S3
  - Amazon Textract (optional)
  - Amazon Comprehend (optional)
  - Amazon Bedrock (for v0.2.0 AI features)

**Note:** For v0.2.0 AI-powered metadata generation, you need access to Amazon Bedrock with Claude 3 Sonnet model enabled in your region.

## Step 1: Create DataZone Domain

```bash
# Set variables
export AWS_REGION=us-east-1
export DOMAIN_NAME=semantic-layer-demo
export DOMAIN_DESCRIPTION="Demo domain for MCP Semantic Layer Extension"

# Create DataZone domain
aws datazone create-domain \
  --name ${DOMAIN_NAME} \
  --description "${DOMAIN_DESCRIPTION}" \
  --domain-execution-role arn:aws:iam::$(aws sts get-caller-identity --query Account --output text):role/AmazonDataZoneServiceRole \
  --region ${AWS_REGION}

# Get domain ID
export DATAZONE_DOMAIN_ID=$(aws datazone list-domains \
  --region ${AWS_REGION} \
  --query "items[?name=='${DOMAIN_NAME}'].id" \
  --output text)

echo "DataZone Domain ID: ${DATAZONE_DOMAIN_ID}"
```

## Step 2: Create DataZone Project

```bash
# Create project
export PROJECT_NAME=semantic-layer-project

aws datazone create-project \
  --domain-identifier ${DATAZONE_DOMAIN_ID} \
  --name ${PROJECT_NAME} \
  --description "Project for semantic layer demo" \
  --region ${AWS_REGION}

# Get project ID
export PROJECT_ID=$(aws datazone list-projects \
  --domain-identifier ${DATAZONE_DOMAIN_ID} \
  --region ${AWS_REGION} \
  --query "items[?name=='${PROJECT_NAME}'].id" \
  --output text)

echo "Project ID: ${PROJECT_ID}"
```

## Step 3: Create Business Glossary

```bash
# Create glossary
export GLOSSARY_NAME=business-glossary

aws datazone create-glossary \
  --domain-identifier ${DATAZONE_DOMAIN_ID} \
  --owning-project-identifier ${PROJECT_ID} \
  --name ${GLOSSARY_NAME} \
  --description "Business glossary for semantic layer" \
  --region ${AWS_REGION}

# Get glossary ID
export GLOSSARY_ID=$(aws datazone list-glossaries \
  --domain-identifier ${DATAZONE_DOMAIN_ID} \
  --owning-project-identifier ${PROJECT_ID} \
  --region ${AWS_REGION} \
  --query "items[?name=='${GLOSSARY_NAME}'].id" \
  --output text)

echo "Glossary ID: ${GLOSSARY_ID}"
```

## Step 4: Define Glossary Terms

```bash
# Create "Customer" term
aws datazone create-glossary-term \
  --domain-identifier ${DATAZONE_DOMAIN_ID} \
  --glossary-identifier ${GLOSSARY_ID} \
  --name "Customer" \
  --short-description "An individual or organization that purchases products or services" \
  --long-description "A customer is any person or entity that has entered into a business relationship with our company through purchase, subscription, or service agreement. Customers are tracked in our CRM system and assigned unique identifiers." \
  --status ENABLED \
  --region ${AWS_REGION}

# Create "Order" term
aws datazone create-glossary-term \
  --domain-identifier ${DATAZONE_DOMAIN_ID} \
  --glossary-identifier ${GLOSSARY_ID} \
  --name "Order" \
  --short-description "A request to purchase products or services" \
  --long-description "An order represents a customer's request to purchase one or more products or services. Orders include product details, quantities, pricing, and fulfillment status. Each order is linked to a customer and may contain multiple line items." \
  --status ENABLED \
  --region ${AWS_REGION}

# Create "Revenue" term
aws datazone create-glossary-term \
  --domain-identifier ${DATAZONE_DOMAIN_ID} \
  --glossary-identifier ${GLOSSARY_ID} \
  --name "Revenue" \
  --short-description "Income generated from business operations" \
  --long-description "Revenue is the total income generated from the sale of products or services. It is calculated as the sum of all completed order amounts within a given time period. Revenue is a key business metric tracked for financial reporting and analysis." \
  --status ENABLED \
  --region ${AWS_REGION}

# Create "Product" term
aws datazone create-glossary-term \
  --domain-identifier ${DATAZONE_DOMAIN_ID} \
  --glossary-identifier ${GLOSSARY_ID} \
  --name "Product" \
  --short-description "Goods or services offered for sale" \
  --long-description "A product is any item or service that our company offers for sale to customers. Products are categorized by type (hardware, software, service) and tracked with unique identifiers, pricing, and inventory levels." \
  --status ENABLED \
  --region ${AWS_REGION}

echo "Glossary terms created"
```

## Step 5: Create S3 Bucket and Upload Data

```bash
# Create bucket
export BUCKET_NAME=semantic-layer-datazone-$(date +%s)
aws s3 mb s3://${BUCKET_NAME} --region ${AWS_REGION}

# Create and upload sample data (same as before)
mkdir -p sample_data

# customers.csv
cat > sample_data/customers.csv << 'EOF'
customer_id,customer_name,email,country,signup_date,status
1,Acme Corp,contact@acme.com,USA,2023-01-15,active
2,TechStart Inc,info@techstart.com,Canada,2023-02-20,active
3,Global Solutions,hello@global.com,UK,2023-03-10,active
4,DataCo,support@dataco.com,Germany,2023-04-05,inactive
5,CloudVentures,team@cloudventures.com,USA,2023-05-12,active
EOF

# orders.csv
cat > sample_data/orders.csv << 'EOF'
order_id,customer_id,product_name,quantity,amount,order_date,status
1001,1,Widget Pro,5,2500.00,2023-06-01,completed
1002,2,Service Plan,1,999.00,2023-06-02,completed
1003,1,Widget Basic,10,1500.00,2023-06-05,completed
1004,3,Enterprise License,1,5000.00,2023-06-10,pending
1005,5,Widget Pro,3,1500.00,2023-06-15,completed
1006,2,Support Package,1,1200.00,2023-06-20,completed
EOF

# products.csv
cat > sample_data/products.csv << 'EOF'
product_id,product_name,category,price,stock_quantity,supplier
P001,Widget Pro,Hardware,500.00,150,Supplier A
P002,Widget Basic,Hardware,150.00,300,Supplier A
P003,Service Plan,Software,999.00,999,Internal
P004,Enterprise License,Software,5000.00,50,Internal
P005,Support Package,Service,1200.00,999,Internal
EOF

aws s3 cp sample_data/ s3://${BUCKET_NAME}/data/ --recursive

echo "Data uploaded to S3"
```

## Step 6: Create Glue Database and Tables

```bash
export GLUE_DATABASE=semantic_layer_demo

# Create database
aws glue create-database \
  --database-input "{
    \"Name\": \"${GLUE_DATABASE}\",
    \"Description\": \"Demo database for MCP Semantic Layer with DataZone\"
  }" \
  --region ${AWS_REGION}

# Create customers table
aws glue create-table \
  --database-name ${GLUE_DATABASE} \
  --table-input "{
    \"Name\": \"customers\",
    \"Description\": \"Customer master data\",
    \"StorageDescriptor\": {
      \"Columns\": [
        {\"Name\": \"customer_id\", \"Type\": \"int\"},
        {\"Name\": \"customer_name\", \"Type\": \"string\"},
        {\"Name\": \"email\", \"Type\": \"string\"},
        {\"Name\": \"country\", \"Type\": \"string\"},
        {\"Name\": \"signup_date\", \"Type\": \"date\"},
        {\"Name\": \"status\", \"Type\": \"string\"}
      ],
      \"Location\": \"s3://${BUCKET_NAME}/data/customers.csv\",
      \"InputFormat\": \"org.apache.hadoop.mapred.TextInputFormat\",
      \"OutputFormat\": \"org.apache.hadoop.hive.ql.io.HiveIgnoreKeyTextOutputFormat\",
      \"SerdeInfo\": {
        \"SerializationLibrary\": \"org.apache.hadoop.hive.serde2.lazy.LazySimpleSerDe\",
        \"Parameters\": {\"field.delim\": \",\", \"skip.header.line.count\": \"1\"}
      }
    }
  }" \
  --region ${AWS_REGION}

# Create orders and products tables (similar to above)
# ... (abbreviated for brevity)

echo "Glue tables created"
```

## Step 7: Add Glue Data Source to DataZone

```bash
# Create data source
aws datazone create-data-source \
  --domain-identifier ${DATAZONE_DOMAIN_ID} \
  --project-identifier ${PROJECT_ID} \
  --name "Glue Data Catalog" \
  --type GLUE \
  --configuration "{
    \"glueRunConfiguration\": {
      \"dataAccessRole\": \"arn:aws:iam::$(aws sts get-caller-identity --query Account --output text):role/AmazonDataZoneGlueAccess\",
      \"relationalFilterConfigurations\": [{
        \"databaseName\": \"${GLUE_DATABASE}\"
      }]
    }
  }" \
  --enable-setting ENABLED \
  --region ${AWS_REGION}

# Get data source ID
export DATA_SOURCE_ID=$(aws datazone list-data-sources \
  --domain-identifier ${DATAZONE_DOMAIN_ID} \
  --project-identifier ${PROJECT_ID} \
  --region ${AWS_REGION} \
  --query "items[?name=='Glue Data Catalog'].id" \
  --output text)

# Run data source
aws datazone start-data-source-run \
  --domain-identifier ${DATAZONE_DOMAIN_ID} \
  --data-source-identifier ${DATA_SOURCE_ID} \
  --region ${AWS_REGION}

echo "Data source run started - wait for completion"
```

## Step 8: Publish Assets to DataZone Catalog

```bash
# Wait for data source run to complete (check status)
aws datazone get-data-source-run \
  --domain-identifier ${DATAZONE_DOMAIN_ID} \
  --data-source-identifier ${DATA_SOURCE_ID} \
  --identifier <run-id> \
  --region ${AWS_REGION}

# Once complete, assets will be available in DataZone
# You can now enrich them with business metadata through the DataZone portal
```

## Step 9: Enrich Assets with Business Metadata (DataZone Portal)

1. Go to DataZone console: https://console.aws.amazon.com/datazone
2. Select your domain
3. Navigate to "Data catalog"
4. For each asset (customers, orders, products):
   - Click on the asset
   - Click "Edit"
   - Add business name (e.g., "Customer Master Data")
   - Add business description
   - Tag with glossary terms (Customer, Order, Revenue, Product)
   - Set data owner
   - Add quality score metadata
   - Save changes

## Step 10: Configure Semantic Layer

```bash
# Create .env file with DataZone configuration
cat > .env << EOF
# AWS Configuration
AWS_REGION=${AWS_REGION}
GLUE_CATALOG_ID=$(aws sts get-caller-identity --query Account --output text)
S3_BUCKET=${BUCKET_NAME}

# DataZone Configuration
DATAZONE_DOMAIN_ID=${DATAZONE_DOMAIN_ID}

# Semantic Layer Configuration
TRUST_THRESHOLD=0.85
ENABLE_VECTOR_SEARCH=false
LOG_LEVEL=INFO
EOF

echo "Configuration complete"
```

## Step 11: Test with DataZone Integration

```bash
# Test discovery with business terms
python << 'PYTHON_EOF'
import os
from semantic_layer.models.config import SemanticLayerConfig
from semantic_layer.aws.datazone_handler import DataZoneEnhancedGlueHandler
from semantic_layer.core.discovery import AssetDiscoveryEngine
from semantic_layer.core.quality import QualityAssessmentFramework

# Load config
config = SemanticLayerConfig.from_env()

# Initialize DataZone-enhanced handler
handler = DataZoneEnhancedGlueHandler(
    catalog_id=config.glue_catalog_id,
    region=config.aws_region,
    datazone_domain_id=config.datazone_domain_id
)

print("=" * 60)
print("TEST: Discovery with DataZone Business Context")
print("=" * 60)

# Search by glossary terms
assets = handler.search_assets(
    search_query="customer revenue",
    glossary_terms=["Customer", "Revenue"],
    max_results=10
)

print(f"\nFound {len(assets)} assets:")
for asset in assets:
    print(f"\n  Asset: {asset.name}")
    print(f"  Business Description: {asset.description}")
    print(f"  Glossary Terms: {', '.join(asset.glossary_terms)}")
    print(f"  Owner: {asset.owner}")

PYTHON_EOF
```

## Step 12: Test Business Glossary Retrieval

```bash
python << 'PYTHON_EOF'
import os
from semantic_layer.models.config import SemanticLayerConfig
from semantic_layer.aws.datazone_handler import DataZoneBusinessContextHandler

# Load config
config = SemanticLayerConfig.from_env()

# Initialize DataZone handler
dz_handler = DataZoneBusinessContextHandler(
    domain_id=config.datazone_domain_id,
    region=config.aws_region
)

print("=" * 60)
print("TEST: Business Glossary Retrieval")
print("=" * 60)

# Get business context for customers table
context = dz_handler.get_business_glossary("semantic_layer_demo.customers")

if context:
    print(f"\nAsset: {context.get('business_name')}")
    print(f"Description: {context.get('business_description')}")
    print(f"Owner: {context.get('owner')}")
    
    print(f"\nGlossary Terms:")
    for term in context.get('glossary_terms', []):
        print(f"  - {term['term']}: {term['definition']}")

PYTHON_EOF
```

## Step 13: Test Subscription Access Control

```bash
python << 'PYTHON_EOF'
import os
from semantic_layer.models.config import SemanticLayerConfig
from semantic_layer.aws.datazone_handler import DataZoneBusinessContextHandler

# Load config
config = SemanticLayerConfig.from_env()

# Initialize DataZone handler
dz_handler = DataZoneBusinessContextHandler(
    domain_id=config.datazone_domain_id,
    region=config.aws_region
)

print("=" * 60)
print("TEST: Subscription Access Control")
print("=" * 60)

# Check subscription access
access = dz_handler.check_subscription_access(
    asset_id="semantic_layer_demo.customers",
    user_id="current-user"
)

print(f"\nAccess Allowed: {access.get('has_access')}")
if access.get('has_access'):
    print(f"Subscription ID: {access.get('subscription_id')}")
    print(f"Granted Date: {access.get('granted_date')}")
else:
    print(f"Reason: {access.get('reason')}")
    print(f"Corrective Action: {access.get('corrective_action')}")

PYTHON_EOF
```

## Benefits of DataZone Integration

### 1. Business-First Discovery
- AI agents search using business terms defined in glossary
- Technical names hidden from business users
- Consistent terminology across organization

### 2. Governance Built-In
- Subscription-based access control
- Audit trail of data access
- Data ownership tracking

### 3. Quality Metadata
- Store quality scores in DataZone
- Track quality over time
- Link quality to business impact

### 4. Lineage Tracking
- Understand data flow
- Impact analysis for changes
- Compliance documentation

### 5. Collaboration
- Business users define glossaries
- Data stewards approve terms
- Domain experts validate context

## Comparison: Glue-Only vs DataZone-Enhanced

| Feature | Glue-Only | DataZone-Enhanced |
|---------|-----------|-------------------|
| Technical Metadata | ✅ Yes | ✅ Yes |
| Business Names | ❌ No | ✅ Yes |
| Business Descriptions | ⚠️ Limited | ✅ Rich |
| Glossary Terms | ⚠️ Tags only | ✅ Full definitions |
| Access Control | ⚠️ IAM only | ✅ Subscriptions |
| Lineage | ❌ No | ✅ Yes |
| Quality Tracking | ⚠️ Basic | ✅ Advanced |
| Collaboration | ❌ No | ✅ Yes |

## Production Recommendations

1. **Use DataZone for Production**: Essential for enterprise governance
2. **Define Glossaries First**: Business context before technical implementation
3. **Implement Subscriptions**: Control access through DataZone
4. **Track Quality**: Store scores in DataZone metadata
5. **Enable Lineage**: Document data flow for compliance

## Cleanup

```bash
# Delete DataZone resources (through console - no CLI support yet)
# Delete Glue tables
aws glue delete-table --database-name ${GLUE_DATABASE} --name customers --region ${AWS_REGION}
aws glue delete-table --database-name ${GLUE_DATABASE} --name orders --region ${AWS_REGION}
aws glue delete-table --database-name ${GLUE_DATABASE} --name products --region ${AWS_REGION}

# Delete Glue database
aws glue delete-database --name ${GLUE_DATABASE} --region ${AWS_REGION}

# Delete S3 bucket
aws s3 rb s3://${BUCKET_NAME} --force

# Remove local files
rm -rf sample_data .env
```

## Next Steps

1. **Expand Glossary**: Add more business terms
2. **Define Relationships**: Document entity relationships in DataZone
3. **Set Up Workflows**: Approval processes for data access
4. **Integrate with Athena**: Query execution with governance
5. **Add More Data Sources**: Expand beyond Glue

## Cost Estimate

- DataZone: ~$10/month (domain + project)
- Glue Data Catalog: ~$1/month (3 tables)
- S3 Storage: ~$0.10/month
- API Calls: ~$5/month (moderate usage)

**Total: ~$16/month for DataZone-enabled demo**

## Support

For DataZone-specific questions:
- DataZone Documentation: https://docs.aws.amazon.com/datazone/
- DataZone Workshop: https://catalog.workshops.aws/datazone
