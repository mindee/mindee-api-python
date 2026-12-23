from mindee.parsing.common.string_dict import StringDict


class PostprocessingError:
    """Error produced during postprocessing execution."""

    code: str
    """A machine-readable code specific to the occurrence of the problem."""

    title: str
    """A short, human-readable summary of the problem."""

    detail: str
    """A human-readable explanation specific to the occurrence of the problem."""

    def __init__(self, raw_response: StringDict) -> None:
        self.code = raw_response["code"]
        self.title = raw_response["title"]
        self.detail = raw_response["detail"]
