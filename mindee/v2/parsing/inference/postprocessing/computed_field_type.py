from enum import Enum


class ComputedFieldType(str, Enum):
    """Type of computed field."""

    SIMPLE = "SimpleComputedField"
    OBJECT = "ObjectComputedField"
    LIST = "ListComputedField"
