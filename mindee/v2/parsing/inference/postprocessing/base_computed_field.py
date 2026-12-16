from typing import TYPE_CHECKING, Any, ClassVar, TypeAlias, Union

from mindee.parsing.common.string_dict import StringDict
from mindee.v2.parsing.inference.postprocessing.computed_field_type import (
    ComputedFieldType,
)
from mindee.v2.parsing.inference.postprocessing.postprocessing_error import (
    PostprocessingError,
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


ComputedFieldsType: TypeAlias = Union[
    "SimpleComputedField", "ObjectComputedField", "ListComputedField"
]


class BaseComputedField:
    """Base class for all computed fields."""

    error: PostprocessingError | None
    """Error produced during postprocessing, if any."""

    _field_type: ComputedFieldType

    # Python-specific: subclasses register themselves so that this module never
    # imports them at runtime, which would be a circular import.
    _registry: ClassVar[dict[str, type[ComputedFieldsType]]] = {}

    def __init__(self, field_type: ComputedFieldType, raw_response: StringDict) -> None:
        self._field_type = field_type
        self.error = None
        if raw_response.get("error") is not None:
            self.error = PostprocessingError(raw_response["error"])

    @property
    def field_type(self) -> ComputedFieldType:
        """The field type."""
        return self._field_type

    @classmethod
    def register(cls, discriminator_key: str):
        """Class decorator: subclasses declare which JSON key identifies them."""

        def decorator(subclass):
            cls._registry[discriminator_key] = subclass
            return subclass

        return decorator

    @classmethod
    def build(cls, raw_response: Any) -> ComputedFieldsType:
        """Build an instance of the appropriate subclass."""
        if isinstance(raw_response, list):
            return cls._registry["items"]({"items": raw_response})
        if not isinstance(raw_response, dict):
            return cls._registry["value"]({"value": raw_response})
        for key, subclass in cls._registry.items():
            if key in raw_response:
                return subclass(raw_response)
        error = raw_response.get("error")
        fields = {
            key: value
            for key, value in raw_response.items()
            if not (key == "error" and error is not None)
        }
        return cls._registry["fields"]({"fields": fields, "error": error})
