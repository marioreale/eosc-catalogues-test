"""The availability probe is made a second time when the first does not answer."""
import httpx

from catalogue_check import report
from catalogue_check.config import Catalogue


def cat() -> Catalogue:
    return Catalogue(id="x-oai", node="egi", name="X", type="research-product-catalogue",
                     protocol="oai-pmh", endpoint="https://x.example/oai", source="production")


IDENTIFY = ('<?xml version="1.0"?><OAI-PMH xmlns="http://www.openarchives.org/OAI/2.0/">'
            "<Identify><repositoryName>X</repositoryName><baseURL>https://x.example/oai</baseURL>"
            "<protocolVersion>2.0</protocolVersion></Identify></OAI-PMH>")


def client(answers: list) -> tuple[httpx.Client, list]:
    calls = []

    def handler(request: httpx.Request) -> httpx.Response:
        calls.append(request.url)
        a = answers[len(calls) - 1]
        if a == "timeout":
            raise httpx.ReadTimeout("slow", request=request)
        return httpx.Response(a, text=IDENTIFY if a == 200 else "")
    return httpx.Client(transport=httpx.MockTransport(handler)), calls


def test_a_timeout_is_probed_again_and_the_second_answer_counts():
    c, calls = client(["timeout", 200])
    p = report.probe_with_retry(cat(), c, delay=0)
    assert len(calls) == 2
    assert p["outcome"] == "pass"
    assert p["first_attempt"]["outcome"] == "timeout"
    assert "No answer" in p["first_attempt"]["summary"]


def test_an_http_5xx_is_probed_again():
    c, calls = client([503, 503])
    p = report.probe_with_retry(cat(), c, delay=0)
    assert len(calls) == 2
    assert p["outcome"] == "fail" and p["http_status"] == 503
    assert p["first_attempt"]["http_status"] == 503


def test_an_answer_is_not_probed_again():
    for first in (200, 404):
        c, calls = client([first, 200])
        p = report.probe_with_retry(cat(), c, delay=0)
        assert len(calls) == 1
        assert "first_attempt" not in p


def test_the_markdown_cell_names_the_first_attempt():
    c, _ = client(["timeout", 200])
    cell = report._probe_cell(report.probe_with_retry(cat(), c, delay=0))
    assert "2nd attempt" in cell and "No answer" in cell
