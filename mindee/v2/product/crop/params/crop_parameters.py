from typing import ClassVar

from mindee.v2.client_options.base_classifier_product_parameters import (
    BaseClassifierProductParameters,
)


class CropParameters(BaseClassifierProductParameters):
    """Parameters for sending a file to a Crop product."""

    _slug: ClassVar[str] = "crop"
