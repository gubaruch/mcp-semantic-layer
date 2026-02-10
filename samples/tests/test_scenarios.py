#!/usr/bin/env python3
"""
Test scenarios for AWS Governed-Truth MCP Server.

Demonstrates:
1. Successful query with high-quality data (Trust Gate PASS)
2. Blocked query with low-quality data (Trust Gate FAIL)
3. Asset discovery via business context search
4. Pre-flight quality checks
5. Subscription verification

Usage:
    python test_scenarios.py
    python test_scenarios.py --scenario trust_gate_pass
    python test_scenarios.py --mock  # Run with mock data (no AWS)
"""

import argparse
import json
import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from orchestrator import (
    AssetContext,
    DataZoneGlueOrchestrator,
    GovernedDataException,
    GovernedQueryResult,
    QualityAssessment,
)


class MockOrchestrator:
    """Mock orchestrator for testing without AWS."""

    def __init__(self):
        self.trust_threshold = 0.85
        self.domain_id = "dzd_mock_domain"

        # Mock assets
        self.assets = {
            "asset-customers-good": {
                "id": "asset-customers-good",
                "name": "Customer Master Data (Production)",
                "description": "Verified customer records with validated email and regional data. Source of truth for customer information.",
                "owningProjectId": "proj-data-platform",
                "glossaryTerms": [
                    {"name": "Customer"},
                    {"name": "PII"},
                    {"name": "Master Data"},
                ],
                "formsOutput": [
                    {
                        "content": json.dumps({
                            "databaseName": "governed_truth_db",
                            "tableName": "customers_good",
                            "usageTips": "Use customer_id as the primary key for joins. Filter by region for geo-specific analysis.",
                        })
                    }
                ],
            },
            "asset-customers-bad": {
                "id": "asset-customers-bad",
                "name": "Customer Data (Staging - Quality Issues)",
                "description": "Customer data from legacy import. Contains known quality issues pending remediation.",
                "owningProjectId": "proj-data-platform",
                "glossaryTerms": [
                    {"name": "Customer"},
                    {"name": "PII"},
                ],
                "formsOutput": [
                    {
                        "content": json.dumps({
                            "databaseName": "governed_truth_db",
                            "tableName": "customers_bad",
                            "usageTips": "DO NOT USE FOR PRODUCTION. Quality remediation in progress.",
                        })
                    }
                ],
            },
            "asset-transactions": {
                "id": "asset-transactions",
                "name": "Transaction Records",
                "description": "All financial transactions including purchases, refunds, and pending payments.",
                "owningProjectId": "proj-finance",
                "glossaryTerms": [
                    {"name": "Transaction"},
                    {"name": "Revenue"},
                    {"name": "Financial"},
                ],
                "formsOutput": [
                    {
                        "content": json.dumps({
                            "databaseName": "governed_truth_db",
                            "tableName": "transactions",
                            "usageTips": "Join with customers on customer_id. Filter by status='COMPLETED' for revenue calculations.",
                        })
                    }
                ],
            },
        }

        # Mock quality scores
        self.quality_scores = {
            "asset-customers-good": QualityAssessment(
                score=0.95,
                passed=True,
                rules_evaluated=8,
                rules_passed=8,
                failed_rules=[],
            ),
            "asset-customers-bad": QualityAssessment(
                score=0.62,
                passed=False,
                rules_evaluated=8,
                rules_passed=5,
                failed_rules=[
                    {"rule": "customer_id_uniqueness", "result": "FAIL", "details": "2 duplicate IDs found"},
                    {"rule": "email_format", "result": "FAIL", "details": "3 invalid email formats"},
                    {"rule": "region_valid_values", "result": "FAIL", "details": "1 invalid region value"},
                ],
            ),
            "asset-transactions": QualityAssessment(
                score=0.92,
                passed=True,
                rules_evaluated=7,
                rules_passed=7,
                failed_rules=[],
            ),
        }

        # Mock subscriptions
        self.subscriptions = {
            "asset-customers-good": True,
            "asset-customers-bad": True,
            "asset-transactions": True,
        }

        # Mock query results
        self.query_results = {
            "customers_good": [
                {"customer_id": "C001", "email": "alice.johnson@example.com", "full_name": "Alice Johnson", "region": "US-EAST", "lifetime_value": "15420.50"},
                {"customer_id": "C002", "email": "bob.smith@example.com", "full_name": "Bob Smith", "region": "US-WEST", "lifetime_value": "8750.25"},
                {"customer_id": "C003", "email": "carol.williams@example.com", "full_name": "Carol Williams", "region": "EU-WEST", "lifetime_value": "22100.00"},
            ],
            "transactions": [
                {"transaction_id": "TXN-001", "customer_id": "C001", "amount": "250.00", "currency": "USD", "status": "COMPLETED"},
                {"transaction_id": "TXN-002", "customer_id": "C001", "amount": "125.50", "currency": "USD", "status": "COMPLETED"},
            ],
        }

    def get_asset(self, asset_id: str) -> dict:
        if asset_id not in self.assets:
            raise GovernedDataException(
                message=f"Asset '{asset_id}' not found",
                error_code="ASSET_NOT_FOUND",
                corrective_action="Verify the asset ID exists in DataZone",
            )
        return self.assets[asset_id]

    def verify_subscription(self, asset_id: str) -> bool:
        if not self.subscriptions.get(asset_id):
            raise GovernedDataException(
                message=f"No authorized subscription for asset '{asset_id}'",
                error_code="SUBSCRIPTION_REQUIRED",
                corrective_action=f"Request access via DataZone console",
            )
        return True

    def get_quality_score(self, asset_id: str) -> QualityAssessment:
        if asset_id not in self.quality_scores:
            raise GovernedDataException(
                message=f"No quality data for asset '{asset_id}'",
                error_code="QUALITY_DATA_MISSING",
                quality_score=0.0,
                corrective_action="Configure Glue DQ rules for this asset",
            )
        return self.quality_scores[asset_id]

    def build_asset_context(self, asset: dict) -> AssetContext:
        glossary_terms = [t.get("name", "") for t in asset.get("glossaryTerms", [])]
        usage_tips = None
        for form in asset.get("formsOutput", []):
            content = form.get("content", "{}")
            form_data = json.loads(content) if isinstance(content, str) else content
            if "usageTips" in form_data:
                usage_tips = form_data["usageTips"]
                break

        return AssetContext(
            asset_id=asset["id"],
            name=asset.get("name", ""),
            description=asset.get("description", ""),
            owner=asset.get("owningProjectId"),
            glossary_terms=glossary_terms,
            usage_tips=usage_tips,
            domain_id=self.domain_id,
        )

    def query_governed_data(self, asset_id: str, filters: list | None = None) -> GovernedQueryResult:
        # Step 1: Get asset
        asset = self.get_asset(asset_id)

        # Step 2: Verify subscription
        self.verify_subscription(asset_id)

        # Step 3: Trust Gate
        quality = self.get_quality_score(asset_id)
        if not quality.passed:
            raise GovernedDataException(
                message=f"Data quality score ({quality.score:.2f}) is below trust threshold ({self.trust_threshold})",
                error_code="UNSAFE_DATA",
                quality_score=quality.score,
                failed_rules=quality.failed_rules,
                corrective_action=f"Review and remediate data quality issues. Failed rules: {[r['rule'] for r in quality.failed_rules]}",
            )

        # Step 4: Get table name and mock data
        table_name = None
        for form in asset.get("formsOutput", []):
            content = json.loads(form.get("content", "{}"))
            if "tableName" in content:
                table_name = content["tableName"]
                break

        data = self.query_results.get(table_name, [])

        # Apply filters (simple mock implementation)
        if filters:
            for f in filters:
                col = f["column"]
                op = f.get("operator", "=")
                val = f["value"]
                if op == "=":
                    data = [row for row in data if row.get(col) == str(val)]

        return GovernedQueryResult(
            data=data,
            row_count=len(data),
            asset_context=self.build_asset_context(asset),
            quality_assessment=quality,
            query_execution_id="mock-query-12345",
            execution_time_ms=150,
        )

    def search_assets(self, search_query: str, max_results: int = 10) -> list[AssetContext]:
        results = []
        query_lower = search_query.lower()
        for asset_id, asset in self.assets.items():
            # Simple text search
            searchable = f"{asset['name']} {asset['description']}".lower()
            if query_lower in searchable:
                results.append(self.build_asset_context(asset))
        return results[:max_results]


