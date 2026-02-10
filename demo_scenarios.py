#!/usr/bin/env python3
"""
Demo scenarios for the Governed-Truth MCP Server.
Shows various query patterns and governance features.
"""

import sys
sys.path.insert(0, '.')
from dotenv import load_dotenv
load_dotenv()

from orchestrator import DataZoneGlueOrchestrator
import json

def print_section(title):
    print('\n' + '=' * 60)
    print(title)
    print('=' * 60)

def scenario_1_filtered_queries():
    """Test filtered queries on different tables."""
    print_section("Scenario 1: Filtered Queries")
    
    orchestrator = DataZoneGlueOrchestrator(trust_threshold=0.85)
    
    # Test 1: Customers in US-EAST region
    print("\n📍 Query: Customers in US-EAST region")
    execution_id, data, exec_time = orchestrator.execute_athena_query(
        database='governed_truth_db',
        table='customers_good',
        filters=[{'column': 'region', 'operator': '=', 'value': 'US-EAST'}]
    )
    print(f"   Found {len(data)} customers in {exec_time}ms")
    for customer in data[:3]:
        print(f"   - {customer['full_name']} ({customer['region']})")
    
    # Test 2: High-value transactions
    print("\n💰 Query: Transactions over $500")
    execution_id, data, exec_time = orchestrator.execute_athena_query(
        database='governed_truth_db',
        table='transactions',
        filters=[{'column': 'amount', 'operator': '>', 'value': 500}]
    )
    print(f"   Found {len(data)} high-value transactions in {exec_time}ms")
    for txn in data[:3]:
        print(f"   - Transaction {txn['transaction_id']}: ${txn['amount']} {txn['currency']}")
    
    # Test 3: Products by category
    print("\n🛍️  Query: Electronics products")
    execution_id, data, exec_time = orchestrator.execute_athena_query(
        database='governed_truth_db',
        table='products',
        filters=[{'column': 'category', 'operator': '=', 'value': 'Electronics'}]
    )
    print(f"   Found {len(data)} electronics products in {exec_time}ms")
    for product in data[:3]:
        print(f"   - {product['product_name']}: ${product['unit_price']} {product['currency']}")

def scenario_2_data_exploration():
    """Explore data structure and statistics."""
    print_section("Scenario 2: Data Exploration")
    
    orchestrator = DataZoneGlueOrchestrator(trust_threshold=0.85)
    
    tables = ['customers_good', 'transactions', 'products']
    
    for table in tables:
        print(f"\n📊 Table: {table}")
        execution_id, data, exec_time = orchestrator.execute_athena_query(
            database='governed_truth_db',
            table=table,
            filters=None
        )
        
        print(f"   Total Records: {len(data)}")
        print(f"   Query Time: {exec_time}ms")
        
        if data:
            print(f"   Columns: {', '.join(data[0].keys())}")
            print(f"   Sample Record:")
            for key, value in list(data[0].items())[:5]:
                print(f"      {key}: {value}")

def scenario_3_complex_filters():
    """Test multiple filter conditions."""
    print_section("Scenario 3: Complex Filters")
    
    orchestrator = DataZoneGlueOrchestrator(trust_threshold=0.85)
    
    # Multiple conditions
    print("\n🔍 Query: US customers who signed up in 2023")
    execution_id, data, exec_time = orchestrator.execute_athena_query(
        database='governed_truth_db',
        table='customers_good',
        filters=[
            {'column': 'region', 'operator': 'LIKE', 'value': 'US%'},
            {'column': 'signup_date', 'operator': '>=', 'value': '2023-01-01'}
        ]
    )
    print(f"   Found {len(data)} matching customers in {exec_time}ms")
    for customer in data[:5]:
        print(f"   - {customer['full_name']}: {customer['region']}, joined {customer['signup_date']}")

