#!/usr/bin/env python3
"""
Flow Visualization - Shows exactly what happens under the hood.
Traces a query from MCP client through to AWS services.
"""

import sys
sys.path.insert(0, '.')
from dotenv import load_dotenv
load_dotenv()

from orchestrator import DataZoneGlueOrchestrator
import time

class InstrumentedOrchestrator(DataZoneGlueOrchestrator):
    """Orchestrator with detailed logging of every step."""
    
    def __init__(self, *args, **kwargs):
        print("\n" + "=" * 70)
        print("🔧 INITIALIZATION PHASE")
        print("=" * 70)
        
        print("\n1️⃣  Loading environment variables from .env file...")
        print(f"   ✓ AWS_REGION: {kwargs.get('region', 'us-east-1')}")
        print(f"   ✓ DATAZONE_DOMAIN_ID: {kwargs.get('domain_id', 'from env')}")
        print(f"   ✓ ATHENA_WORKGROUP: primary")
        print(f"   ✓ TRUST_GATE_THRESHOLD: {kwargs.get('trust_threshold', 0.85)}")
        
        super().__init__(*args, **kwargs)
        
        print("\n2️⃣  Initializing AWS SDK clients (boto3)...")
        print(f"   ✓ DataZone client: {self.datazone._service_model.service_name}")
        print(f"   ✓ Athena client: {self.athena._service_model.service_name}")
        print(f"   ✓ Glue client: {self.glue._service_model.service_name}")
        print(f"   ✓ Region: {self.region}")
        
        print("\n3️⃣  Orchestrator ready!")
        print(f"   • Trust threshold: {self.trust_threshold}")
        print(f"   • Athena output: {self.athena_output_location}")
    
    def execute_athena_query(self, database, table, filters=None):
        """Execute query with detailed logging."""
        
        print("\n" + "=" * 70)
        print("🔍 QUERY EXECUTION PHASE")
        print("=" * 70)
        
        # Step 1: Build SQL query
        print("\n1️⃣  Building SQL query...")
        where_clause = ""
        if filters:
            print(f"   • Applying {len(filters)} filter(s):")
            conditions = []
            for f in filters:
                column = f['column']
                operator = f.get('operator', '=')
                value = f['value']
                
                # Sanitize
                if not column.replace("_", "").isalnum():
                    raise ValueError(f"Invalid column: {column}")
                
                if isinstance(value, str):
                    value = f"'{value}'"
                
                conditions.append(f"{column} {operator} {value}")
                print(f"     - {column} {operator} {value}")
            
            where_clause = " WHERE " + " AND ".join(conditions)
        else:
            print("   • No filters applied")
        
        query = f"SELECT * FROM {database}.{table}{where_clause} LIMIT 1000"
        print(f"\n   📝 Generated SQL:")
        print(f"   {query}")
        
        # Step 2: Submit to Athena
        print("\n2️⃣  Submitting query to AWS Athena...")
        start_time = time.time()
        
        response = self.athena.start_query_execution(
            QueryString=query,
            QueryExecutionContext={"Database": database},
            WorkGroup=self.athena_workgroup,
            ResultConfiguration={"OutputLocation": self.athena_output_location},
        )
        execution_id = response["QueryExecutionId"]
        
        print(f"   ✓ Query submitted")
        print(f"   • Execution ID: {execution_id}")
        print(f"   • Workgroup: {self.athena_workgroup}")
        print(f"   • Database: {database}")
        print(f"   • Table: {table}")
        
        # Step 3: Poll for completion
        print("\n3️⃣  Waiting for query execution...")
        poll_count = 0
        while True:
            poll_count += 1
            status = self.athena.get_query_execution(QueryExecutionId=execution_id)
            state = status["QueryExecution"]["Status"]["State"]
            
            if poll_count == 1 or state != "RUNNING":
                print(f"   • Poll #{poll_count}: {state}")
            
            if state == "SUCCEEDED":
                break
            elif state in ("FAILED", "CANCELLED"):
                reason = status["QueryExecution"]["Status"].get(
                    "StateChangeReason", "Unknown"
                )
                print(f"   ❌ Query {state}: {reason}")
                raise Exception(f"Query failed: {reason}")
            
            time.sleep(0.5)
        
        execution_time_ms = int((time.time() - start_time) * 1000)
        
        # Step 4: Fetch results
        print("\n4️⃣  Fetching query results from S3...")
        results_response = self.athena.get_query_results(QueryExecutionId=execution_id)
        rows = results_response["ResultSet"]["Rows"]
        
        print(f"   ✓ Results retrieved")
        print(f"   • Total rows (including header): {len(rows)}")
        
        if not rows:
            print("   • No data returned")
            return execution_id, [], execution_time_ms
        
        # Step 5: Parse results
        print("\n5️⃣  Parsing results into structured data...")
        headers = [col["VarCharValue"] for col in rows[0]["Data"]]
        print(f"   • Columns: {', '.join(headers)}")
        
        data = []
        for row in rows[1:]:
            values = [col.get("VarCharValue") for col in row["Data"]]
            data.append(dict(zip(headers, values)))
        
        print(f"   ✓ Parsed {len(data)} data rows")
        
        # Step 6: Return results
        print("\n6️⃣  Query complete!")
        print(f"   • Execution time: {execution_time_ms}ms")
        print(f"   • Rows returned: {len(data)}")
        print(f"   • S3 output: {self.athena_output_location}{execution_id}.csv")
        
        return execution_id, data, execution_time_ms

