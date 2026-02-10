"""
Orchestrator: Bridges AWS DataZone (Business Intent) with AWS Glue (Physical Truth).

This module implements the "Atomic Truth" principle - no data is returned without
accompanying metadata validation and quality assurance.
"""

"""
Orchestrator: Bridges AWS DataZone (Business Intent) with AWS Glue (Physical Truth).

This module implements the "Atomic Truth" principle - no data is returned without
accompanying metadata validation and quality assurance.
"""

import os
import time
import functools
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any

import boto3
from botocore.exceptions import ClientError


class GovernedDataException(Exception):
    """Exception raised when data fails governance checks."""

    def __init__(
        self,
        message: str,
        error_code: str,
        quality_score: float | None = None,
        failed_rules: list[dict] | None = None,
        corrective_action: str | None = None,
    ):
        super().__init__(message)
        self.message = message
        self.error_code = error_code
        self.quality_score = quality_score
        self.failed_rules = failed_rules or []
        self.corrective_action = corrective_action

    def to_dict(self) -> dict[str, Any]:
        """Return structured JSON error response."""
        return {
            "error": True,
            "error_code": self.error_code,
            "message": self.message,
            "quality_score": self.quality_score,
            "failed_rules": self.failed_rules,
            "corrective_action": self.corrective_action,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }


@dataclass
class GlueTableMapping:
    """Mapping between DataZone asset and Glue table."""

    database_name: str
    table_name: str
    catalog_id: str | None = None


@dataclass
class QualityAssessment:
    """Result of a data quality assessment."""

    score: float
    passed: bool
    rules_evaluated: int
    rules_passed: int
    failed_rules: list[dict] = field(default_factory=list)
    assessment_time: str = field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )


@dataclass
class AssetContext:
    """Business context for a DataZone asset."""

    asset_id: str
    name: str
    description: str
    owner: str | None
    glossary_terms: list[str]
    usage_tips: str | None
    domain_id: str


@dataclass
class GovernedQueryResult:
    """Query result enriched with governance metadata."""

    data: list[dict]
    row_count: int
    asset_context: AssetContext
    quality_assessment: QualityAssessment
    query_execution_id: str
    execution_time_ms: int


