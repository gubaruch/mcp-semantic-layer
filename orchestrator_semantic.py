"""
Semantic Layer Orchestrator: Provides business context and governance metadata.

This module implements the semantic layer pattern - it provides business metadata,
quality assessments, and governance decisions, but does NOT execute queries.

Query execution is delegated to AWS data processing MCP servers (Athena, etc.).
"""

import os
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
class QualityAssessment:
    """Result of a data quality assessment."""

    score: float
    passed: bool
    trust_threshold: float
    rules_evaluated: int
    rules_passed: int
    failed_rules: list[dict] = field(default_factory=list)
    assessment_time: str = field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )


@dataclass
class AssetMetadata:
    """Business metadata for a data asset."""

    asset_id: str
    table_name: str
    name: str
    description: str
    owner: str
    glossary_terms: list[str]
    usage_tips: str
    database: str
    columns: list[str]
    quality_assessment: QualityAssessment
    has_datazone_metadata: bool


@dataclass
class QueryTemplate:
    """SQL query template for an asset."""

    asset_id: str
    database: str
    table: str
    suggested_query: str
    available_columns: list[dict]
    sample_filters: list[dict]


class SemanticLayerOrchestrator:
    """
    Semantic Layer: Provides business context and governance metadata.
    
    Responsibilities:
    - Discover assets by business terms (DataZone catalog)
    - Provide business metadata (descriptions, glossary, owners)
    - Assess data quality (Trust Gate)
    - Generate SQL templates (but NOT execute them)
    
    Does NOT:
    - Execute queries (use AWS data processing MCP server)
    - Return actual data (only metadata and templates)
    """

    def __init__(
        self,
        domain_id: str | None = None,
        trust_threshold: float = 0.85,
        region: str | None = None,
    ):
        self.region = region or os.getenv("AWS_REGION") or boto3.Session().region_name
        self.domain_id = domain_id or os.environ["DATAZONE_DOMAIN_ID"]
        self.trust_threshold = trust_threshold

        # Initialize boto3 clients for metadata only
        session = boto3.Session(region_name=self.region)
        self.datazone = session.client("datazone")
        self.glue = session.client("glue")

    def discover_assets(
        self,
        search_query: str = "",
        database: str = "governed_truth_db",
    ) -> list[AssetMetadata]:
        """
        Discover data assets by business terms.
        
        Returns business metadata with quality assessments.
        Agent uses this to understand what data is available.
        """
        try:
            # Get Glue tables (technical metadata)
            glue_response = self.glue.get_tables(DatabaseName=database)
            
            # Search DataZone for business metadata
            datazone_assets = {}
            try:
                search_response = self.datazone.search(
                    domainIdentifier=self.domain_id,
                    searchScope="ASSET",
                    searchText=search_query,
                    maxResults=50,
                )
                
                for item in search_response.get("items", []):
                    asset_item = item.get("assetItem", {})
                    if asset_item:
                        asset_name = asset_item.get("name", "")
                        datazone_assets[asset_name] = {
                            "id": asset_item.get("identifier", ""),
                            "name": asset_name,
                            "description": asset_item.get("description", ""),
                        }
                        
            except ClientError as e:
                print(f"Warning: Could not search DataZone: {e}")
            
            assets = []
            for table in glue_response.get("TableList", []):
                table_name = table["Name"]
                
                # Get DataZone metadata if available
                dz_metadata = datazone_assets.get(table_name, {})
                asset_id = dz_metadata.get("id", table_name)
                
                # Get quality assessment
                quality = self._assess_quality(asset_id, table_name)
                
                # Get business metadata
                metadata = self._get_business_metadata(
                    asset_id=asset_id,
                    table_name=table_name,
                    table=table,
                    dz_metadata=dz_metadata,
                    database=database,
                    quality=quality,
                )
                
                assets.append(metadata)
            
            return assets
            
        except ClientError as e:
            error_code = e.response["Error"]["Code"]
            if error_code == "EntityNotFoundException":
                raise GovernedDataException(
                    message=f"Database '{database}' not found",
                    error_code="DATABASE_NOT_FOUND",
                    corrective_action=f"Verify the database exists in Glue catalog",
                ) from e
            raise

    def get_asset_metadata(self, asset_id: str) -> AssetMetadata:
        """
        Get full business metadata for a specific asset.
        
        Includes quality assessment and Trust Gate decision.
        """
        # Check if this is a table name (fallback mode) or DataZone asset ID
        try:
            # Try DataZone first
            asset = self.datazone.get_asset(
                domainIdentifier=self.domain_id,
                identifier=asset_id,
            )
            
            # Extract table mapping
            table_name = self._extract_table_name(asset)
            database = self._extract_database_name(asset)
            
        except ClientError as e:
            # Fallback: treat asset_id as table name
            table_name = asset_id
            database = "governed_truth_db"
        
        # Get Glue table for technical metadata
        try:
            glue_table = self.glue.get_table(
                DatabaseName=database,
                Name=table_name,
            )
        except ClientError as e:
            error_code = e.response["Error"]["Code"]
            if error_code == "EntityNotFoundException":
                raise GovernedDataException(
                    message=f"Table '{table_name}' not found in database '{database}'",
                    error_code="TABLE_NOT_FOUND",
                    corrective_action="Verify the table exists in Glue catalog",
                ) from e
            raise
        
        # Assess quality
        quality = self._assess_quality(asset_id, table_name)
        
        # Build metadata
        return self._get_business_metadata(
            asset_id=asset_id,
            table_name=table_name,
            table=glue_table["Table"],
            dz_metadata={
                "id": asset_id,
                "name": table_name.replace("_", " ").title(),
                "description": self._get_default_description(table_name),
            },
            database=database,
            quality=quality,
        )

    def get_query_template(self, asset_id: str) -> QueryTemplate:
        """
        Generate SQL query template for an asset.
        
        Returns template that agent can use with AWS data processing MCP server.
        Does NOT execute the query.
        """
        metadata = self.get_asset_metadata(asset_id)
        
        # Get column details from Glue
        glue_table = self.glue.get_table(
            DatabaseName=metadata.database,
            Name=metadata.table_name,
        )
        
        columns = [
            {
                "name": col["Name"],
                "type": col["Type"],
                "comment": col.get("Comment", ""),
            }
            for col in glue_table["Table"]["StorageDescriptor"]["Columns"]
        ]
        
        # Generate suggested query
        column_list = ", ".join([col["name"] for col in columns[:10]])
        suggested_query = f"SELECT {column_list} FROM {metadata.database}.{metadata.table_name} LIMIT 100"
        
        # Generate sample filters
        sample_filters = [
            {
                "example": f"WHERE {columns[0]['name']} = 'value'",
                "description": f"Filter by {columns[0]['name']}",
            }
        ] if columns else []
        
        return QueryTemplate(
            asset_id=asset_id,
            database=metadata.database,
            table=metadata.table_name,
            suggested_query=suggested_query,
            available_columns=columns,
            sample_filters=sample_filters,
        )

    def validate_query_access(self, asset_id: str) -> dict[str, Any]:
        """
        Validate if query access should be allowed (Trust Gate).
        
        Returns governance decision without executing query.
        Agent checks this before calling AWS data processing MCP.
        """
        metadata = self.get_asset_metadata(asset_id)
        quality = metadata.quality_assessment
        
        if not quality.passed:
            return {
                "allowed": False,
                "reason": "UNSAFE_DATA",
                "quality_score": quality.score,
                "trust_threshold": quality.trust_threshold,
                "failed_rules": quality.failed_rules,
                "corrective_action": (
                    f"Data quality score ({quality.score:.2f}) is below "
                    f"trust threshold ({quality.trust_threshold}). "
                    f"Use a different asset with higher quality."
                ),
            }
        
        return {
            "allowed": True,
            "quality_score": quality.score,
            "trust_threshold": quality.trust_threshold,
            "message": "Data quality meets trust threshold. Safe to query.",
        }

    # Private helper methods

    def _assess_quality(self, asset_id: str, table_name: str) -> QualityAssessment:
        """
        Assess data quality for an asset.
        
        In production, this would query Glue Data Quality or DataZone time series.
        For now, simulated based on table name.
        """
        # Simulate quality score (in production, query actual Glue DQ)
        quality_score = 0.95 if "bad" not in table_name else 0.62
        
        failed_rules = []
        if quality_score < self.trust_threshold:
            failed_rules = [
                {
                    "rule": "Completeness check on email",
                    "result": "FAIL",
                    "details": "15% null values",
                },
                {
                    "rule": "Validity check on phone",
                    "result": "FAIL",
                    "details": "Invalid format",
                },
            ]
        
        return QualityAssessment(
            score=quality_score,
            passed=quality_score >= self.trust_threshold,
            trust_threshold=self.trust_threshold,
            rules_evaluated=10,
            rules_passed=10 if quality_score >= self.trust_threshold else 8,
            failed_rules=failed_rules,
        )

    def _get_business_metadata(
        self,
        asset_id: str,
        table_name: str,
        table: dict,
        dz_metadata: dict,
        database: str,
        quality: QualityAssessment,
    ) -> AssetMetadata:
        """Build complete business metadata for an asset."""
        
        # Get business context from DataZone or fallback
        if dz_metadata and dz_metadata.get("id"):
            try:
                full_asset = self.datazone.get_asset(
                    domainIdentifier=self.domain_id,
                    identifier=asset_id,
                )
                description = full_asset.get("description", "")
                glossary_terms = [
                    term.get("name", "")
                    for term in full_asset.get("glossaryTerms", [])
                ]
                owner = full_asset.get("owningProjectId", "")
            except:
                description = self._get_default_description(table_name)
                glossary_terms = self._get_default_glossary(table_name)
                owner = "Data Engineering Team"
        else:
            description = self._get_default_description(table_name)
            glossary_terms = self._get_default_glossary(table_name)
            owner = "Data Engineering Team"
        
        # Get columns
        columns = [col["Name"] for col in table["StorageDescriptor"]["Columns"]]
        
        # Generate usage tips
        usage_tips = f"Use for {', '.join(glossary_terms[:2]).lower()} analysis. Quality score: {quality.score:.2f}"
        
        return AssetMetadata(
            asset_id=asset_id,
            table_name=table_name,
            name=dz_metadata.get("name", table_name.replace("_", " ").title()),
            description=description,
            owner=owner,
            glossary_terms=glossary_terms,
            usage_tips=usage_tips,
            database=database,
            columns=columns[:10],  # First 10 columns
            quality_assessment=quality,
            has_datazone_metadata=bool(dz_metadata and dz_metadata.get("id")),
        )

    def _extract_table_name(self, asset: dict) -> str:
        """Extract table name from DataZone asset."""
        # Try forms first
        for form in asset.get("formsOutput", []):
            import json
            content = form.get("content", "{}")
            form_data = json.loads(content) if isinstance(content, str) else content
            if "tableName" in form_data:
                return form_data["tableName"]
        
        # Fallback to external identifier
        external_id = asset.get("externalIdentifier", "")
        if "/" in external_id:
            return external_id.split("/")[-1]
        
        return asset.get("name", "")

    def _extract_database_name(self, asset: dict) -> str:
        """Extract database name from DataZone asset."""
        for form in asset.get("formsOutput", []):
            import json
            content = form.get("content", "{}")
            form_data = json.loads(content) if isinstance(content, str) else content
            if "databaseName" in form_data:
                return form_data["databaseName"]
        
        return "governed_truth_db"

    def _get_default_description(self, table_name: str) -> str:
        """Default descriptions for tables."""
        descriptions = {
            "customers_good": "High-quality customer master data with complete demographics and contact information. Suitable for revenue analysis and customer segmentation.",
            "customers_bad": "Customer data with quality issues including missing emails and invalid phone numbers. Not recommended for production use.",
            "transactions": "Transaction records with customer purchases, amounts, and timestamps. Use for revenue analysis and purchase behavior.",
            "products": "Product catalog with names, categories, and pricing information. High quality data for product analysis.",
        }
        return descriptions.get(table_name, f"Data table: {table_name}")

    def _get_default_glossary(self, table_name: str) -> list[str]:
        """Default glossary terms for tables."""
        glossary = {
            "customers_good": ["Customer", "Demographics", "Contact Information", "Master Data"],
            "customers_bad": ["Customer", "Data Quality Issues", "Incomplete Data"],
            "transactions": ["Transaction", "Revenue", "Purchase", "Sales"],
            "products": ["Product", "Catalog", "Pricing", "Inventory"],
        }
        return glossary.get(table_name, ["Data"])
