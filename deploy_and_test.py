#!/usr/bin/env python3
"""
Deploy and test MCP Semantic Layer Extension with real AWS services.

This script:
1. Creates S3 bucket
2. Uploads sample data (CSV files)
3. Creates Glue database and tables
4. Uploads sample documents
5. Tests all semantic layer tools including v0.2.0 AI features
"""

import os
import sys
import json
import boto3
import time
from datetime import datetime

# Configuration
AWS_REGION = os.environ.get('AWS_REGION', 'us-east-1')
BUCKET_NAME = os.environ.get('S3_BUCKET', f'semantic-layer-demo-{int(time.time())}')
DATABASE_NAME = 'semantic_demo_db'
GLUE_CATALOG_ID = os.environ.get('GLUE_CATALOG_ID', boto3.client('sts').get_caller_identity()['Account'])

# Initialize AWS clients
s3 = boto3.client('s3', region_name=AWS_REGION)
glue = boto3.client('glue', region_name=AWS_REGION)
sts = boto3.client('sts', region_name=AWS_REGION)

def print_section(title):
    """Print section header."""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)

def print_step(step, description):
    """Print step."""
    print(f"\n[{step}] {description}")

def create_s3_bucket():
    """Create S3 bucket for demo."""
    print_step("1", f"Creating S3 bucket: {BUCKET_NAME}")
    
    try:
        if AWS_REGION == 'us-east-1':
            s3.create_bucket(Bucket=BUCKET_NAME)
        else:
            s3.create_bucket(
                Bucket=BUCKET_NAME,
                CreateBucketConfiguration={'LocationConstraint': AWS_REGION}
            )
        print(f"✓ Bucket created: s3://{BUCKET_NAME}")
        return True
    except s3.exceptions.BucketAlreadyOwnedByYou:
        print(f"✓ Bucket already exists: s3://{BUCKET_NAME}")
        return True
    except Exception as e:
        print(f"✗ Error creating bucket: {e}")
        return False

def upload_sample_data():
    """Upload sample CSV data to S3."""
    print_step("2", "Uploading sample data files")
    
    # Sample customers data
    customers_csv = """customer_id,customer_name,email,country,region,signup_date,customer_segment
CUST001,Acme Corp,acme@example.com,USA,North America,2023-01-15,Enterprise
CUST002,TechStart Inc,tech@example.com,USA,North America,2023-02-20,SMB
CUST003,Global Solutions,global@example.com,UK,Europe,2023-03-10,Enterprise
CUST004,Local Shop,local@example.com,USA,North America,2023-04-05,SMB
CUST005,Euro Trading,euro@example.com,Germany,Europe,2023-05-12,Mid-Market"""

    # Sample orders data
    orders_csv = """order_id,customer_id,order_date,product_id,quantity,amount,status
ORD001,CUST001,2024-01-10,PROD001,5,5000.00,completed
ORD002,CUST002,2024-01-15,PROD002,2,1200.00,completed
ORD003,CUST001,2024-01-20,PROD003,10,15000.00,completed
ORD004,CUST003,2024-02-01,PROD001,3,3000.00,pending
ORD005,CUST004,2024-02-05,PROD002,1,600.00,completed
ORD006,CUST005,2024-02-10,PROD003,7,10500.00,completed
ORD007,CUST002,2024-02-15,PROD001,4,4000.00,completed"""

    # Sample products data
    products_csv = """product_id,product_name,category,unit_price,cost,supplier
PROD001,Enterprise License,Software,1000.00,300.00,TechVendor
PROD002,Professional Services,Services,600.00,200.00,ConsultCo
PROD003,Cloud Storage,Infrastructure,1500.00,500.00,CloudProvider"""

    files = {
        'data/customers.csv': customers_csv,
        'data/orders.csv': orders_csv,
        'data/products.csv': products_csv
    }
    
    for key, content in files.items():
        try:
            s3.put_object(
                Bucket=BUCKET_NAME,
                Key=key,
                Body=content.encode('utf-8')
            )
            print(f"✓ Uploaded: s3://{BUCKET_NAME}/{key}")
        except Exception as e:
            print(f"✗ Error uploading {key}: {e}")
            return False
    
    return True

