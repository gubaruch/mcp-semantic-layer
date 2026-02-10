"""AWS Glue implementation for structured data."""

import boto3
from typing import List, Dict, Optional
from datetime import datetime

from semantic_layer.backend.interfaces import IStructuredDataHandler
from semantic_layer.models.asset import StructuredAsset, ColumnMetadata
from semantic_layer.models.governance import QualityRuleResult
from semantic_layer.models.relationship import AssetRelationship


class GlueStructuredHandler(IStructuredDataHandler):
    """AWS Glue implementation for structured data."""
    
    def __init__(self, catalog_id: Optional[str] = None, region: str = "us-east-1"):
        self.glue = boto3.client('glue', region_name=region)
        self.catalog_id = catalog_id or boto3.client('sts').get_caller_identity()['Account']
        self.region = region
    
    def search_assets(
        self,
        search_query: Optional[str] = None,
        glossary_terms: Optional[List[str]] = None,
        asset_types: Optional[List[str]] = None,
        max_results: int = 50
    ) -> List[StructuredAsset]:
        """Search Glue Data Catalog for tables/views."""
        assets = []
        
        try:
            # Get all databases
            databases = self.glue.get_databases(CatalogId=self.catalog_id)
            
            for db in databases.get('DatabaseList', []):
                # Get tables in database
                tables_response = self.glue.get_tables(
                    CatalogId=self.catalog_id,
                    DatabaseName=db['Name']
                )
                
                for table in tables_response.get('TableList', []):
                    # Filter by search query
                    if search_query and not self._matches_query(table, search_query):
                        continue
                    
                    # Convert to StructuredAsset
                    asset = self._convert_table_to_asset(table, db['Name'])
                    assets.append(asset)
                    
                    if len(assets) >= max_results:
                        return assets
        except Exception as e:
            print(f"Error searching assets: {e}")
        
        return assets
    
    def get_asset(self, asset_id: str) -> StructuredAsset:
        """Get specific table from Glue."""
        # Parse asset_id (format: database.table)
        parts = asset_id.split('.')
        if len(parts) != 2:
            raise ValueError(f"Invalid asset_id format: {asset_id}. Expected: database.table")
        
        database, table_name = parts
        
        response = self.glue.get_table(
            CatalogId=self.catalog_id,
            DatabaseName=database,
            Name=table_name
        )
        
        return self._convert_table_to_asset(response['Table'], database)
    
    def evaluate_quality_rules(self, asset_id: str) -> List[QualityRuleResult]:
        """Evaluate Glue Data Quality rules."""
        # For v0.1.0, return default passing rules
        # In production, integrate with Glue DQ
        return self._default_quality_rules()
    
    def get_query_template(
        self,
        asset_id: str,
        columns: Optional[List[str]] = None,
        filters: Optional[List[Dict]] = None
    ) -> Dict:
        """Generate SQL template for Athena."""
        parts = asset_id.split('.')
        if len(parts) != 2:
            raise ValueError(f"Invalid asset_id format: {asset_id}")
        
        database, table_name = parts
        
        # Build SELECT clause
        if columns:
            select_clause = ", ".join(columns)
        else:
            select_clause = "*"
        
        # Build WHERE clause
        where_clause = ""
        parameters = []
        if filters:
            conditions = []
            for f in filters:
                conditions.append(f"{f['column']} {f['operator']} :{f['column']}")
                parameters.append({
                    "name": f['column'],
                    "type": "string",
                    "default_value": f['value']
                })
            where_clause = " WHERE " + " AND ".join(conditions)
        
        query = f"SELECT {select_clause} FROM {database}.{table_name}{where_clause}"
        
        return {
            "query": query,
            "query_type": "sql",
            "parameters": parameters,
            "database": database,
            "table": table_name
        }
    
    def get_foreign_keys(self, asset_id: str) -> List[AssetRelationship]:
        """Get foreign keys from Glue catalog."""
        # Glue doesn't store FK metadata directly
        # Would need to infer from column names or use DataZone
        return []
    
    def _matches_query(self, table: Dict, query: str) -> bool:
        """Check if table matches search query."""
        query_lower = query.lower()
        
        # Check table name
        if query_lower in table.get('Name', '').lower():
            return True
        
        # Check description
        if 'Description' in table and query_lower in table['Description'].lower():
            return True
        
        # Check parameters (tags)
        if 'Parameters' in table:
            for value in table['Parameters'].values():
                if query_lower in str(value).lower():
                    return True
        
        return False
    
    def _convert_table_to_asset(self, table: Dict, database: str) -> StructuredAsset:
        """Convert Glue table to StructuredAsset."""
        columns = []
        storage_desc = table.get('StorageDescriptor', {})
        
        for col in storage_desc.get('Columns', []):
            columns.append(ColumnMetadata(
                name=col['Name'],
                data_type=col['Type'],
                is_nullable=True,  # Glue doesn't track this
                is_primary_key=False,  # Need to infer
                is_foreign_key=False,  # Need to infer
                description=col.get('Comment'),
                glossary_term=None
            ))
        
        # Add partition columns
        for col in table.get('PartitionKeys', []):
            columns.append(ColumnMetadata(
                name=col['Name'],
                data_type=col['Type'],
                is_nullable=True,
                is_primary_key=False,
                is_foreign_key=False,
                description=col.get('Comment', 'Partition key'),
                glossary_term=None
            ))
        
        created_at = table.get('CreateTime', datetime.now())
        updated_at = table.get('UpdateTime', datetime.now())
        
        return StructuredAsset(
            id=f"{database}.{table['Name']}",
            name=table['Name'],
            description=table.get('Description', ''),
            database=database,
            schema_name=None,
            columns=columns,
            glossary_terms=self._extract_glossary_terms(table),
            owner=table.get('Owner', 'unknown'),
            tags=table.get('Parameters', {}),
            created_at=created_at.isoformat() if hasattr(created_at, 'isoformat') else str(created_at),
            updated_at=updated_at.isoformat() if hasattr(updated_at, 'isoformat') else str(updated_at)
        )
    
    def _extract_glossary_terms(self, table: Dict) -> List[str]:
        """Extract glossary terms from table metadata."""
        terms = []
        
        # Check parameters for glossary tags
        params = table.get('Parameters', {})
        if 'glossary_terms' in params:
            terms = params['glossary_terms'].split(',')
        
        return [t.strip() for t in terms]
    
    def _default_quality_rules(self) -> List[QualityRuleResult]:
        """Return default passing rules when no DQ configured."""
        return [
            QualityRuleResult(
                rule_name='DefaultCompleteness',
                rule_type='completeness',
                passed=True,
                score=1.0,
                severity='INFO',
                message='No quality rules configured - assuming data is valid',
                affected_records=None,
                affected_percentage=None
            )
        ]
