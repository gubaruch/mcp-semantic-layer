"""AI-powered metadata generation using Amazon Bedrock."""

import json
import boto3
from typing import Dict, List, Optional
from datetime import datetime


class AIMetadataGenerator:
    """
    Generate metadata automatically using AI.
    
    Inspired by Google Dataplex's AI-generated metadata and
    Databricks' AI-assisted authoring.
    """
    
    def __init__(
        self,
        bedrock_client=None,
        model_id: str = "anthropic.claude-3-sonnet-20240229-v1:0",
        region: str = "us-east-1"
    ):
        self.bedrock = bedrock_client or boto3.client('bedrock-runtime', region_name=region)
        self.model_id = model_id
    
    def generate_column_description(
        self,
        column_name: str,
        data_type: str,
        data_profile: Optional[Dict] = None,
        table_context: Optional[str] = None
    ) -> str:
        """
        Generate human-readable description for a column.
        
        Args:
            column_name: Name of the column
            data_type: Data type (STRING, INTEGER, etc.)
            data_profile: Statistics about the data (optional)
            table_context: Context about the table (optional)
        
        Returns:
            AI-generated description
        """
        prompt = self._build_column_description_prompt(
            column_name, data_type, data_profile, table_context
        )
        
        return self._invoke_bedrock(prompt)
    
    def generate_table_description(
        self,
        table_name: str,
        columns: List[Dict],
        sample_data: Optional[List[Dict]] = None
    ) -> str:
        """
        Generate human-readable description for a table.
        
        Args:
            table_name: Name of the table
            columns: List of column metadata
            sample_data: Sample rows (optional)
        
        Returns:
            AI-generated description
        """
        prompt = self._build_table_description_prompt(
            table_name, columns, sample_data
        )
        
        return self._invoke_bedrock(prompt)
    
    def generate_llm_instructions(
        self,
        asset_name: str,
        asset_type: str,
        columns: List[Dict],
        business_context: Optional[str] = None
    ) -> str:
        """
        Generate LLM instructions for AI agents.
        
        Inspired by Databricks' semantic metadata for AI agents.
        
        Args:
            asset_name: Name of the asset
            asset_type: Type (table, view, etc.)
            columns: Column metadata
            business_context: Business context (optional)
        
        Returns:
            Instructions for LLM on how to use this asset
        """
        prompt = f"""Generate clear instructions for an AI agent on how to use this data asset.

Asset: {asset_name}
Type: {asset_type}
Columns: {json.dumps(columns, indent=2)}
Business Context: {business_context or 'Not provided'}

Generate instructions that include:
1. What this data represents
2. When to use it
3. Important considerations (filters, aggregations, etc.)
4. Common use cases
5. What NOT to do

Keep it concise and actionable. Format as plain text."""

        return self._invoke_bedrock(prompt)
    
    def generate_verified_queries(
        self,
        asset_name: str,
        columns: List[Dict],
        common_questions: Optional[List[str]] = None
    ) -> List[str]:
        """
        Generate example queries that are verified to work.
        
        Args:
            asset_name: Name of the asset
            columns: Column metadata
            common_questions: Common business questions (optional)
        
        Returns:
            List of example natural language queries
        """
        prompt = f"""Generate 5 example natural language queries for this data asset.

Asset: {asset_name}
Columns: {json.dumps([c['name'] for c in columns])}
Common Questions: {common_questions or 'Generate typical business questions'}

Generate queries that:
1. Are clear and business-friendly
2. Cover different use cases
3. Use proper business terminology
4. Are realistic and useful

Return as JSON array of strings."""

        response = self._invoke_bedrock(prompt)
        
        try:
            # Extract JSON from response
            if '[' in response and ']' in response:
                start = response.index('[')
                end = response.rindex(']') + 1
                return json.loads(response[start:end])
        except:
            pass
        
        # Fallback: split by newlines
        return [q.strip('- ').strip() for q in response.split('\n') if q.strip()][:5]
    
    def suggest_glossary_terms(
        self,
        column_name: str,
        data_type: str,
        data_profile: Optional[Dict] = None,
        existing_glossary: Optional[List[str]] = None
    ) -> List[str]:
        """
        Suggest glossary terms for a column.
        
        Args:
            column_name: Name of the column
            data_type: Data type
            data_profile: Data statistics (optional)
            existing_glossary: Existing glossary terms (optional)
        
        Returns:
            List of suggested glossary terms
        """
        prompt = f"""Suggest business glossary terms for this column.

Column: {column_name}
Type: {data_type}
Profile: {json.dumps(data_profile) if data_profile else 'Not available'}
Existing Glossary: {existing_glossary or 'None'}

Suggest 2-3 relevant business terms that describe this column.
Return as JSON array of strings."""

        response = self._invoke_bedrock(prompt)
        
        try:
            if '[' in response and ']' in response:
                start = response.index('[')
                end = response.rindex(']') + 1
                return json.loads(response[start:end])
        except:
            pass
        
        return []
    
    def infer_metrics(
        self,
        table_name: str,
        columns: List[Dict]
    ) -> List[Dict]:
        """
        Infer potential metrics from numeric columns.
        
        Inspired by Databricks' auto-generation.
        
        Args:
            table_name: Name of the table
            columns: Column metadata
        
        Returns:
            List of metric definitions
        """
        numeric_columns = [
            c for c in columns 
            if c.get('data_type', '').upper() in ['INTEGER', 'BIGINT', 'DECIMAL', 'DOUBLE', 'FLOAT', 'NUMERIC']
        ]
        
        if not numeric_columns:
            return []
        
        prompt = f"""Analyze these numeric columns and suggest business metrics.

Table: {table_name}
Numeric Columns: {json.dumps(numeric_columns, indent=2)}

For each column, suggest:
1. Metric name (business-friendly)
2. Aggregation method (SUM, AVG, COUNT, MIN, MAX)
3. Description
4. When to use it

Return as JSON array of objects with: name, expression, aggregation, description"""

        response = self._invoke_bedrock(prompt)
        
        try:
            if '[' in response and ']' in response:
                start = response.index('[')
                end = response.rindex(']') + 1
                return json.loads(response[start:end])
        except:
            pass
        
        # Fallback: simple heuristics
        metrics = []
        for col in numeric_columns:
            col_name = col['name']
            
            # Amount/revenue columns -> SUM
            if any(term in col_name.lower() for term in ['amount', 'revenue', 'sales', 'total', 'price']):
                metrics.append({
                    'name': f"total_{col_name}",
                    'expression': f"SUM({col_name})",
                    'aggregation': 'SUM',
                    'description': f"Total {col_name} across all records"
                })
            
            # Count columns -> SUM
            elif 'count' in col_name.lower():
                metrics.append({
                    'name': f"total_{col_name}",
                    'expression': f"SUM({col_name})",
                    'aggregation': 'SUM',
                    'description': f"Total {col_name}"
                })
            
            # Other numeric -> AVG
            else:
                metrics.append({
                    'name': f"avg_{col_name}",
                    'expression': f"AVG({col_name})",
                    'aggregation': 'AVG',
                    'description': f"Average {col_name}"
                })
        
        return metrics[:5]  # Limit to 5 metrics
    
    def infer_dimensions(
        self,
        table_name: str,
        columns: List[Dict]
    ) -> List[Dict]:
        """
        Infer potential dimensions from categorical columns.
        
        Args:
            table_name: Name of the table
            columns: Column metadata
        
        Returns:
            List of dimension definitions
        """
        categorical_columns = [
            c for c in columns 
            if c.get('data_type', '').upper() in ['STRING', 'VARCHAR', 'CHAR', 'DATE', 'TIMESTAMP']
        ]
        
        dimensions = []
        for col in categorical_columns:
            col_name = col['name']
            
            # Skip ID columns
            if col_name.lower().endswith('_id') or col_name.lower() == 'id':
                continue
            
            dimensions.append({
                'name': col_name,
                'type': 'categorical' if 'DATE' not in col.get('data_type', '').upper() else 'temporal',
                'description': f"Dimension for grouping by {col_name}",
                'hierarchy': self._infer_hierarchy(col_name)
            })
        
        return dimensions
    
    def _infer_hierarchy(self, column_name: str) -> Optional[List[str]]:
        """Infer dimension hierarchy from column name."""
        name_lower = column_name.lower()
        
        # Geographic hierarchies
        if 'country' in name_lower:
            return ['country', 'region', 'city']
        elif 'region' in name_lower:
            return ['region', 'city']
        elif 'state' in name_lower:
            return ['state', 'city']
        
        # Time hierarchies
        elif 'date' in name_lower or 'time' in name_lower:
            return ['year', 'quarter', 'month', 'day']
        
        # Product hierarchies
        elif 'product' in name_lower:
            return ['category', 'subcategory', 'product']
        
        return None
    
    def _build_column_description_prompt(
        self,
        column_name: str,
        data_type: str,
        data_profile: Optional[Dict],
        table_context: Optional[str]
    ) -> str:
        """Build prompt for column description generation."""
        prompt = f"""Generate a clear, concise description for this database column.

Column Name: {column_name}
Data Type: {data_type}
"""
        
        if data_profile:
            prompt += f"\nData Profile:\n{json.dumps(data_profile, indent=2)}\n"
        
        if table_context:
            prompt += f"\nTable Context: {table_context}\n"
        
        prompt += """
Generate a business-friendly description that:
1. Explains what the column represents
2. Mentions any patterns or formats (if evident)
3. Notes if it's a key or identifier
4. Is concise (1-2 sentences)

Return only the description, no extra text."""
        
        return prompt
    
    def _build_table_description_prompt(
        self,
        table_name: str,
        columns: List[Dict],
        sample_data: Optional[List[Dict]]
    ) -> str:
        """Build prompt for table description generation."""
        prompt = f"""Generate a clear, concise description for this database table.

Table Name: {table_name}
Columns: {json.dumps([{'name': c['name'], 'type': c.get('data_type', 'unknown')} for c in columns], indent=2)}
"""
        
        if sample_data:
            prompt += f"\nSample Data (first 3 rows):\n{json.dumps(sample_data[:3], indent=2)}\n"
        
        prompt += """
Generate a business-friendly description that:
1. Explains what the table represents
2. Mentions key entities or concepts
3. Notes primary use cases
4. Is concise (2-3 sentences)

Return only the description, no extra text."""
        
        return prompt
    
    def _invoke_bedrock(self, prompt: str) -> str:
        """Invoke Bedrock model with prompt."""
        try:
            body = json.dumps({
                "anthropic_version": "bedrock-2023-05-31",
                "max_tokens": 1000,
                "messages": [
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                "temperature": 0.3  # Lower temperature for more consistent results
            })
            
            response = self.bedrock.invoke_model(
                modelId=self.model_id,
                body=body
            )
            
            response_body = json.loads(response['body'].read())
            return response_body['content'][0]['text'].strip()
            
        except Exception as e:
            print(f"Error invoking Bedrock: {e}")
            return ""
