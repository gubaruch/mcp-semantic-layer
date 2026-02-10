# Implementing the MCP Semantic Layer Extension

This guide shows how to update the Governed-Truth MCP Server to fully implement the `ext-semantic` protocol extension.

## Current State vs Extension Spec

### What We Already Have ✅

1. **Core Semantic Tools**: `discover_assets`, `validate_query_access`, `get_asset_metadata`
2. **Trust Gate Logic**: Quality threshold enforcement
3. **Business Context**: Asset metadata with glossary terms
4. **Governance Metadata**: Quality scores and access validation

### What Needs to Change 🔧

1. **Tool Naming**: Rename to standard `semantic/*` namespace
2. **Metadata Format**: Add `_meta.semantic` to all responses
3. **Capability Declaration**: Declare semantic support in server capabilities
4. **Error Codes**: Use standard semantic error codes
5. **Data Types**: Align with extension spec types

## Step-by-Step Migration

### Step 1: Update Tool Names

**Before:**
```python
@mcp.tool()
def discover_assets(search_query: str = "", database: str = "governed_truth_db"):
    ...

@mcp.tool()
def validate_query_access(asset_id: str):
    ...

@mcp.tool()
def get_asset_metadata(asset_id: str):
    ...

@mcp.tool()
def get_query_template(asset_id: str):
    ...
```

**After (Extension Compliant):**
```python
@mcp.tool(name="semantic/discover")
def discover_assets(
    search_query: str = "",
    glossary_terms: list[str] | None = None,
    min_quality_score: float | None = None,
    asset_types: list[str] | None = None
):
    """Discover assets by business terms (ext-semantic compliant)."""
    ...

@mcp.tool(name="semantic/validate")
def validate_access(asset_id: str, operation: str = "read"):
    """Validate access and quality (ext-semantic compliant)."""
    ...

@mcp.tool(name="semantic/get_metadata")
def get_metadata(
    asset_id: str,
    include_lineage: bool = False,
    include_quality_history: bool = False
):
    """Get complete business metadata (ext-semantic compliant)."""
    ...

@mcp.tool(name="semantic/query_template")
def get_query_template(
    asset_id: str,
    columns: list[str] | None = None,
    filters: list[dict] | None = None
):
    """Get query template with business context (ext-semantic compliant)."""
    ...
```

### Step 2: Add Semantic Metadata to Responses

**Before:**
```python
return {
    "success": True,
    "assets": [serialize_result(asset) for asset in assets],
    "trust_threshold": orchestrator.trust_threshold,
}
```

**After (Extension Compliant):**
```python
return {
    "assets": [serialize_result(asset) for asset in assets],
    "total_count": len(assets),
    "_meta": {
        "semantic": {
            "search_context": {
                "query": search_query,
                "matched_terms": extract_glossary_terms(search_query),
                "suggestions": get_related_terms(search_query)
            },
            "governance": {
                "trust_threshold": orchestrator.trust_threshold,
                "quality_metadata_version": "1.0"
            }
        }
    }
}
```

### Step 3: Declare Semantic Capability

Add to `server.py`:

```python
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("aws-semantic-layer")

# Declare semantic extension support
@mcp.on_initialize
def initialize():
    """Declare semantic layer capabilities."""
    return {
        "capabilities": {
            "tools": {},  # Standard MCP
            "semantic": {  # Extension capability
                "version": "0.1.0",
                "features": {
                    "discovery": True,
                    "trust_gate": True,
                    "quality_metadata": True,
                    "glossary": True,
                    "lineage": False  # Not implemented yet
                },
                "trust_threshold": float(os.getenv("TRUST_GATE_THRESHOLD", "0.85")),
                "backend": "aws-datazone-glue"
            }
        }
    }
```

### Step 4: Standardize Error Responses

**Before:**
```python
except GovernedDataException as e:
    return e.to_dict()
```

