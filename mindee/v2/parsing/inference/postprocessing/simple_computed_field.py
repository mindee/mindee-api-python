from mindee.parsing.common.string_dict import StringDict
from mindee.v2.parsing.inference.postprocessing.base_computed_field import (
    BaseComputedField,
)


@BaseComputedField.register("value")
class SimpleComputedField(BaseComputedField):
    """Holds a single primitive computed value."""

    value: str | float | bool | None
    """Field value."""

    def __init__(self, raw_response: StringDict) -> None:
        super().__init__(raw_response)
        value = raw_response.get("value", None)
        if isinstance(value, int) and not isinstance(value, bool):
            self.value = float(value)
        else:
            self.value = value
