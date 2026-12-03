from typing import ClassVar

from mindee.v2.client_options.base_classifier_product_parameters import (
    BaseClassifierProductParameters,
)


class SplitParameters(BaseClassifierProductParameters):
    """
    Parameters accepted by the split utility v2 endpoint.
    """

    _slug: ClassVar[str] = "split"
