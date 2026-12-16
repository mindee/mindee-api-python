from mindee.parsing.common.string_dict import StringDict


class PostprocessingError:
    """Error produced during postprocessing execution."""

    code: str
    """Postprocessing error code."""

    message: str
    """Postprocessing error message."""

    def __init__(self, raw_response: StringDict) -> None:
        self.code = raw_response["code"]
        self.message = raw_response["message"]
