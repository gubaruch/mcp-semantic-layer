#!/usr/bin/env python3
"""
End-to-end test for Strands Agent + MCP Semantic Layer integration.
Tests all semantic layer features through an AI agent.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from dotenv import load_dotenv
load_dotenv()

import subprocess
import time

def run_test_scenario(scenario_num, question):
    """Run a single test scenario."""
    print("\n" + "=" * 70)
    print(f"TEST SCENARIO {scenario_num}")
    print("=" * 70)
    print(f"Question: {question}")
    print("=" * 70)
    
    # Run the agent with the question
    process = subprocess.Popen(
        ['python3', 'strands_semantic_agent.py'],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True
    )
    
    # Send the scenario number
    output, _ = process.communicate(input=str(scenario_num))
    
    print(output)
    
    # Check if successful
    if "✅ FINAL ANSWER" in output and "Error" not in output:
        print("\n✅ TEST PASSED")
        return True
    else:
        print("\n❌ TEST FAILED")
        return False

def main():
    """Run all end-to-end tests."""
    
    print("\n" + "=" * 70)
    print("🧪 END-TO-END AGENT TESTS")
    print("=" * 70)
    print("\nTesting Strands Agent + MCP Semantic Layer Integration")
    print("\nThis will test:")
    print("1. Asset discovery by business terms")
    print("2. AI-generated metadata with Bedrock")
    print("3. Auto-generate metrics and dimensions")
    print("4. Relationship discovery")
    print("5. Query template generation")
    print("=" * 70)
    
    scenarios = [
        (1, "Find all customer-related tables and show their quality scores"),
        (2, "What columns are in the orders table? Generate AI descriptions for them."),
        (3, "Analyze the orders table and tell me what metrics and dimensions you can infer"),
        (4, "Show me the relationships between orders, customers, and products tables"),
        (5, "Give me a SQL query template to analyze customer revenue by region")
    ]
    
    results = []
    
    for scenario_num, question in scenarios:
        passed = run_test_scenario(scenario_num, question)
        results.append((scenario_num, question, passed))
        time.sleep(2)  # Brief pause between tests
    
    # Summary
    print("\n" + "=" * 70)
    print("📊 TEST SUMMARY")
    print("=" * 70)
    
    for scenario_num, question, passed in results:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"\nScenario {scenario_num}: {status}")
        print(f"  {question[:60]}...")
    
    total = len(results)
    passed_count = sum(1 for _, _, passed in results if passed)
    
    print("\n" + "=" * 70)
    print(f"Total: {passed_count}/{total} tests passed")
    
    if passed_count == total:
        print("🎉 ALL TESTS PASSED!")
        print("\nThe Strands agent successfully:")
        print("  ✓ Discovered assets using semantic search")
        print("  ✓ Generated AI metadata with Bedrock")
        print("  ✓ Inferred metrics and dimensions")
        print("  ✓ Discovered relationships between tables")
        print("  ✓ Generated SQL query templates")
    else:
        print(f"⚠️  {total - passed_count} test(s) failed")
    
    print("=" * 70)

if __name__ == "__main__":
    main()
