"""AWS DataZone implementation for business context and governance."""

import boto3
from typing import List, Dict, Optional
from datetime import datetime

from semantic_layer.backend.interfaces import IStructuredDataHandler
from semantic_layer.models.asset import StructuredAsset, ColumnMetadata
from semantic_layer.models.governance import QualityRuleResult


class DataZoneBusinessContextHandler:
    """AWS DataZone integration for business glossaries and governance."""
    
    def __init__(self, domain_id: str, region: str = "us-east-1"):
        self.datazone = boto3.client('datazone', region_name=region)
        self.domain_id = domain_id
        self.region = region
    
    def get_business_glossary(self, asset_id: str) -> Dict:
        """Get business glossary terms and definitions from DataZone."""
        try:
            # Search for asset in DataZone
            response = self.datazone.search(
                domainIdentifier=self.domain_id,
                searchScope='ASSET',
                searchText=asset_id,
                maxResults=10
            )
            
            if not response.get('items'):
                return {}
            
            # Get first matching asset
            asset = response['items'][0]
            asset_identifier = asset['assetItem']['identifier']
            
            # Get asset details including glossary terms
            asset_details = self.datazone.get_asset(
                domainIdentifier=self.domain_id,
                identifier=asset_identifier
            )
            
            # Extract glossary terms
            glossary_terms = []
            if 'glossaryTerms' in asset_details:
                for term in asset_details['glossaryTerms']:
                    glossary_terms.append({
                        'term': term['name'],
                        'definition': term.get('shortDescription', ''),
                        'long_definition': term.get('longDescription', ''),
                        'domain': term.get('domainId', self.domain_id)
                    })
            
            return {
                'asset_id': asset_identifier,
                'business_name': asset_details.get('name', ''),
                'business_description': asset_details.get('description', ''),
                'glossary_terms': glossary_terms,
                'owner': asset_details.get('owningProjectIdentifier', ''),
                'domain': self.domain_id
            }
            
        except Exception as e:
            print(f"Error getting business glossary from DataZone: {e}")
            return {}
    
    def get_asset_lineage(self, asset_id: str) -> Dict:
        """Get data lineage from DataZone."""
        try:
            # Search for asset
            response = self.datazone.search(
                domainIdentifier=self.domain_id,
                searchScope='ASSET',
                searchText=asset_id,
                maxResults=1
            )
            
            if not response.get('items'):
                return {'upstream': [], 'downstream': []}
            
            asset_identifier = response['items'][0]['assetItem']['identifier']
            
            # Get lineage (if available)
            # Note: DataZone lineage API may vary by version
            lineage = {
                'upstream': [],  # Assets this depends on
                'downstream': []  # Assets that depend on this
            }
            
            # TODO: Implement actual lineage retrieval when API is available
            
            return lineage
            
        except Exception as e:
            print(f"Error getting lineage from DataZone: {e}")
            return {'upstream': [], 'downstream': []}
    
    def check_subscription_access(self, asset_id: str, user_id: str) -> Dict:
        """Check if user has subscription access to asset."""
        try:
            # List subscriptions for the domain
            response = self.datazone.list_subscriptions(
                domainIdentifier=self.domain_id,
                maxResults=100
            )
            
            # Check if user has active subscription to this asset
            for subscription in response.get('items', []):
                if subscription.get('status') == 'GRANTED':
                    # Check if subscription covers this asset
                    subscribed_items = subscription.get('subscribedListings', [])
                    for item in subscribed_items:
                        if asset_id in item.get('id', ''):
                            return {
                                'has_access': True,
                                'subscription_id': subscription['id'],
                                'granted_date': subscription.get('createdAt'),
                                'expires_date': subscription.get('updatedAt')
                            }
            
            return {
                'has_access': False,
                'reason': 'No active subscription found',
                'corrective_action': 'Request subscription through DataZone portal'
            }
            
        except Exception as e:
            print(f"Error checking subscription access: {e}")
            return {
                'has_access': False,
                'reason': f'Error checking access: {str(e)}',
                'corrective_action': 'Contact DataZone administrator'
            }
    
    def search_business_assets(
        self,
        search_query: str,
        glossary_terms: Optional[List[str]] = None,
        max_results: int = 50
    ) -> List[Dict]:
        """Search DataZone catalog by business terms."""
        try:
            # Build search filters
            filters = []
            
            if glossary_terms:
                # Add glossary term filters
                for term in glossary_terms:
                    filters.append({
                        'attribute': 'glossaryTerms',
                        'value': term
                    })
            
            # Search DataZone
            response = self.datazone.search(
                domainIdentifier=self.domain_id,
                searchScope='ASSET',
                searchText=search_query,
                maxResults=max_results,
                filters=filters if filters else None
            )
            
            assets = []
            for item in response.get('items', []):
                asset_item = item.get('assetItem', {})
                assets.append({
                    'id': asset_item.get('identifier'),
                    'name': asset_item.get('name'),
                    'description': asset_item.get('description'),
                    'type': asset_item.get('typeName'),
                    'domain': self.domain_id,
                    'created_by': asset_item.get('createdBy'),
                    'created_at': asset_item.get('createdAt'),
                    'glossary_terms': asset_item.get('glossaryTerms', [])
                })
            
            return assets
            
        except Exception as e:
            print(f"Error searching DataZone assets: {e}")
            return []
    
    def get_data_quality_score(self, asset_id: str) -> Optional[float]:
        """Get data quality score from DataZone (if configured)."""
        try:
            # DataZone can integrate with Glue Data Quality
            # Get quality score from asset metadata
            response = self.datazone.search(
                domainIdentifier=self.domain_id,
                searchScope='ASSET',
                searchText=asset_id,
                maxResults=1
            )
            
            if not response.get('items'):
                return None
            
            asset_identifier = response['items'][0]['assetItem']['identifier']
            
            asset_details = self.datazone.get_asset(
                domainIdentifier=self.domain_id,
                identifier=asset_identifier
            )
            
            # Check for quality score in metadata
            metadata = asset_details.get('formsOutput', [])
            for form in metadata:
                if 'dataQualityScore' in form.get('content', {}):
                    return float(form['content']['dataQualityScore'])
            
            return None
            
        except Exception as e:
            print(f"Error getting quality score from DataZone: {e}")
            return None


