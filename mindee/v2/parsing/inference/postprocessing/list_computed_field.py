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
    from mindee.v2.parsing.inference.postprocessing.object_computed_field import (
        ObjectComputedField,
    )
    from mindee.v2.parsing.inference.postprocessing.simple_computed_field import (
        SimpleComputedField,
    )


@BaseComputedField.register("items")
class ListComputedField(BaseComputedField):
    """Holds a list of computed items."""

    items: list[ComputedFieldsType]
    """List of computed items."""

    def __init__(self, raw_response: StringDict) -> None:
        super().__init__(ComputedFieldType.LIST, raw_response)
        self.items = [
            BaseComputedField.build(item) for item in raw_response.get("items") or []
        ]

    @property
    def simple_items(self) -> list["SimpleComputedField"]:
        """List of items as ``SimpleComputedField``."""
        simple_items = []
        for item in self.items:
            if item.field_type == ComputedFieldType.SIMPLE:
                simple_items.append(cast("SimpleComputedField", item))
            else:
                raise ValueError("List item is not a simple field.")
        return simple_items

    @property
    def object_items(self) -> list["ObjectComputedField"]:
        """List of items as ``ObjectComputedField``."""
        object_items = []
        for item in self.items:
            if item.field_type == ComputedFieldType.OBJECT:
                object_items.append(cast("ObjectComputedField", item))
            else:
                raise ValueError("List item is not an object field.")
        return object_items

    def to_string(self, indent: int = 0) -> str:
        """Bullet list, indented relative to the parent's indent level."""
        padding = "  " * (indent + 1)
        return "".join(
            f"\n{padding}* {item.to_item_string(indent + 1)}" for item in self.items
        )

    def to_item_string(self, indent: int = 0) -> str:
        """Text following a list bullet."""
        return self.to_string(indent)

    def __str__(self) -> str:
        return self.to_string()