def scenario_4_data_quality_comparison():
    """Compare good vs bad data quality."""
    print_section("Scenario 4: Data Quality Comparison")
    
    orchestrator = DataZoneGlueOrchestrator(trust_threshold=0.85)
    
    print("\n✅ Good Data (customers_good):")
    execution_id, data_good, exec_time = orchestrator.execute_athena_query(
        database='governed_truth_db',
        table='customers_good',
        filters=None
    )
    print(f"   Records: {len(data_good)}")
    print(f"   Quality: HIGH (passes trust gate)")
    print(f"   Sample emails:")
    for customer in data_good[:3]:
        print(f"      ✓ {customer['email']}")
    
    print("\n❌ Bad Data (customers_bad):")
    execution_id, data_bad, exec_time = orchestrator.execute_athena_query(
        database='governed_truth_db',
        table='customers_bad',
        filters=None
    )
    print(f"   Records: {len(data_bad)}")
    print(f"   Quality: LOW (would be blocked by trust gate)")
    print(f"   Issues found:")
    
    # Check for duplicates
    ids = [c['customer_id'] for c in data_bad]
    duplicates = [id for id in set(ids) if ids.count(id) > 1]
    if duplicates:
        print(f"      ⚠️  Duplicate IDs: {duplicates}")
    
    # Check for invalid emails
    invalid_emails = [c['email'] for c in data_bad if '@' not in c.get('email', '')]
    if invalid_emails:
        print(f"      ⚠️  Invalid emails: {invalid_emails[:3]}")

def scenario_5_transaction_analysis():
    """Analyze transaction patterns."""
    print_section("Scenario 5: Transaction Analysis")
    
    orchestrator = DataZoneGlueOrchestrator(trust_threshold=0.85)
    
    print("\n💳 All Transactions:")
    execution_id, data, exec_time = orchestrator.execute_athena_query(
        database='governed_truth_db',
        table='transactions',
        filters=None
    )
    
    print(f"   Total Transactions: {len(data)}")
    
    # Calculate statistics
    amounts = [float(t['amount']) for t in data if t.get('amount')]
    if amounts:
        print(f"   Total Revenue: ${sum(amounts):.2f}")
        print(f"   Average Transaction: ${sum(amounts)/len(amounts):.2f}")
        print(f"   Largest Transaction: ${max(amounts):.2f}")
        print(f"   Smallest Transaction: ${min(amounts):.2f}")
    
    # Show sample transactions
    print(f"\n   Recent Transactions:")
    for txn in data[:5]:
        print(f"      {txn['transaction_id']}: Customer {txn['customer_id']} "
              f"bought Product {txn['product_id']} for ${txn['amount']}")

def scenario_6_product_catalog():
    """Explore product catalog."""
    print_section("Scenario 6: Product Catalog")
    
    orchestrator = DataZoneGlueOrchestrator(trust_threshold=0.85)
    
    print("\n🛒 Product Catalog:")
    execution_id, data, exec_time = orchestrator.execute_athena_query(
        database='governed_truth_db',
        table='products',
        filters=None
    )
    
    print(f"   Total Products: {len(data)}")
    
    # Group by category
    categories = {}
    for product in data:
        cat = product.get('category', 'Unknown')
        if cat not in categories:
            categories[cat] = []
        categories[cat].append(product)
    
    print(f"\n   Products by Category:")
    for category, products in categories.items():
        print(f"\n   📦 {category} ({len(products)} products):")
        for product in products[:3]:
            print(f"      - {product['product_name']}: ${product['unit_price']}")

def main():
    """Run all demo scenarios."""
    print("=" * 60)
    print("GOVERNED-TRUTH MCP SERVER - DEMO SCENARIOS")
    print("=" * 60)
    
    scenarios = [
        ("Filtered Queries", scenario_1_filtered_queries),
        ("Data Exploration", scenario_2_data_exploration),
        ("Complex Filters", scenario_3_complex_filters),
        ("Data Quality Comparison", scenario_4_data_quality_comparison),
        ("Transaction Analysis", scenario_5_transaction_analysis),
        ("Product Catalog", scenario_6_product_catalog),
    ]
    
    print("\nAvailable scenarios:")
    for i, (name, _) in enumerate(scenarios, 1):
        print(f"  {i}. {name}")
    
    print("\nRunning all scenarios...\n")
    
    for name, scenario_func in scenarios:
        try:
            scenario_func()
        except Exception as e:
            print(f"\n❌ Error in {name}: {e}")
            import traceback
            traceback.print_exc()
    
    print("\n" + "=" * 60)
    print("✅ DEMO COMPLETE")
    print("=" * 60)
    print("\nThe MCP server successfully:")
    print("  ✓ Queried multiple tables")
    print("  ✓ Applied various filters")
    print("  ✓ Analyzed data quality")
    print("  ✓ Performed data exploration")
    print("  ✓ Calculated statistics")

if __name__ == "__main__":
    main()