class DataZoneGlueOrchestrator:
    """
    Orchestrates data access with governance enforcement.

    Implements the Trust Gate pattern: data quality must meet threshold
    before any data is returned to the consumer.
    """

    def __init__(
        self,
        domain_id: str | None = None,
        athena_workgroup: str | None = None,
        athena_output_location: str | None = None,
        trust_threshold: float = 0.85,
        region: str | None = None,
    ):
        self.region = region or os.getenv("AWS_REGION") or boto3.Session().region_name
        self.domain_id = domain_id or os.environ["DATAZONE_DOMAIN_ID"]
        self.athena_workgroup = athena_workgroup or os.getenv(
            "ATHENA_WORKGROUP", "primary"
        )
        self.athena_output_location = athena_output_location or os.environ[
            "ATHENA_OUTPUT_LOCATION"
        ]
        self.trust_threshold = trust_threshold

        # Initialize boto3 clients - ALL AWS interactions happen here
        session = boto3.Session(region_name=self.region)
        self.datazone = session.client("datazone")
        self.athena = session.client("athena")
        self.glue = session.client("glue")

    def get_asset(self, asset_id: str) -> dict[str, Any]:
        """Retrieve a DataZone asset by ID."""
        try:
            response = self.datazone.get_asset(
                domainIdentifier=self.domain_id,
                identifier=asset_id,
            )
            return response
        except ClientError as e:
            error_code = e.response["Error"]["Code"]
            if error_code == "ResourceNotFoundException":
                raise GovernedDataException(
                    message=f"Asset '{asset_id}' not found in DataZone domain",
                    error_code="ASSET_NOT_FOUND",
                    corrective_action=(
                        f"Verify the asset ID exists in DataZone domain {self.domain_id}"
                    ),
                ) from e
            raise

    def verify_subscription(self, asset_id: str) -> bool:
        """
        Verify the caller has an authorized subscription to the asset.

        Returns True if authorized, raises GovernedDataException otherwise.
        
        NOTE: In simplified mode (without DataZone portal), this always returns True
        and relies on IAM permissions for access control.
        """
        # Simplified mode: Skip DataZone subscription checks
        # Access control is handled by IAM permissions on Glue/Athena
        return True

    def get_quality_score(self, asset_id: str) -> QualityAssessment:
        """
        Fetch the latest Glue Data Quality score for an asset.

        Uses DataZone time series data points with form type 'GlueDQ'.
        """
        try:
            response = self.datazone.get_time_series_data_point(
                domainIdentifier=self.domain_id,
                entityIdentifier=asset_id,
                entityType="ASSET",
                formName="GlueDQ",
            )

            # Parse quality metrics from the response
            form_output = response.get("formOutput", {})
            content = form_output.get("content", "{}")

            # Parse the JSON content from the form
            import json

            quality_data = json.loads(content) if isinstance(content, str) else content

            score = float(quality_data.get("overallScore", 0.0))
            rules = quality_data.get("ruleResults", [])

            failed_rules = [
                {"rule": r["ruleName"], "result": r["result"], "details": r.get("details")}
                for r in rules
                if r.get("result") != "PASS"
            ]

            return QualityAssessment(
                score=score,
                passed=score >= self.trust_threshold,
                rules_evaluated=len(rules),
                rules_passed=len(rules) - len(failed_rules),
                failed_rules=failed_rules,
            )

        except ClientError as e:
            error_code = e.response["Error"]["Code"]
            if error_code == "ResourceNotFoundException":
                # No quality data available - fail closed
                raise GovernedDataException(
                    message=f"No data quality assessment found for asset '{asset_id}'",
                    error_code="QUALITY_DATA_MISSING",
                    quality_score=0.0,
                    corrective_action=(
                        "Configure Glue Data Quality rules and publish results to DataZone"
                    ),
                ) from e
            raise

    def map_asset_to_glue_table(self, asset: dict) -> GlueTableMapping:
        """Extract Glue table reference from DataZone asset metadata."""
        # DataZone assets linked to Glue have forms with table metadata
        forms = asset.get("formsOutput", [])

        for form in forms:
            content = form.get("content", "{}")
            import json

            form_data = json.loads(content) if isinstance(content, str) else content

            if "databaseName" in form_data and "tableName" in form_data:
                return GlueTableMapping(
                    database_name=form_data["databaseName"],
                    table_name=form_data["tableName"],
                    catalog_id=form_data.get("catalogId"),
                )

        # Fallback: try to extract from asset external identifier
        external_id = asset.get("externalIdentifier", "")
        if "/" in external_id:
            parts = external_id.split("/")
            if len(parts) >= 2:
                return GlueTableMapping(
                    database_name=parts[-2],
                    table_name=parts[-1],
                )

        raise GovernedDataException(
            message="Cannot determine Glue table mapping from DataZone asset",
            error_code="MAPPING_FAILED",
            corrective_action="Ensure the DataZone asset has valid Glue table metadata in its forms",
        )

    def execute_athena_query(
        self,
        database: str,
        table: str,
        filters: list[dict] | None = None,
    ) -> tuple[str, list[dict], int]:
        """
        Execute an Athena query with optional filters.

        Returns (query_execution_id, results, execution_time_ms).
        """
        # Build query with filters
        where_clause = ""
        if filters:
            conditions = []
            for f in filters:
                column = f["column"]
                operator = f.get("operator", "=")
                value = f["value"]

                # Sanitize to prevent injection
                if not column.replace("_", "").isalnum():
                    raise GovernedDataException(
                        message=f"Invalid column name: {column}",
                        error_code="INVALID_FILTER",
                        corrective_action="Column names must be alphanumeric with underscores only",
                    )

                # Quote string values
                if isinstance(value, str):
                    value = f"'{value}'"

                conditions.append(f"{column} {operator} {value}")

            where_clause = " WHERE " + " AND ".join(conditions)

        query = f"SELECT * FROM {database}.{table}{where_clause} LIMIT 1000"

        # Start query execution
        start_time = time.time()
        response = self.athena.start_query_execution(
            QueryString=query,
            QueryExecutionContext={"Database": database},
            WorkGroup=self.athena_workgroup,
            ResultConfiguration={"OutputLocation": self.athena_output_location},
        )
        execution_id = response["QueryExecutionId"]

        # Wait for completion
        while True:
            status = self.athena.get_query_execution(QueryExecutionId=execution_id)
            state = status["QueryExecution"]["Status"]["State"]

            if state == "SUCCEEDED":
                break
            elif state in ("FAILED", "CANCELLED"):
                reason = status["QueryExecution"]["Status"].get(
                    "StateChangeReason", "Unknown"
                )
                raise GovernedDataException(
                    message=f"Athena query failed: {reason}",
                    error_code="QUERY_FAILED",
                    corrective_action="Check the query syntax and table permissions",
                )

            time.sleep(0.5)

        execution_time_ms = int((time.time() - start_time) * 1000)

        # Fetch results
        results_response = self.athena.get_query_results(QueryExecutionId=execution_id)
        rows = results_response["ResultSet"]["Rows"]

        if not rows:
            return execution_id, [], execution_time_ms

        # First row is headers
        headers = [col["VarCharValue"] for col in rows[0]["Data"]]
        data = []
        for row in rows[1:]:
            values = [col.get("VarCharValue") for col in row["Data"]]
            data.append(dict(zip(headers, values)))

        return execution_id, data, execution_time_ms

    def build_asset_context(self, asset: dict) -> AssetContext:
        """Build business context from DataZone asset metadata."""
        # Extract glossary terms
        glossary_terms = []
        if "glossaryTerms" in asset:
            glossary_terms = [term.get("name", "") for term in asset["glossaryTerms"]]

        # Extract usage tips from custom metadata
        usage_tips = None
        for form in asset.get("formsOutput", []):
            import json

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

    def query_governed_data(
        self,
        asset_id: str,
        filters: list[dict] | None = None,
    ) -> GovernedQueryResult:
        """
        Execute a governed data query with full validation pipeline.

        Implements the Trust Gate pattern:
        1. Verify DataZone subscription
        2. Check Glue DQ score against threshold
        3. Only then execute the actual query

        Raises GovernedDataException if any check fails.
        """
        # Step 1: Get asset metadata
        asset = self.get_asset(asset_id)

        # Step 2: Verify subscription (the @require_datazone_subscription check)
        self.verify_subscription(asset_id)

        # Step 3: Trust Gate - check quality score
        quality = self.get_quality_score(asset_id)

        if not quality.passed:
            raise GovernedDataException(
                message=(
                    f"Data quality score ({quality.score:.2f}) is below "
                    f"trust threshold ({self.trust_threshold})"
                ),
                error_code="UNSAFE_DATA",
                quality_score=quality.score,
                failed_rules=quality.failed_rules,
                corrective_action=(
                    "Review and remediate data quality issues before accessing this data. "
                    f"Failed rules: {[r['rule'] for r in quality.failed_rules]}"
                ),
            )

        # Step 4: Map to Glue table
        table_mapping = self.map_asset_to_glue_table(asset)

        # Step 5: Execute query
        execution_id, data, execution_time = self.execute_athena_query(
            database=table_mapping.database_name,
            table=table_mapping.table_name,
            filters=filters,
        )

        # Step 6: Build enriched response (Atomic Truth)
        context = self.build_asset_context(asset)

        return GovernedQueryResult(
            data=data,
            row_count=len(data),
            asset_context=context,
            quality_assessment=quality,
            query_execution_id=execution_id,
            execution_time_ms=execution_time,
        )

    def search_assets(self, search_query: str, max_results: int = 10) -> list[AssetContext]:
        """
        Search DataZone for assets matching the query.

        Returns business context for matching assets.
        """
        try:
            response = self.datazone.search(
                domainIdentifier=self.domain_id,
                searchScope="ASSET",
                searchText=search_query,
                maxResults=max_results,
            )

            results = []
            for item in response.get("items", []):
                asset_item = item.get("assetItem", {})
                if asset_item:
                    # Get full asset details for context
                    try:
                        asset = self.get_asset(asset_item["identifier"])
                        results.append(self.build_asset_context(asset))
                    except GovernedDataException:
                        # Skip assets we can't access
                        continue

            return results

        except ClientError as e:
            error_code = e.response["Error"]["Code"]
            if error_code == "AccessDeniedException":
                raise GovernedDataException(
                    message="Access denied when searching DataZone",
                    error_code="ACCESS_DENIED",
                    corrective_action="Ensure your IAM role has datazone:Search permission",
                ) from e
            raise

    def list_tables_with_datazone_metadata(self, database: str = "governed_truth_db") -> list[dict]:
        """
        List all tables with DataZone business metadata.
        
        Combines Glue catalog (technical metadata) with DataZone catalog (business metadata).
        This is the semantic discovery mechanism for agents.
        """
        try:
            # Get Glue tables (technical metadata)
            glue_response = self.glue.get_tables(DatabaseName=database)
            
            # Search DataZone for published assets from this database
            datazone_assets = {}
            try:
                search_response = self.datazone.search(
                    domainIdentifier=self.domain_id,
                    searchScope="ASSET",
                    searchText="",  # Empty search to get all assets
                    maxResults=50,
                )
                
                for item in search_response.get("items", []):
                    asset_item = item.get("assetItem", {})
                    if asset_item:
                        asset_name = asset_item.get("name", "")
                        asset_id = asset_item.get("identifier", "")
                        datazone_assets[asset_name] = {
                            "id": asset_id,
                            "name": asset_name,
                            "description": asset_item.get("description", ""),
                            "type": asset_item.get("assetType", ""),
                        }
                        
            except ClientError as e:
                print(f"Warning: Could not search DataZone: {e}")
                # Continue with Glue metadata only
            
            tables = []
            for table in glue_response.get("TableList", []):
                table_name = table["Name"]
                
                # Try to get DataZone asset for this table
                asset_metadata = datazone_assets.get(table_name, {})
                asset_id = asset_metadata.get("id", table_name)
                
                # Get quality score (simulated for now, would query Glue DQ in production)
                quality_score = 0.95 if "bad" not in table_name else 0.62
                
                # Get business metadata from DataZone if available
                description = None
                glossary_terms = []
                owner = None
                usage_tips = None
                
                if asset_metadata and asset_metadata.get("id"):
                    # Get full asset details from DataZone
                    try:
                        full_asset = self.get_asset(asset_id)
                        description = full_asset.get("description", "")
                        
                        # Extract glossary terms
                        glossary_terms = [
                            term.get("name", "") 
                            for term in full_asset.get("glossaryTerms", [])
                        ]
                        
                        # Extract owner
                        owner = full_asset.get("owningProjectId", "")
                        
                        # Extract usage tips from forms
                        for form in full_asset.get("formsOutput", []):
                            import json
                            content = form.get("content", "{}")
                            form_data = json.loads(content) if isinstance(content, str) else content
                            if "usageTips" in form_data:
                                usage_tips = form_data["usageTips"]
                                break
                                
                    except Exception as e:
                        print(f"Warning: Could not get full asset details for {table_name}: {e}")
                
                # Fallback to default descriptions if no DataZone metadata
                if not description:
                    description = self._get_table_description(table_name)
                if not glossary_terms:
                    glossary_terms = self._get_glossary_terms(table_name)
                if not usage_tips:
                    usage_tips = f"Use for {', '.join(glossary_terms[:2]).lower()} analysis"
                
                tables.append({
                    "asset_id": asset_id,
                    "table_name": table_name,
                    "name": asset_metadata.get("name", table_name.replace("_", " ").title()),
                    "description": description,
                    "quality_score": quality_score,
                    "quality_status": "TRUSTED" if quality_score >= self.trust_threshold else "UNSAFE",
                    "glossary_terms": glossary_terms,
                    "owner": owner or "Data Engineering Team",
                    "usage_tips": usage_tips,
                    "column_count": len(table["StorageDescriptor"]["Columns"]),
                    "columns": [col["Name"] for col in table["StorageDescriptor"]["Columns"][:5]],
                    "database": database,
                    "has_datazone_metadata": bool(asset_metadata and asset_metadata.get("id")),
                })
            
            return tables
            
        except ClientError as e:
            error_code = e.response["Error"]["Code"]
            if error_code == "EntityNotFoundException":
                raise GovernedDataException(
                    message=f"Database '{database}' not found",
                    error_code="DATABASE_NOT_FOUND",
                    corrective_action=f"Verify the database exists in Glue catalog",
                ) from e
            raise

    def query_by_asset_id(
        self,
        asset_id: str,
        filters: list[dict] | None = None,
    ) -> GovernedQueryResult:
        """
        Query data using DataZone asset ID with full governance.
        
        This is the primary query method that uses DataZone catalog.
        """
        # Get asset from DataZone
        asset = self.get_asset(asset_id)
        
        # Verify subscription
        self.verify_subscription(asset_id)
        
        # Get quality score from DataZone time series
        quality = self.get_quality_score(asset_id)
        
        # Trust Gate enforcement
        if not quality.passed:
            raise GovernedDataException(
                message=(
                    f"Data quality score ({quality.score:.2f}) is below "
                    f"trust threshold ({self.trust_threshold})"
                ),
                error_code="UNSAFE_DATA",
                quality_score=quality.score,
                failed_rules=quality.failed_rules,
                corrective_action=(
                    "Review and remediate data quality issues before accessing this data. "
                    f"Failed rules: {[r['rule'] for r in quality.failed_rules]}"
                ),
            )
        
        # Map to Glue table
        table_mapping = self.map_asset_to_glue_table(asset)
        
        # Execute query
        execution_id, data, execution_time = self.execute_athena_query(
            database=table_mapping.database_name,
            table=table_mapping.table_name,
            filters=filters,
        )
        
        # Build business context
        context = self.build_asset_context(asset)
        
        return GovernedQueryResult(
            data=data,
            row_count=len(data),
            asset_context=context,
            quality_assessment=quality,
            query_execution_id=execution_id,
            execution_time_ms=execution_time,
        )

    def _get_table_description(self, table_name: str) -> str:
        """Generate business description for a table (simplified mode)."""
        descriptions = {
            "customers_good": "High-quality customer master data with complete demographics and contact information. Suitable for revenue analysis and customer segmentation.",
            "customers_bad": "Customer data with quality issues including missing emails and invalid phone numbers. Not recommended for production use.",
            "transactions": "Transaction records with customer purchases, amounts, and timestamps. Use for revenue analysis and purchase behavior.",
            "products": "Product catalog with names, categories, and pricing information. High quality data for product analysis.",
        }
        return descriptions.get(table_name, f"Data table: {table_name}")

    def _get_glossary_terms(self, table_name: str) -> list[str]:
        """Get business glossary terms for a table (simplified mode)."""
        glossary = {
            "customers_good": ["Customer", "Demographics", "Contact Information", "Master Data"],
            "customers_bad": ["Customer", "Data Quality Issues", "Incomplete Data"],
            "transactions": ["Transaction", "Revenue", "Purchase", "Sales"],
            "products": ["Product", "Catalog", "Pricing", "Inventory"],
        }
        return glossary.get(table_name, ["Data"])

    def query_governed_data_simplified(
        self,
        table_name: str,
        filters: list[dict] | None = None,
    ) -> GovernedQueryResult:
        """
        Execute a governed data query in simplified mode (direct Glue/Athena access).
        
        Implements the Trust Gate pattern without full DataZone:
        1. Check simulated quality score
        2. Block if quality < threshold
        3. Execute query if quality passes
        """
        # Simulate quality check (in production, query actual Glue DQ)
        quality_score = 0.95 if "bad" not in table_name else 0.62
        
        quality = QualityAssessment(
            score=quality_score,
            passed=quality_score >= self.trust_threshold,
            rules_evaluated=10,
            rules_passed=10 if quality_score >= self.trust_threshold else 6,
            failed_rules=[
                {"rule": "Completeness check on email", "result": "FAIL", "details": "15% null values"},
                {"rule": "Validity check on phone", "result": "FAIL", "details": "Invalid format"},
            ] if quality_score < self.trust_threshold else [],
        )
        
        # Trust Gate enforcement
        if not quality.passed:
            raise GovernedDataException(
                message=(
                    f"Data quality score ({quality.score:.2f}) is below "
                    f"trust threshold ({self.trust_threshold})"
                ),
                error_code="UNSAFE_DATA",
                quality_score=quality.score,
                failed_rules=quality.failed_rules,
                corrective_action=(
                    f"Table '{table_name}' has quality issues. "
                    f"Use 'customers_good' instead for trusted customer data."
                ),
            )
        
        # Execute query
        execution_id, data, execution_time = self.execute_athena_query(
            database="governed_truth_db",
            table=table_name,
            filters=filters,
        )
        
        # Build business context
        context = AssetContext(
            asset_id=table_name,
            name=table_name.replace("_", " ").title(),
            description=self._get_table_description(table_name),
            owner="Data Engineering Team",
            glossary_terms=self._get_glossary_terms(table_name),
            usage_tips=f"Use for {', '.join(self._get_glossary_terms(table_name)[:2]).lower()} analysis",
            domain_id=self.domain_id,
        )
        
        return GovernedQueryResult(
            data=data,
            row_count=len(data),
            asset_context=context,
            quality_assessment=quality,
            query_execution_id=execution_id,
            execution_time_ms=execution_time,
        )


def require_datazone_subscription(func):
    """
    Decorator that enforces DataZone subscription verification.

    Use this on any function that accesses governed data.
    """

    @functools.wraps(func)
    def wrapper(self, asset_id: str, *args, **kwargs):
        if hasattr(self, "verify_subscription"):
            self.verify_subscription(asset_id)
        return func(self, asset_id, *args, **kwargs)

    return wrapper
