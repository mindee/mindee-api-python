from mindee.parsing.common.string_dict import StringDict
from mindee.v2.parsing.inference.postprocessing.base_computed_field import (
    BaseComputedField,
)
from mindee.v2.parsing.inference.postprocessing.computed_field_type import (
    ComputedFieldType,
)
from mindee.v2.parsing.inference.postprocessing.computed_fields import ComputedFields
from mindee.v2.parsing.inference.postprocessing.list_computed_field import (
    ListComputedField,
)
from mindee.v2.parsing.inference.postprocessing.simple_computed_field import (
    SimpleComputedField,
)


@BaseComputedField.register("fields")
class ObjectComputedField(BaseComputedField):
    """Holds a dictionary of sub-fields."""

    fields: ComputedFields
    """Sub-fields keyed by their name."""

    def __init__(self, raw_response: StringDict) -> None:
        super().__init__(ComputedFieldType.OBJECT, raw_response)
        self.fields = ComputedFields(raw_response.get("fields") or {})

    def get_simple_field(self, field_name: str) -> SimpleComputedField:
        """Retrieve a simple sub-field by its name."""
        return self.fields.get_simple_field(field_name)

    def get_list_field(self, field_name: str) -> ListComputedField:
        """Retrieve a list sub-field by its name."""
        return self.fields.get_list_field(field_name)

    def get_object_field(self, field_name: str) -> "ObjectComputedField":
        """Retrieve an object sub-field by its name."""
        return self.fields.get_object_field(field_name)

    def to_string(self, indent: int = 0) -> str:
        """Sub-fields on new lines, indented relative to the parent's indent level."""
        if not self.fields:
            return ""
        return f"\n{self.fields.to_string(indent + 1)}"

    def to_item_string(self, indent: int = 0) -> str:
        """Text following a list bullet."""
        return self.fields.to_string(indent + 1).lstrip()

    def __str__(self) -> str:
        return self.to_string()