def print_header(title: str):
    """Print a formatted section header."""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)


def print_json(data: dict):
    """Print formatted JSON."""
    print(json.dumps(data, indent=2, default=str))


def scenario_trust_gate_pass(orchestrator):
    """Scenario 1: Query high-quality data (Trust Gate PASS)."""
    print_header("SCENARIO 1: Trust Gate PASS - Query High-Quality Data")

    print("\nQuerying asset: asset-customers-good")
    print("Expected: SUCCESS - Data quality score >= 0.85\n")

    try:
        result = orchestrator.query_governed_data(
            asset_id="asset-customers-good",
            filters=[{"column": "region", "operator": "=", "value": "US-EAST"}],
        )

        print("Result: SUCCESS")
        print(f"\nAsset: {result.asset_context.name}")
        print(f"Description: {result.asset_context.description}")
        print(f"Glossary Terms: {', '.join(result.asset_context.glossary_terms)}")
        print(f"Usage Tips: {result.asset_context.usage_tips}")
        print(f"\nQuality Score: {result.quality_assessment.score:.0%}")
        print(f"Rules Passed: {result.quality_assessment.rules_passed}/{result.quality_assessment.rules_evaluated}")
        print(f"\nRows Returned: {result.row_count}")
        print(f"Execution Time: {result.execution_time_ms}ms")
        print("\nSample Data:")
        for row in result.data[:3]:
            print(f"  {row}")

    except GovernedDataException as e:
        print(f"Result: FAILED (unexpected)")
        print_json(e.to_dict())