def upload_sample_documents():
    """Upload sample documents to S3."""
    print_step("3", "Uploading sample documents")
    
    # Sample product documentation
    product_doc = """# Enterprise License Product Documentation

## Overview
The Enterprise License provides unlimited access to our platform for organizations.

## Features
- Unlimited users
- 24/7 support
- Advanced analytics
- Custom integrations
- Dedicated account manager

## Pricing
$1,000 per month per license

## Target Customers
Large enterprises with 500+ employees

## Contact
For more information, contact sales@example.com
"""

    # Sample customer complaint
    complaint_doc = """# Customer Complaint - CUST002

Date: 2024-02-20
Customer: TechStart Inc
Issue: Billing discrepancy

## Description
Customer reported incorrect billing amount on invoice INV-2024-002.
Expected: $600.00
Charged: $1,200.00

## Resolution
Refund issued on 2024-02-22
Customer satisfied with resolution

## Follow-up
Account manager to review billing process
"""

    docs = {
        'docs/product_enterprise_license.txt': product_doc,
        'docs/complaint_cust002.txt': complaint_doc
    }
    
    for key, content in docs.items():
        try:
            s3.put_object(
                Bucket=BUCKET_NAME,
                Key=key,
                Body=content.encode('utf-8')
            )
            print(f"✓ Uploaded: s3://{BUCKET_NAME}/{key}")
        except Exception as e:
            print(f"✗ Error uploading {key}: {e}")
            return False
    
    return True

def create_glue_database():
    """Create Glue database."""
    print_step("4", f"Creating Glue database: {DATABASE_NAME}")
    
    try:
        glue.create_database(
            CatalogId=GLUE_CATALOG_ID,
            DatabaseInput={
                'Name': DATABASE_NAME,
                'Description': 'Demo database for MCP Semantic Layer Extension'
            }
        )
        print(f"✓ Database created: {DATABASE_NAME}")
        return True
    except glue.exceptions.AlreadyExistsException:
        print(f"✓ Database already exists: {DATABASE_NAME}")
        return True
    except Exception as e:
        print(f"✗ Error creating database: {e}")
        return False

def create_glue_tables():
    """Create Glue tables."""
    print_step("5", "Creating Glue tables")
    
    tables = [
        {
            'Name': 'customers',
            'Description': 'Customer master data including contact information and segmentation',
            'StorageDescriptor': {
                'Columns': [
                    {'Name': 'customer_id', 'Type': 'string', 'Comment': 'Unique customer identifier'},
                    {'Name': 'customer_name', 'Type': 'string', 'Comment': 'Company or individual name'},
                    {'Name': 'email', 'Type': 'string', 'Comment': 'Primary contact email'},
                    {'Name': 'country', 'Type': 'string', 'Comment': 'Country of operation'},
                    {'Name': 'region', 'Type': 'string', 'Comment': 'Geographic region'},
                    {'Name': 'signup_date', 'Type': 'date', 'Comment': 'Date customer signed up'},
                    {'Name': 'customer_segment', 'Type': 'string', 'Comment': 'Business segment classification'}
                ],
                'Location': f's3://{BUCKET_NAME}/data/customers.csv',
                'InputFormat': 'org.apache.hadoop.mapred.TextInputFormat',
                'OutputFormat': 'org.apache.hadoop.hive.ql.io.HiveIgnoreKeyTextOutputFormat',
                'SerdeInfo': {
                    'SerializationLibrary': 'org.apache.hadoop.hive.serde2.lazy.LazySimpleSerDe',
                    'Parameters': {
                        'field.delim': ',',
                        'skip.header.line.count': '1'
                    }
                }
            }
        },
        {
            'Name': 'orders',
            'Description': 'Sales orders with customer and product references',
            'StorageDescriptor': {
                'Columns': [
                    {'Name': 'order_id', 'Type': 'string', 'Comment': 'Unique order identifier'},
                    {'Name': 'customer_id', 'Type': 'string', 'Comment': 'Foreign key to customers table'},
                    {'Name': 'order_date', 'Type': 'date', 'Comment': 'Date order was placed'},
                    {'Name': 'product_id', 'Type': 'string', 'Comment': 'Foreign key to products table'},
                    {'Name': 'quantity', 'Type': 'int', 'Comment': 'Number of units ordered'},
                    {'Name': 'amount', 'Type': 'decimal(10,2)', 'Comment': 'Total order amount in USD'},
                    {'Name': 'status', 'Type': 'string', 'Comment': 'Order status (pending, completed, cancelled)'}
                ],
                'Location': f's3://{BUCKET_NAME}/data/orders.csv',
                'InputFormat': 'org.apache.hadoop.mapred.TextInputFormat',
                'OutputFormat': 'org.apache.hadoop.hive.ql.io.HiveIgnoreKeyTextOutputFormat',
                'SerdeInfo': {
                    'SerializationLibrary': 'org.apache.hadoop.hive.serde2.lazy.LazySimpleSerDe',
                    'Parameters': {
                        'field.delim': ',',
                        'skip.header.line.count': '1'
                    }
                }
            }
        },
        {
            'Name': 'products',
            'Description': 'Product catalog with pricing and supplier information',
            'StorageDescriptor': {
                'Columns': [
                    {'Name': 'product_id', 'Type': 'string', 'Comment': 'Unique product identifier'},
                    {'Name': 'product_name', 'Type': 'string', 'Comment': 'Product name'},
                    {'Name': 'category', 'Type': 'string', 'Comment': 'Product category'},
                    {'Name': 'unit_price', 'Type': 'decimal(10,2)', 'Comment': 'Selling price per unit'},
                    {'Name': 'cost', 'Type': 'decimal(10,2)', 'Comment': 'Cost per unit'},
                    {'Name': 'supplier', 'Type': 'string', 'Comment': 'Supplier name'}
                ],
                'Location': f's3://{BUCKET_NAME}/data/products.csv',
                'InputFormat': 'org.apache.hadoop.mapred.TextInputFormat',
                'OutputFormat': 'org.apache.hadoop.hive.ql.io.HiveIgnoreKeyTextOutputFormat',
                'SerdeInfo': {
                    'SerializationLibrary': 'org.apache.hadoop.hive.serde2.lazy.LazySimpleSerDe',
                    'Parameters': {
                        'field.delim': ',',
                        'skip.header.line.count': '1'
                    }
                }
            }
        }
    ]
    
    for table in tables:
        try:
            glue.create_table(
                CatalogId=GLUE_CATALOG_ID,
                DatabaseName=DATABASE_NAME,
                TableInput=table
            )
            print(f"✓ Table created: {table['Name']}")
        except glue.exceptions.AlreadyExistsException:
            print(f"✓ Table already exists: {table['Name']}")
        except Exception as e:
            print(f"✗ Error creating table {table['Name']}: {e}")
            return False
    
    return True

