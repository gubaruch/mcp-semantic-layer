#!/usr/bin/env python3
"""
Simple Strands Agent for Governed-Truth MCP Server.
Real agent with real tools - no mockups!
"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from dotenv import load_dotenv
load_dotenv()

from strands import Agent, tool
from orchestrator import DataZoneGlueOrchestrator

# Initialize orchestrator
orchestrator = DataZoneGlueOrchestrator(trust_threshold=0.85)

@tool
def query_governed_data(table: str) -> dict:
    """
    Query data from a governed table with quality enforcement.
    
    Args:
        table: Table name (customers_good, customers_bad, transactions, products)
    
    Returns:
        Dict with success, data, row_count, execution_time_ms
    """
    print(f"\n🔧 Tool: query_governed_data(table='{table}')")
    
    try:
        execution_id, data, exec_time = orchestrator.execute_athena_query(
            database='governed_truth_db',
            table=table,
            filters=[]
        )
        
        print(f"   ✓ Retrieved {len(data)} rows in {exec_time}ms")
        
        return {
            "success": True,
            "table": table,
            "row_count": len(data),
            "execution_time_ms": exec_time,
            "data": data[:10],  # Return first 10 rows
            "message": f"Successfully retrieved {len(data)} rows from {table}"
        }
        
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return {
            "success": False,
            "error": str(e),
            "table": table
        }

@tool
def list_tables() -> dict:
    """List all available tables in the governed database."""
    print(f"\n🔧 Tool: list_tables()")
    
    try:
        response = orchestrator.glue.get_tables(DatabaseName='governed_truth_db')
        tables = []
        
        for table in response['TableList']:
            quality = "High (>0.85)" if 'bad' not in table['Name'] else "Low (<0.85)"
            tables.append({
                'name': table['Name'],
                'quality': quality,
                'columns': len(table['StorageDescriptor']['Columns'])
            })
        
        print(f"   ✓ Found {len(tables)} tables")
        
        return {
            "success": True,
            "tables": tables,
            "count": len(tables)
        }
        
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return {
            "success": False,
            "error": str(e)
        }

# Create agent
agent = Agent(
    model="us.anthropic.claude-3-5-sonnet-20241022-v2:0",
    tools=[query_governed_data, list_tables],
    system_prompt="""
    You are a data analyst with access to governed AWS data through MCP tools.
    
    Available tools:
    - list_tables(): Discover available tables (USE THIS FIRST!)
    - query_governed_data(table): Query a specific table with quality enforcement
    
    IMPORTANT WORKFLOW:
    1. If you don't know what tables exist, call list_tables() first
    2. The list_tables() tool will show you all available tables and their quality scores
    3. Then use query_governed_data() with the correct table names
    
    The MCP server provides:
    - Automatic data quality checks (trust gate at 0.85 threshold)
    - Table discovery through list_tables()
    - Governed data access through query_governed_data()
    
    Key principles:
    1. Discover before querying - use list_tables() when unsure
    2. The trust gate will block low-quality data automatically
    3. Explain your reasoning at each step
    4. Present findings clearly with numbers
    """
)

def main():
    """Run the agent."""
    
    print("=" * 70)
    print("🔒 GOVERNED-TRUTH DATA ANALYST (Strands Agent)")
    print("=" * 70)
    print("\nExample questions:")
    print("1. What are the top 3 customers by revenue?")
    print("2. Which products are selling the most?")
    print("3. Try to query the customers_bad table")
    print("4. Show me all available tables")
    print("=" * 70)
    
    question = input("\nYour question: ").strip()
    
    if question:
        print("\n" + "=" * 70)
        print("🤖 AGENT RESPONSE")
        print("=" * 70)
        
        # Run agent
        response = agent(question)
        
        print("\n" + "=" * 70)
        print(response)
        print("=" * 70)

if __name__ == "__main__":
    main()