def scenario_trust_gate_fail(orchestrator):
    """Scenario 2: Query low-quality data (Trust Gate FAIL)."""
    print_header("SCENARIO 2: Trust Gate FAIL - Blocked by Quality Check")

    print("\nQuerying asset: asset-customers-bad")
    print("Expected: BLOCKED - Data quality score < 0.85\n")

    try:
        result = orchestrator.query_governed_data(asset_id="asset-customers-bad")
        print("Result: SUCCESS (unexpected - should have been blocked)")

    except GovernedDataException as e:
        print(f"Result: BLOCKED (as expected)")
        print(f"\nError Code: {e.error_code}")
        print(f"Message: {e.message}")
        print(f"Quality Score: {e.quality_score:.0%}")
        print(f"\nFailed Rules:")
        for rule in e.failed_rules:
            print(f"  - {rule['rule']}: {rule['details']}")
        print(f"\nCorrective Action: {e.corrective_action}")


def scenario_asset_discovery(orchestrator):
    """Scenario 3: Discover assets via business context search."""
    print_header("SCENARIO 3: Asset Discovery via Business Context")

    print("\nSearching for: 'customer'")
    print("Expected: Find customer-related data assets\n")

    results = orchestrator.search_assets("customer")

    print(f"Found {len(results)} matching assets:\n")
    for ctx in results:
        print(f"Asset ID: {ctx.asset_id}")
        print(f"  Name: {ctx.name}")
        print(f"  Description: {ctx.description}")
        print(f"  Owner: {ctx.owner}")
        print(f"  Glossary Terms: {', '.join(ctx.glossary_terms)}")
        print(f"  Usage Tips: {ctx.usage_tips}")
        print()


def scenario_preflight_quality_check(orchestrator):
    """Scenario 4: Pre-flight quality check before querying."""
    print_header("SCENARIO 4: Pre-flight Quality Assessment")

    print("\nChecking quality for multiple assets before deciding which to use:\n")

    assets_to_check = ["asset-customers-good", "asset-customers-bad", "asset-transactions"]

    for asset_id in assets_to_check:
        try:
            asset = orchestrator.get_asset(asset_id)
            quality = orchestrator.get_quality_score(asset_id)

            status = "SAFE" if quality.passed else "UNSAFE"
            status_icon = "[OK]" if quality.passed else "[X]"

            print(f"{status_icon} {asset['name']}")
            print(f"    Quality Score: {quality.score:.0%} ({status})")
            print(f"    Rules: {quality.rules_passed}/{quality.rules_evaluated} passed")
            if quality.failed_rules:
                print(f"    Issues: {[r['rule'] for r in quality.failed_rules]}")
            print()

        except GovernedDataException as e:
            print(f"[?] {asset_id}: {e.message}")


