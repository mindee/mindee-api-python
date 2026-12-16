from mindee.parsing.common.string_dict import StringDict
from mindee.v2.parsing.inference.postprocessing.base_computed_field import (
    BaseComputedField,
    ComputedFieldsType,
)


class ComputedFields(dict[str, ComputedFieldsType]):
    """Outputs produced by active postprocessings, keyed by name."""

    def __init__(self, raw_response: StringDict) -> None:
        super().__init__()
        for key, value in raw_response.items():
            self[key] = BaseComputedField.build(value)
