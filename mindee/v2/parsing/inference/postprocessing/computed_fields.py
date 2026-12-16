from typing import TYPE_CHECKING, cast

from mindee.parsing.common.string_dict import StringDict
from mindee.v2.parsing.inference.postprocessing.base_computed_field import (
    BaseComputedField,
    ComputedFieldsType,
)
from mindee.v2.parsing.inference.postprocessing.computed_field_type import (
    ComputedFieldType,
)

if TYPE_CHECKING:
    from mindee.v2.parsing.inference.postprocessing.list_computed_field import (
        ListComputedField,
    )
    from mindee.v2.parsing.inference.postprocessing.object_computed_field import (
        ObjectComputedField,
    )
    from mindee.v2.parsing.inference.postprocessing.simple_computed_field import (
        SimpleComputedField,
    )


class ComputedFields(dict[str, ComputedFieldsType]):
    """Outputs produced by active postprocessings, keyed by name."""

    def __init__(self, raw_response: StringDict) -> None:
        super().__init__()
        for key, value in raw_response.items():
            self[key] = BaseComputedField.build(value)

    def get_simple_field(self, field_name: str) -> "SimpleComputedField":
        """Retrieve a simple computed field by its name."""
        field = self.get(field_name)
        if field and field.field_type == ComputedFieldType.SIMPLE:
            return cast("SimpleComputedField", field)
        raise ValueError(f"Field {field_name} is not a SimpleComputedField.")

    def get_list_field(self, field_name: str) -> "ListComputedField":
        """Retrieve a list computed field by its name."""
        field = self.get(field_name)
        if field and field.field_type == ComputedFieldType.LIST:
            return cast("ListComputedField", field)
        raise ValueError(f"Field {field_name} is not a ListComputedField.")

    def get_object_field(self, field_name: str) -> "ObjectComputedField":
        """Retrieve an object computed field by its name."""
        field = self.get(field_name)
        if field and field.field_type == ComputedFieldType.OBJECT:
            return cast("ObjectComputedField", field)
        raise ValueError(f"Field {field_name} is not an ObjectComputedField.")

    def to_string(self, indent: int = 0) -> str:
        """One line per field, indented by two spaces per level."""
        padding = "  " * indent
        lines = [
            f"{padding}:{field_name}:{field.to_string(indent)}"
            for field_name, field in self.items()
        ]
        return "\n".join(lines).replace(" \n", "\n")

    def __str__(self) -> str:
        return self.to_string()
