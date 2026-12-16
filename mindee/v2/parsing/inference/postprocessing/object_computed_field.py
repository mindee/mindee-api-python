from mindee.parsing.common.string_dict import StringDict
from mindee.v2.parsing.inference.postprocessing.base_computed_field import (
    BaseComputedField,
)
from mindee.v2.parsing.inference.postprocessing.computed_fields import ComputedFields


@BaseComputedField.register("fields")
class ObjectComputedField(BaseComputedField):
    """Holds a dictionary of sub-fields."""

    fields: ComputedFields
    """Sub-fields keyed by their name."""

    def __init__(self, raw_response: StringDict) -> None:
        super().__init__(raw_response)
        self.fields = ComputedFields(raw_response.get("fields") or {})