**After (Extension Compliant):**
```python
class SemanticError(Exception):
    """Standard semantic layer error."""
    
    def __init__(self, code: str, message: str, details: dict | None = None):
        self.code = f"semantic/{code}"
        self.message = message
        self.details = details or {}
    
    def to_dict(self):
        return {
            "error": {
                "code": self.code,
                "message": self.message,
                "details": self.details
            }
        }

# Usage:
if quality_score < threshold:
    raise SemanticError(
        code="trust_gate_failed",
        message=f"Data quality score ({quality_score}) below threshold ({threshold})",
        details={
            "quality_score": quality_score,
            "threshold": threshold,
            "failed_rules": failed_rules,
            "corrective_action": f"Use alternative asset '{alternative_asset}' (quality: {alt_quality})"
        }
    )
```

### Step 5: Update Data Types

Create `semantic_types.py`:

```python
from dataclasses import dataclass
from typing import Literal

@dataclass
class SemanticAsset:
    """Standard semantic asset type (ext-semantic compliant)."""
    id: str
    name: str
    description: str
    asset_type: Literal["table", "view", "metric", "dashboard"]
    owner: str
    glossary_terms: list[str]
    columns: list["ColumnMetadata"]
    tags: dict[str, str]
    created_at: str
    updated_at: str

@dataclass
class GovernanceMetadata:
    """Standard governance metadata (ext-semantic compliant)."""
    quality_score: float  # 0.0 to 1.0
    quality_threshold: float
    trust_gate_passed: bool
    access_level: Literal["GRANTED", "DENIED", "PENDING"]
    rules_evaluated: int
    rules_passed: int
    failed_rules: list["QualityRule"]
    last_quality_check: str

@dataclass
class QualityRule:
    """Standard quality rule type (ext-semantic compliant)."""
    rule_name: str
    rule_type: Literal["completeness", "uniqueness", "validity", "consistency"]
    severity: Literal["ERROR", "WARNING", "INFO"]
    message: str
    affected_records: int | None = None
    affected_percentage: float | None = None

@dataclass
class ColumnMetadata:
    """Column metadata."""
    name: str
    data_type: str
    description: str
    is_nullable: bool
    is_primary_key: bool
    glossary_term: str | None = None
```

### Step 6: Update Orchestrator to Return Standard Types

Modify `orchestrator_semantic.py`:

```python
from semantic_types import SemanticAsset, GovernanceMetadata, QualityRule

class SemanticLayerOrchestrator:
    def discover_assets(
        self,
        search_query: str = "",
        glossary_terms: list[str] | None = None,
        min_quality_score: float | None = None
    ) -> list[SemanticAsset]:
        """Discover assets (ext-semantic compliant)."""
        
        # Get tables from Glue
        tables = self._get_glue_tables()
        
        # Convert to SemanticAsset format
        assets = []
        for table in tables:
            # Get quality score
            quality = self._get_quality_score(table["Name"])
            
            # Filter by min quality if specified
            if min_quality_score and quality < min_quality_score:
                continue
            
            # Filter by glossary terms if specified
            table_terms = self._get_glossary_terms(table)
            if glossary_terms and not any(term in table_terms for term in glossary_terms):
                continue
            
            # Create SemanticAsset
            asset = SemanticAsset(
                id=f"{table['DatabaseName']}.{table['Name']}",
                name=self._get_business_name(table),
                description=table.get("Description", ""),
                asset_type="table",
                owner=table.get("Owner", "Unknown"),
                glossary_terms=table_terms,
                columns=self._get_column_metadata(table),
                tags=table.get("Parameters", {}),
                created_at=table["CreateTime"].isoformat(),
                updated_at=table["UpdateTime"].isoformat()
            )
            
            assets.append(asset)
        
        return assets
    
    def validate_access(
        self,
        asset_id: str,
        operation: str = "read"
    ) -> dict:
        """Validate access and quality (ext-semantic compliant)."""
        
        # Get quality score
        quality_score = self._get_quality_score(asset_id)
        
        # Get access level
        has_access = self._check_datazone_subscription(asset_id)
        
        # Get failed rules
        failed_rules = self._get_failed_rules(asset_id)
        
        # Create governance metadata
        governance = GovernanceMetadata(
            quality_score=quality_score,
            quality_threshold=self.trust_threshold,
            trust_gate_passed=quality_score >= self.trust_threshold,
            access_level="GRANTED" if has_access else "DENIED",
            rules_evaluated=len(self._get_all_rules(asset_id)),
            rules_passed=len(self._get_all_rules(asset_id)) - len(failed_rules),
            failed_rules=failed_rules,
            last_quality_check=datetime.now().isoformat()
        )
        
        return {
            "allowed": governance.trust_gate_passed and has_access,
            "governance": asdict(governance),
            "corrective_action": self._get_corrective_action(governance) if not governance.trust_gate_passed else None
        }
```