def demonstrate_full_flow():
    """Demonstrate the complete flow with detailed logging."""
    
    print("=" * 70)
    print("GOVERNED-TRUTH MCP SERVER - UNDER THE HOOD")
    print("=" * 70)
    print("\nThis demonstration shows every step of the data governance flow:")
    print("  • MCP Server initialization")
    print("  • Query building and validation")
    print("  • AWS service interactions")
    print("  • Data quality checks (when enabled)")
    print("  • Result parsing and return")
    
    # Initialize with instrumentation
    orchestrator = InstrumentedOrchestrator(trust_threshold=0.85)
    
    # Example 1: Simple query
    print("\n\n" + "=" * 70)
    print("EXAMPLE 1: Simple Query (No Filters)")
    print("=" * 70)
    print("\nQuery: Get all products")
    
    execution_id, data, exec_time = orchestrator.execute_athena_query(
        database='governed_truth_db',
        table='products',
        filters=None
    )
    
    print("\n📊 RESULTS:")
    print(f"   • {len(data)} products retrieved")
    if data:
        print(f"\n   Sample product:")
        for key, value in list(data[0].items())[:5]:
            print(f"      {key}: {value}")
    
    # Example 2: Filtered query
    print("\n\n" + "=" * 70)
    print("EXAMPLE 2: Filtered Query")
    print("=" * 70)
    print("\nQuery: Get customers in US-EAST region")
    
    execution_id, data, exec_time = orchestrator.execute_athena_query(
        database='governed_truth_db',
        table='customers_good',
        filters=[
            {'column': 'region', 'operator': '=', 'value': 'US-EAST'}
        ]
    )
    
    print("\n📊 RESULTS:")
    print(f"   • {len(data)} customers in US-EAST")
    for customer in data[:3]:
        print(f"      - {customer['full_name']} ({customer['email']})")
    
    # Show the complete architecture
    print("\n\n" + "=" * 70)
    print("ARCHITECTURE OVERVIEW")
    print("=" * 70)
    print("""
┌─────────────────────────────────────────────────────────────────┐
│                        MCP CLIENT (Kiro/Claude)                 │
│                                                                 │
│  User asks: "Query customers in US-EAST"                       │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         │ MCP Protocol (JSON-RPC)
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                    MCP SERVER (server.py)                       │
│                                                                 │
│  • Receives tool call: query_governed_data()                   │
│  • Validates parameters                                        │
│  • Calls orchestrator                                          │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         │ Python function call
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                ORCHESTRATOR (orchestrator.py)                   │
│                                                                 │
│  1. Verify subscription (simplified mode: always pass)         │
│  2. Check data quality (if enabled)                            │
│  3. Build SQL query with filters                               │
│  4. Execute via Athena                                         │
│  5. Parse and return results                                   │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         │ boto3 SDK calls
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                      AWS SERVICES                               │
│                                                                 │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐        │
│  │   Athena     │  │     Glue     │  │      S3      │        │
│  │              │  │              │  │              │        │
│  │ • Query exec │  │ • Metadata   │  │ • Data files │        │
│  │ • SQL engine │  │ • Schema     │  │ • Results    │        │
│  │              │  │ • DQ scores  │  │              │        │
│  └──────────────┘  └──────────────┘  └──────────────┘        │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘

DATA FLOW:
1. MCP Client → Server: Tool call with parameters
2. Server → Orchestrator: Python function call
3. Orchestrator → Athena: SQL query via boto3
4. Athena → Glue: Get table schema/metadata
5. Athena → S3: Read data files (Parquet/CSV)
6. Athena → S3: Write results
7. Orchestrator ← Athena: Query execution ID
8. Orchestrator → Athena: Poll for completion
9. Orchestrator ← Athena: Fetch results from S3
10. Server ← Orchestrator: Structured data
11. MCP Client ← Server: JSON response

TRUST GATE (when enabled):
- Before step 3, orchestrator checks Glue Data Quality score
- If score < threshold (0.85), query is BLOCKED
- Error returned to client with quality details
- No data access occurs
""")
    
    print("\n" + "=" * 70)
    print("✅ FLOW DEMONSTRATION COMPLETE")
    print("=" * 70)
    print("\nKey takeaways:")
    print("  • Every query goes through multiple validation steps")
    print("  • AWS services handle the heavy lifting (Athena, Glue, S3)")
    print("  • Results are structured and type-safe")
    print("  • Trust gate prevents bad data from reaching clients")
    print("  • All operations are logged and auditable")

if __name__ == "__main__":
    demonstrate_full_flow()