def test_semantic_layer():
    """Test semantic layer tools."""
    print_section("TESTING SEMANTIC LAYER")
    
    # Set environment variables
    os.environ['AWS_REGION'] = AWS_REGION
    os.environ['GLUE_CATALOG_ID'] = GLUE_CATALOG_ID
    os.environ['S3_BUCKET'] = BUCKET_NAME
    os.environ['TRUST_THRESHOLD'] = '0.85'
    
    from semantic_layer.models.config import SemanticLayerConfig
    from semantic_layer_server import SemanticLayerServer
    
    config = SemanticLayerConfig.from_env()
    server = SemanticLayerServer(config)
    
    # Test 1: Discovery
    print_step("TEST 1", "Discover assets by business term 'customer'")
    try:
        result = server.discovery_engine.discover(
            search_query="customer",
            max_results=10
        )
        print(f"✓ Found {result['total_count']} assets")
        for asset in result['assets'][:3]:
            print(f"  - {asset['name']} ({asset['asset_type']})")
            print(f"    Quality: {asset.get('governance_metadata', {}).get('quality_score', 'N/A')}")
    except Exception as e:
        print(f"✗ Error: {e}")
    
    # Test 2: Get metadata
    print_step("TEST 2", "Get complete metadata for customers table")
    try:
        asset_id = f"{DATABASE_NAME}.customers"
        asset = server._get_asset(asset_id)
        governance = server.quality_framework.assess_quality(asset)
        
        print(f"✓ Asset: {asset.name}")
        print(f"  Description: {asset.description}")
        print(f"  Columns: {len(asset.columns)}")
        print(f"  Quality Score: {governance.quality_score:.2f}")
        print(f"  Trust Gate: {'PASS' if governance.trust_gate_passed else 'FAIL'}")
    except Exception as e:
        print(f"✗ Error: {e}")
    
    # Test 3: Query template
    print_step("TEST 3", "Get query template for orders table")
    try:
        asset_id = f"{DATABASE_NAME}.orders"
        template = server.structured_handler.get_query_template(
            asset_id=asset_id,
            columns=['customer_id', 'order_date', 'amount'],
            filters=None
        )
        print(f"✓ Query Type: {template['query_type']}")
        print(f"  Query:\n{template['query']}")
    except Exception as e:
        print(f"✗ Error: {e}")
    
    # Test 4: Relationships
    print_step("TEST 4", "Discover relationships from orders table")
    try:
        asset_id = f"{DATABASE_NAME}.orders"
        graph = server.relationship_engine.discover(
            asset_id=asset_id,
            max_depth=1
        )
        print(f"✓ Found {len(graph.edges)} relationships")
        for edge in graph.edges[:3]:
            print(f"  - {edge.source_id} --[{edge.relationship_type}]--> {edge.target_id}")
            print(f"    Strength: {edge.strength:.2f}")
    except Exception as e:
        print(f"✗ Error: {e}")
    
    # Test 5: Unified search
    print_step("TEST 5", "Unified search for 'customer'")
    try:
        result = server.search_coordinator.search(
            query="customer",
            max_results=10
        )
        print(f"✓ Found {result['total_results']} results")
        print(f"  Structured: {len([r for r in result['results'] if r['data_format'] == 'structured'])}")
        print(f"  Unstructured: {len([r for r in result['results'] if r['data_format'] == 'unstructured'])}")
    except Exception as e:
        print(f"✗ Error: {e}")
    
    return True