def scenario_subscription_check(orchestrator):
    """Scenario 5: Verify subscription before accessing data."""
    print_header("SCENARIO 5: Subscription Verification")

    print("\nVerifying access to assets:\n")

    # Test existing asset with subscription
    asset_id = "asset-customers-good"
    try:
        orchestrator.verify_subscription(asset_id)
        print(f"[OK] {asset_id}: Subscription verified")
    except GovernedDataException as e:
        print(f"[X] {asset_id}: {e.message}")

    # Test non-existent asset
    asset_id = "asset-nonexistent"
    try:
        orchestrator.get_asset(asset_id)
        orchestrator.verify_subscription(asset_id)
        print(f"[OK] {asset_id}: Subscription verified")
    except GovernedDataException as e:
        print(f"[X] {asset_id}: {e.message}")
        print(f"    Corrective Action: {e.corrective_action}")


def scenario_atomic_truth_demo(orchestrator):
    """Scenario 6: Demonstrate Atomic Truth principle."""
    print_header("SCENARIO 6: Atomic Truth - Data with Full Context")

    print("\nDemonstrating that data is ALWAYS returned with metadata:\n")

    result = orchestrator.query_governed_data(asset_id="asset-transactions")

    print("Query Result Structure:")
    print("-" * 40)

    response = {
        "data": result.data,
        "row_count": result.row_count,
        "asset_context": {
            "asset_id": result.asset_context.asset_id,
            "name": result.asset_context.name,
            "description": result.asset_context.description,
            "owner": result.asset_context.owner,
            "glossary_terms": result.asset_context.glossary_terms,
            "usage_tips": result.asset_context.usage_tips,
        },
        "quality_assessment": {
            "score": result.quality_assessment.score,
            "passed": result.quality_assessment.passed,
            "rules_evaluated": result.quality_assessment.rules_evaluated,
            "rules_passed": result.quality_assessment.rules_passed,
        },
        "audit": {
            "query_execution_id": result.query_execution_id,
            "execution_time_ms": result.execution_time_ms,
        },
    }

    print_json(response)

    print("\n" + "-" * 40)
    print("Key Insight: The LLM receives BOTH the data AND the business context,")
    print("enabling it to reason about data meaning, quality, and appropriate usage.")


def run_all_scenarios(orchestrator):
    """Run all test scenarios."""
    scenario_trust_gate_pass(orchestrator)
    scenario_trust_gate_fail(orchestrator)
    scenario_asset_discovery(orchestrator)
    scenario_preflight_quality_check(orchestrator)
    scenario_subscription_check(orchestrator)
    scenario_atomic_truth_demo(orchestrator)


def main():
    parser = argparse.ArgumentParser(description="Test scenarios for Governed-Truth MCP Server")
    parser.add_argument(
        "--scenario",
        choices=[
            "trust_gate_pass",
            "trust_gate_fail",
            "asset_discovery",
            "preflight_check",
            "subscription",
            "atomic_truth",
            "all",
        ],
        default="all",
        help="Which scenario to run",
    )
    parser.add_argument(
        "--mock",
        action="store_true",
        help="Use mock data instead of real AWS calls",
    )

    args = parser.parse_args()

    print("\n" + "=" * 70)
    print("  AWS GOVERNED-TRUTH MCP SERVER - TEST SCENARIOS")
    print("=" * 70)

    if args.mock:
        print("\nMode: MOCK (using simulated data)")
        orchestrator = MockOrchestrator()
    else:
        print("\nMode: LIVE (connecting to AWS)")
        try:
            orchestrator = DataZoneGlueOrchestrator()
        except Exception as e:
            print(f"\nError connecting to AWS: {e}")
            print("Tip: Run with --mock to use simulated data")
            sys.exit(1)

    scenarios = {
        "trust_gate_pass": scenario_trust_gate_pass,
        "trust_gate_fail": scenario_trust_gate_fail,
        "asset_discovery": scenario_asset_discovery,
        "preflight_check": scenario_preflight_quality_check,
        "subscription": scenario_subscription_check,
        "atomic_truth": scenario_atomic_truth_demo,
        "all": run_all_scenarios,
    }

    scenarios[args.scenario](orchestrator)

    print("\n" + "=" * 70)
    print("  TEST SCENARIOS COMPLETE")
    print("=" * 70 + "\n")


if __name__ == "__main__":
    main()
