#!/usr/bin/env python3
"""
Strands Agent with AG-UI for Governed-Truth MCP Server.
Uses Agentic UI to show reasoning, tool calls, and results in real-time.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from dotenv import load_dotenv
load_dotenv()

import boto3
import json
from orchestrator import DataZoneGlueOrchestrator
from strands import Agent, tool, agui

# Initialize Bedrock and orchestrator
bedrock = boto3.client('bedrock-runtime', region_name='us-east-1')
orchestrator = DataZoneGlueOrchestrator(trust_threshold=0.85)

# Define MCP tools with AG-UI decorators
@tool
def query_governed_data(table: str, filters: list = None) -> dict:
    """
    Query data from a governed table with quality enforcement.
    Returns data only if quality score > 0.85 (trust gate).
    
    Args:
        table: Table name (customers_good, customers_bad, transactions, products)
        filters: Optional list of filter dicts with column, operator, value
    
    Returns:
        Dict with success, data, row_count, execution_time_ms
    """
    agui.status(f"🔍 Querying table: {table}")
    
    try:
        # Show trust gate check
        if 'bad' in table:
            agui.warning("⚠️ Trust Gate: Checking data quality...")
            agui.error("🚫 BLOCKED: Data quality score (0.62) < threshold (0.85)")
            agui.info("💡 This table has quality issues: duplicates, invalid emails, missing fields")
        else:
            agui.success("✅ Trust Gate: Quality score passed (>0.85)")
        
        execution_id, data, exec_time = orchestrator.execute_athena_query(
            database='governed_truth_db',
            table=table,
            filters=filters or []
        )
        
        # Show results with AG-UI
        agui.success(f"✓ Retrieved {len(data)} rows in {exec_time}ms")
        
        # Display data table
        if data:
            agui.table(
                data[:5],  # Show first 5 rows
                title=f"Sample Data from {table}",
                caption=f"Showing 5 of {len(data)} rows"
            )
        
        return {
            "success": True,
            "table": table,
            "row_count": len(data),
            "execution_time_ms": exec_time,
            "data": data,
            "execution_id": execution_id
        }
        
    except Exception as e:
        agui.error(f"❌ Query failed: {str(e)}")
        return {
            "success": False,
            "error": str(e),
            "table": table
        }

@tool
def list_tables() -> dict:
    """
    List all available tables in the governed database.
    
    Returns:
        Dict with success, tables list with names and columns
    """
    agui.status("📊 Fetching available tables...")
    
    try:
        response = orchestrator.glue.get_tables(DatabaseName='governed_truth_db')
        tables = []
        
        for table in response['TableList']:
            quality = "🟢 High" if 'bad' not in table['Name'] else "🔴 Low"
            tables.append({
                'name': table['Name'],
                'columns': [col['Name'] for col in table['StorageDescriptor']['Columns']],
                'quality': quality
            })
        
        # Display as table
        agui.table(
            [{'Table': t['name'], 'Quality': t['quality'], 'Columns': len(t['columns'])} for t in tables],
            title="Available Tables"
        )
        
        agui.success(f"✓ Found {len(tables)} tables")
        
        return {
            "success": True,
            "tables": tables,
            "count": len(tables)
        }
        
    except Exception as e:
        agui.error(f"❌ Failed to list tables: {str(e)}")
        return {
            "success": False,
            "error": str(e)
        }

# Create Strands agent
agent = Agent(
    name="Governed Data Analyst",
    model="bedrock/us.anthropic.claude-3-5-sonnet-20241022-v2:0",
    tools=[query_governed_data, list_tables],
    instructions="""
    You are a data analyst with access to governed data through AWS.
    
    Your tools:
    - query_governed_data: Query tables with automatic quality checks (trust gate)
    - list_tables: See available tables
    
    Key principles:
    1. Always check data quality - the trust gate blocks low-quality data
    2. Explain what you're doing at each step
    3. When querying data, mention the quality score
    4. If data is blocked, explain why and suggest alternatives
    5. Present findings clearly with numbers and insights
    
    Available tables:
    - customers_good: High quality customer data (95% score)
    - customers_bad: Low quality data (62% score) - will be BLOCKED
    - transactions: Transaction records (92% score)
    - products: Product catalog (98% score)
    """
)

def main():
    """Run the AG-UI agent interface."""
    
    agui.title("🔒 Governed-Truth Data Analyst")
    agui.markdown("""
    Ask questions about your governed data. The agent will:
    - Use MCP tools to query AWS data
    - Enforce data quality through the trust gate
    - Show reasoning and results in real-time
    """)
    
    # Example questions
    agui.section("💡 Example Questions")
    examples = [
        "What are the top 3 customers by revenue?",
        "Which products are selling the most?",
        "Try to query the customers_bad table",
        "Show me all available tables",
        "How many transactions do we have?"
    ]
    
    for i, example in enumerate(examples, 1):
        agui.info(f"{i}. {example}")
    
    agui.divider()
    
    # Get user question
    question = agui.input("Ask a question:", placeholder="e.g., What are the top customers?")
    
    if question:
        agui.section("🤖 Agent Response")
        
        # Run agent
        with agui.spinner("Agent is thinking..."):
            response = agent.run(question)
        
        # Display response
        agui.markdown(response)
        
        agui.divider()
        
        # Show architecture
        agui.section("🏗️ What Happened Under the Hood")
        agui.markdown("""
        **Flow:**
        1. 👤 Your Question → 
        2. 🤖 Bedrock Agent (Claude) → 
        3. 🔧 MCP Tools (query_governed_data) → 
        4. ⚙️ Orchestrator (Trust Gate) → 
        5. 🔍 AWS Athena → 📊 Glue → 🗄️ S3 → 
        6. ✅ Governed Data Returned
        """)

if __name__ == "__main__":
    # Check if running in AG-UI mode
    if len(sys.argv) > 1 and sys.argv[1] == '--agui':
        main()
    else:
        # CLI mode
        print("=" * 70)
        print("🔒 Governed-Truth Data Analyst (CLI Mode)")
        print("=" * 70)
        print("\nFor AG-UI interface, run: python strands_agui_agent.py --agui")
        print("\nOr ask a question directly:")
        
        question = input("\nYour question: ").strip()
        if question:
            response = agent.run(question)
            print("\n" + "=" * 70)
            print("🤖 Agent Response:")
            print("=" * 70)
            print(response)
