from enum import Enum


class ComputedFieldType(str, Enum):
    """Type of computed field."""

    SIMPLE_FIELD = "SimpleComputedField"
    OBJECT_FIELD = "ObjectComputedField"
    LIST_FIELD = "ListComputedField"