## Complete Updated server.py

Here's what the updated `server.py` looks like:

```python
"""
AWS Governed-Truth MCP Server - Semantic Layer Extension Implementation

Implements the MCP Semantic Layer Extension (ext-semantic) v0.1.0
"""

import os
from dataclasses import asdict
from typing import Any

from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

from orchestrator_semantic import SemanticLayerOrchestrator
from semantic_types import SemanticAsset, GovernanceMetadata

load_dotenv()

mcp = FastMCP("aws-semantic-layer")

_orchestrator: SemanticLayerOrchestrator | None = None

def get_orchestrator() -> SemanticLayerOrchestrator:
    global _orchestrator
    if _orchestrator is None:
        threshold = float(os.getenv("TRUST_GATE_THRESHOLD", "0.85"))
        _orchestrator = SemanticLayerOrchestrator(trust_threshold=threshold)
    return _orchestrator

# Declare semantic extension support
@mcp.on_initialize
def initialize():
    """Declare semantic layer capabilities."""
    return {
        "capabilities": {
            "tools": {},
            "semantic": {
                "version": "0.1.0",
                "features": {
                    "discovery": True,
                    "trust_gate": True,
                    "quality_metadata": True,
                    "glossary": True,
                    "lineage": False
                },
                "trust_threshold": float(os.getenv("TRUST_GATE_THRESHOLD", "0.85")),
                "backend": "aws-datazone-glue"
            }
        }
    }

@mcp.tool(name="semantic/discover")
def discover_assets(
    search_query: str = "",
    glossary_terms: list[str] | None = None,
    min_quality_score: float | None = None,
    asset_types: list[str] | None = None
) -> dict[str, Any]:
    """
    Discover data assets by business terms (ext-semantic v0.1.0).
    
    Standard semantic layer discovery tool. Returns assets with complete
    business metadata and quality assessments.
    """
    orchestrator = get_orchestrator()
    
    assets = orchestrator.discover_assets(
        search_query=search_query,
        glossary_terms=glossary_terms,
        min_quality_score=min_quality_score
    )
    
    return {
        "assets": [asdict(asset) for asset in assets],
        "total_count": len(assets),
        "_meta": {
            "semantic": {
                "search_context": {
                    "query": search_query,
                    "matched_terms": orchestrator.extract_terms(search_query),
                    "suggestions": orchestrator.get_related_terms(search_query)
                },
                "governance": {
                    "trust_threshold": orchestrator.trust_threshold
                }
            }
        }
    }

@mcp.tool(name="semantic/validate")
def validate_access(asset_id: str, operation: str = "read") -> dict[str, Any]:
    """
    Validate access and quality (ext-semantic v0.1.0).
    
    Standard trust gate validation. Call before querying to ensure
    data quality meets threshold.
    """
    orchestrator = get_orchestrator()
    result = orchestrator.validate_access(asset_id, operation)
    
    return {
        "allowed": result["allowed"],
        "governance": result["governance"],
        "corrective_action": result.get("corrective_action"),
        "_meta": {
            "semantic": {
                "validation_timestamp": datetime.now().isoformat(),
                "trust_threshold": orchestrator.trust_threshold
            }
        }
    }

@mcp.tool(name="semantic/get_metadata")
def get_metadata(
    asset_id: str,
    include_lineage: bool = False,
    include_quality_history: bool = False
) -> dict[str, Any]:
    """
    Get complete business metadata (ext-semantic v0.1.0).
    
    Returns full semantic asset with governance metadata.
    """
    orchestrator = get_orchestrator()
    
    asset = orchestrator.get_asset_metadata(asset_id)
    governance = orchestrator.validate_access(asset_id)["governance"]
    
    result = {
        "asset": asdict(asset),
        "governance": governance,
        "_meta": {
            "semantic": {
                "metadata_version": "1.0",
                "retrieved_at": datetime.now().isoformat()
            }
        }
    }
    
    if include_lineage:
        result["lineage"] = orchestrator.get_lineage(asset_id)
    
    if include_quality_history:
        result["quality_history"] = orchestrator.get_quality_history(asset_id)
    
    return result

@mcp.tool(name="semantic/query_template")
def get_query_template(
    asset_id: str,
    columns: list[str] | None = None,
    filters: list[dict] | None = None
) -> dict[str, Any]:
    """
    Get query template (ext-semantic v0.1.0).
    
    Returns SQL template for execution via AWS data processing MCP.
    """
    orchestrator = get_orchestrator()
    
    template = orchestrator.get_query_template(asset_id, columns, filters)
    asset = orchestrator.get_asset_metadata(asset_id)
    governance = orchestrator.validate_access(asset_id)["governance"]
    
    return {
        "template": asdict(template),
        "asset": asdict(asset),
        "governance": governance,
        "execution_note": "Execute via AWS data processing MCP (Athena). Always validate first.",
        "_meta": {
            "semantic": {
                "template_version": "1.0",
                "generated_at": datetime.now().isoformat()
            }
        }
    }

def main():
    mcp.run()

if __name__ == "__main__":
    main()
```

