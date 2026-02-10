"""Backend abstraction layer."""

from semantic_layer.backend.interfaces import (
    IStructuredDataHandler,
    IUnstructuredDataHandler,
    IRelationshipHandler,
)

__all__ = [
    "IStructuredDataHandler",
    "IUnstructuredDataHandler",
    "IRelationshipHandler",
]