class DataZoneEnhancedGlueHandler(IStructuredDataHandler):
    """Enhanced Glue handler with DataZone business context."""
    
    def __init__(
        self,
        catalog_id: Optional[str] = None,
        region: str = "us-east-1",
        datazone_domain_id: Optional[str] = None
    ):
        self.glue = boto3.client('glue', region_name=region)
        self.catalog_id = catalog_id or boto3.client('sts').get_caller_identity()['Account']
        self.region = region
        
        # Initialize DataZone handler if domain provided
        self.datazone_handler = None
        if datazone_domain_id:
            self.datazone_handler = DataZoneBusinessContextHandler(
                domain_id=datazone_domain_id,
                region=region
            )
    
    def search_assets(
        self,
        search_query: Optional[str] = None,
        glossary_terms: Optional[List[str]] = None,
        asset_types: Optional[List[str]] = None,
        max_results: int = 50
    ) -> List[StructuredAsset]:
        """Search with DataZone business context."""
        
        # If DataZone is configured, search there first
        if self.datazone_handler and glossary_terms:
            datazone_assets = self.datazone_handler.search_business_assets(
                search_query=search_query or "",
                glossary_terms=glossary_terms,
                max_results=max_results
            )
            
            # Convert DataZone assets to StructuredAssets
            assets = []
            for dz_asset in datazone_assets:
                # Get technical details from Glue
                try:
                    # Parse asset ID (format: database.table)
                    if '.' in dz_asset['id']:
                        database, table_name = dz_asset['id'].split('.', 1)
                        
                        glue_table = self.glue.get_table(
                            CatalogId=self.catalog_id,
                            DatabaseName=database,
                            Name=table_name
                        )
                        
                        # Merge Glue technical metadata with DataZone business context
                        asset = self._convert_table_to_asset(
                            glue_table['Table'],
                            database,
                            datazone_context=dz_asset
                        )
                        assets.append(asset)
                except Exception as e:
                    print(f"Error getting Glue table for {dz_asset['id']}: {e}")
                    continue
            
            return assets
        
        # Fallback to Glue-only search
        return self._search_glue_only(search_query, glossary_terms, asset_types, max_results)
    
    def get_asset(self, asset_id: str) -> StructuredAsset:
        """Get asset with DataZone business context."""
        # Parse asset_id (format: database.table)
        parts = asset_id.split('.')
        if len(parts) != 2:
            raise ValueError(f"Invalid asset_id format: {asset_id}")
        
        database, table_name = parts
        
        # Get from Glue
        response = self.glue.get_table(
            CatalogId=self.catalog_id,
            DatabaseName=database,
            Name=table_name
        )
        
        # Get DataZone business context if available
        datazone_context = None
        if self.datazone_handler:
            datazone_context = self.datazone_handler.get_business_glossary(asset_id)
        
        return self._convert_table_to_asset(
            response['Table'],
            database,
            datazone_context=datazone_context
        )
    
    def evaluate_quality_rules(self, asset_id: str) -> List[QualityRuleResult]:
        """Evaluate quality with DataZone score if available."""
        results = []
        
        # Get DataZone quality score if available
        if self.datazone_handler:
            quality_score = self.datazone_handler.get_data_quality_score(asset_id)
            if quality_score is not None:
                results.append(QualityRuleResult(
                    rule_name='DataZoneQualityScore',
                    rule_type='completeness',
                    passed=quality_score >= 0.85,
                    score=quality_score,
                    severity='INFO',
                    message=f'DataZone quality score: {quality_score:.2f}'
                ))
        
        # Add Glue Data Quality rules
        # TODO: Implement Glue DQ integration
        
        # Default if no rules configured
        if not results:
            results.append(QualityRuleResult(
                rule_name='DefaultQuality',
                rule_type='completeness',
                passed=True,
                score=1.0,
                severity='INFO',
                message='No quality rules configured'
            ))
        
        return results
    
    def get_query_template(
        self,
        asset_id: str,
        columns: Optional[List[str]] = None,
        filters: Optional[List[Dict]] = None
    ) -> Dict:
        """Generate SQL template."""
        parts = asset_id.split('.')
        if len(parts) != 2:
            raise ValueError(f"Invalid asset_id format: {asset_id}")
        
        database, table_name = parts
        
        # Build SELECT clause
        select_clause = ", ".join(columns) if columns else "*"
        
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
    
    def get_foreign_keys(self, asset_id: str) -> List:
        """Get foreign keys (Glue doesn't store these directly)."""
        return []
    
    def _search_glue_only(
        self,
        search_query: Optional[str],
        glossary_terms: Optional[List[str]],
        asset_types: Optional[List[str]],
        max_results: int
    ) -> List[StructuredAsset]:
        """Fallback to Glue-only search."""
        assets = []
        
        try:
            databases = self.glue.get_databases(CatalogId=self.catalog_id)
            
            for db in databases.get('DatabaseList', []):
                tables_response = self.glue.get_tables(
                    CatalogId=self.catalog_id,
                    DatabaseName=db['Name']
                )
                
                for table in tables_response.get('TableList', []):
                    if search_query and not self._matches_query(table, search_query):
                        continue
                    
                    asset = self._convert_table_to_asset(table, db['Name'])
                    assets.append(asset)
                    
                    if len(assets) >= max_results:
                        return assets
        except Exception as e:
            print(f"Error searching Glue assets: {e}")
        
        return assets
    
    def _matches_query(self, table: Dict, query: str) -> bool:
        """Check if table matches search query."""
        query_lower = query.lower()
        
        if query_lower in table.get('Name', '').lower():
            return True
        
        if 'Description' in table and query_lower in table['Description'].lower():
            return True
        
        if 'Parameters' in table:
            for value in table['Parameters'].values():
                if query_lower in str(value).lower():
                    return True
        
        return False
    
    def _convert_table_to_asset(
        self,
        table: Dict,
        database: str,
        datazone_context: Optional[Dict] = None
    ) -> StructuredAsset:
        """Convert Glue table to StructuredAsset with DataZone context."""
        columns = []
        storage_desc = table.get('StorageDescriptor', {})
        
        for col in storage_desc.get('Columns', []):
            columns.append(ColumnMetadata(
                name=col['Name'],
                data_type=col['Type'],
                is_nullable=True,
                is_primary_key=False,
                is_foreign_key=False,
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
        
        # Use DataZone business context if available
        if datazone_context:
            name = datazone_context.get('business_name', table['Name'])
            description = datazone_context.get('business_description', table.get('Description', ''))
            glossary_terms = [t['term'] for t in datazone_context.get('glossary_terms', [])]
            owner = datazone_context.get('owner', table.get('Owner', 'unknown'))
        else:
            name = table['Name']
            description = table.get('Description', '')
            glossary_terms = self._extract_glossary_terms(table)
            owner = table.get('Owner', 'unknown')
        
        created_at = table.get('CreateTime', datetime.now())
        updated_at = table.get('UpdateTime', datetime.now())
        
        return StructuredAsset(
            id=f"{database}.{table['Name']}",
            name=name,
            description=description,
            database=database,
            schema_name=None,
            columns=columns,
            glossary_terms=glossary_terms,
            owner=owner,
            tags=table.get('Parameters', {}),
            created_at=created_at.isoformat() if hasattr(created_at, 'isoformat') else str(created_at),
            updated_at=updated_at.isoformat() if hasattr(updated_at, 'isoformat') else str(updated_at)
        )
    
    def _extract_glossary_terms(self, table: Dict) -> List[str]:
        """Extract glossary terms from table metadata."""
        terms = []
        
        params = table.get('Parameters', {})
        if 'glossary_terms' in params:
            terms = params['glossary_terms'].split(',')
        
        return [t.strip() for t in terms]
