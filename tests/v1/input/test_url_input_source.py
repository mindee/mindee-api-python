import pytest
import respx

from mindee.error.mindee_error import MindeeSourceError
from mindee.input.url_input_source import URLInputSource


def test_rejects_http():
    with pytest.raises(MindeeSourceError, match="HTTPS"):
        URLInputSource("http://example.com/file.pdf")


def test_rejects_ftp():
    with pytest.raises(MindeeSourceError, match="HTTPS"):
        URLInputSource("ftp://example.com/file.pdf")


def test_accepts_https():
    input_source = URLInputSource("https://example.com/file.pdf")
    assert input_source.url


def _mock_redirects(router: respx.MockRouter, count: int) -> None:
    for index in range(count):
        router.get(f"https://example.com/{index}").respond(
            302, headers={"Location": f"/{index + 1}"}
        )
    router.get(f"https://example.com/{count}").respond(200, content=b"content")


def test_follows_redirects_up_to_the_limit(tmp_path):
    source = URLInputSource("https://example.com/0")
    with respx.mock() as router:
        _mock_redirects(router, 3)

        path = source.save_to_file(tmp_path, filename="file.pdf", max_redirects=3)

    assert path.read_bytes() == b"content"


@pytest.mark.parametrize(("redirects", "max_redirects"), [(1, 0), (4, 3)])
def test_rejects_too_many_redirects(tmp_path, redirects, max_redirects):
    source = URLInputSource("https://example.com/0")
    with respx.mock(assert_all_called=False) as router:
        _mock_redirects(router, redirects)

        with pytest.raises(MindeeSourceError, match="redirects"):
            source.save_to_file(
                tmp_path, filename="file.pdf", max_redirects=max_redirects
            )