## Testing the Extension

### Test 1: Capability Declaration

```bash
# Start server
python server.py

# Check capabilities (via MCP client)
{
  "jsonrpc": "2.0",
  "method": "initialize",
  "params": {}
}

# Should return:
{
  "capabilities": {
    "semantic": {
      "version": "0.1.0",
      "features": {
        "discovery": true,
        "trust_gate": true,
        ...
      }
    }
  }
}
```

### Test 2: Standard Tool Names

```bash
# Call semantic/discover
mcp call semantic/discover --search_query "customer"

# Should return assets with _meta.semantic
```

### Test 3: Trust Gate Workflow

```bash
# 1. Discover
assets = mcp.call("semantic/discover", {"search_query": "customer"})

# 2. Validate
validation = mcp.call("semantic/validate", {"asset_id": assets[0].id})

# 3. If allowed, get template
if validation.allowed:
    template = mcp.call("semantic/query_template", {"asset_id": assets[0].id})
```

## Benefits of Extension Compliance

1. **Interoperability**: Other MCP clients can use your semantic layer
2. **Standardization**: Consistent API across semantic layer implementations
3. **Composability**: Works with other extensions (ext-apps, future extensions)
4. **Documentation**: Clear spec for users and contributors
5. **Ecosystem**: Can be adopted by other semantic layer providers (Snowflake, Databricks, etc.)

## Next Steps

1. **Implement the changes** outlined above
2. **Test with MCP clients** that support extensions
3. **Submit to MCP community** for feedback
4. **Publish as reference implementation** for ext-semantic
5. **Encourage adoption** by other semantic layer providers

## Publishing the Extension

To make this an official MCP extension:

1. Create GitHub repo: `modelcontextprotocol/ext-semantic`
2. Include:
   - Specification (MCP_SEMANTIC_LAYER_EXTENSION.md)
   - Reference implementation (this server)
   - Test suite
   - Client implementation guide
3. Submit PR to MCP spec repo
4. Announce in MCP community

This follows the same path as MCP Apps!
