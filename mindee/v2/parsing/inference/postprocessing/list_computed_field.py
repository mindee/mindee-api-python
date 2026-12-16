from mindee.parsing.common.string_dict import StringDict
from mindee.v2.parsing.inference.postprocessing.base_computed_field import (
    BaseComputedField,
    ComputedFieldsType,
)


@BaseComputedField.register("items")
class ListComputedField(BaseComputedField):
    """Holds a list of computed items."""

    items: list[ComputedFieldsType]
    """List of computed items."""

    def __init__(self, raw_response: StringDict) -> None:
        super().__init__(raw_response)
        self.items = [
            BaseComputedField.build(item) for item in raw_response.get("items") or []
        ]