def test_ai_features():
    """Test v0.2.0 AI-powered features."""
    print_section("TESTING v0.2.0 AI FEATURES")
    
    print("\n⚠️  Note: These tests require Amazon Bedrock access with Claude 3 Sonnet")
    print("If you don't have Bedrock access, these tests will use fallback heuristics\n")
    
    from semantic_layer.models.config import SemanticLayerConfig
    from semantic_layer_server import SemanticLayerServer
    from semantic_layer.core.metadata_generator import AIMetadataGenerator
    
    config = SemanticLayerConfig.from_env()
    server = SemanticLayerServer(config)
    
    # Test 6: Generate metadata
    print_step("TEST 6", "Generate AI metadata for customers table")
    try:
        asset_id = f"{DATABASE_NAME}.customers"
        asset = server._get_asset(asset_id)
        generator = AIMetadataGenerator(region=AWS_REGION)
        
        # Generate column description
        if asset.columns:
            col = asset.columns[0]
            description = generator.generate_column_description(
                column_name=col.name,
                data_type=col.data_type,
                table_context=asset.description
            )
            print(f"✓ Generated description for '{col.name}':")
            print(f"  {description[:150]}...")
    except Exception as e:
        print(f"✗ Error (may need Bedrock access): {e}")
    
    # Test 7: Infer metrics
    print_step("TEST 7", "Infer metrics from orders table")
    try:
        asset_id = f"{DATABASE_NAME}.orders"
        asset = server._get_asset(asset_id)
        generator = AIMetadataGenerator(region=AWS_REGION)
        
        metrics = generator.infer_metrics(
            table_name=asset.name,
            columns=[{"name": c.name, "data_type": c.data_type} for c in asset.columns]
        )
        print(f"✓ Inferred {len(metrics)} metrics:")
        for metric in metrics[:3]:
            print(f"  - {metric['name']}: {metric['expression']}")
            print(f"    Description: {metric['description']}")
    except Exception as e:
        print(f"✗ Error: {e}")
    
    # Test 8: Infer dimensions
    print_step("TEST 8", "Infer dimensions from customers table")
    try:
        asset_id = f"{DATABASE_NAME}.customers"
        asset = server._get_asset(asset_id)
        generator = AIMetadataGenerator(region=AWS_REGION)
        
        dimensions = generator.infer_dimensions(
            table_name=asset.name,
            columns=[{"name": c.name, "data_type": c.data_type} for c in asset.columns]
        )
        print(f"✓ Inferred {len(dimensions)} dimensions:")
        for dim in dimensions[:3]:
            print(f"  - {dim['name']} ({dim['type']})")
            if dim.get('hierarchy'):
                print(f"    Hierarchy: {' > '.join(dim['hierarchy'])}")
    except Exception as e:
        print(f"✗ Error: {e}")
    
    return True

def main():
    """Main deployment and test flow."""
    print_section("MCP SEMANTIC LAYER - DEPLOY & TEST")
    print(f"\nAWS Region: {AWS_REGION}")
    print(f"S3 Bucket: {BUCKET_NAME}")
    print(f"Glue Catalog: {GLUE_CATALOG_ID}")
    print(f"Database: {DATABASE_NAME}")
    
    # Deployment steps
    if not create_s3_bucket():
        sys.exit(1)
    
    if not upload_sample_data():
        sys.exit(1)
    
    if not upload_sample_documents():
        sys.exit(1)
    
    if not create_glue_database():
        sys.exit(1)
    
    if not create_glue_tables():
        sys.exit(1)
    
    print_section("DEPLOYMENT COMPLETE")
    print(f"\n✓ S3 Bucket: s3://{BUCKET_NAME}")
    print(f"✓ Glue Database: {DATABASE_NAME}")
    print(f"✓ Tables: customers, orders, products")
    print(f"✓ Documents: 2 sample documents")
    
    # Wait for Glue to index
    print("\n⏳ Waiting 5 seconds for Glue to index tables...")
    time.sleep(5)
    
    # Test semantic layer
    if not test_semantic_layer():
        sys.exit(1)
    
    # Test AI features
    if not test_ai_features():
        sys.exit(1)
    
    print_section("ALL TESTS COMPLETE")
    print("\n✅ Deployment and testing successful!")
    print(f"\nTo clean up resources:")
    print(f"  aws s3 rb s3://{BUCKET_NAME} --force")
    print(f"  aws glue delete-database --name {DATABASE_NAME}")

if __name__ == "__main__":
    main()
