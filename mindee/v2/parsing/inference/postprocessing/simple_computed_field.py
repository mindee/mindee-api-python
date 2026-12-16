from mindee.parsing.common.string_dict import StringDict
from mindee.v2.parsing.inference.postprocessing.base_computed_field import (
    BaseComputedField,
)
from mindee.v2.parsing.inference.postprocessing.computed_field_type import (
    ComputedFieldType,
)


@BaseComputedField.register("value")
class SimpleComputedField(BaseComputedField):
    """Holds a single primitive computed value."""

    value: str | float | bool | None
    """Field value."""

    def __init__(self, raw_response: StringDict) -> None:
        super().__init__(ComputedFieldType.SIMPLE, raw_response)
        value = raw_response.get("value", None)
        if isinstance(value, int) and not isinstance(value, bool):
            self.value = float(value)
        else:
            self.value = value

    def to_string(self, indent: int = 0) -> str:  # pylint: disable=unused-argument
        """Text following the field's key header in a parent container."""
        text = str(self)
        return f" {text}" if text else ""

    def to_item_string(self, indent: int = 0) -> str:  # pylint: disable=unused-argument
        """Text following a list bullet."""
        return str(self)

    def __str__(self) -> str:
        if isinstance(self.value, bool):
            return "True" if self.value else "False"
        return str(self.value if self.value is not None else "")
