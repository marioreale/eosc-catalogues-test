"""The availability probe is made a second time when the first fails, and
failed catalogues can be tested again later (retest)."""
import copy
import json

import httpx
from typer.testing import CliRunner

from catalogue_check import report
from catalogue_check.cli import app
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


def test_a_good_answer_is_not_probed_again():
    for first, requests in ((200, 1), (404, 2)):
        c, calls = client([first, 200])
        p = report.probe_with_retry(cat(), c, delay=0)
        assert len(calls) == requests
        assert ("first_attempt" in p) == (requests == 2)


def test_the_markdown_cell_names_the_first_attempt():
    c, _ = client(["timeout", 200])
    cell = report._probe_cell(report.probe_with_retry(cat(), c, delay=0))
    assert "2nd attempt" in cell and "No answer" in cell


def results(*rows: tuple[str, str]) -> dict:
    """Results of a full run, with (id, outcome) for each catalogue."""
    return {"generated": "2026-12-27T07:23:18Z", "catalogues": [
        {"id": i, "node": "egi", "node_name": "EGI", "name": i,
         "type": "research-product-catalogue",
         "inventory": None, "repositories": None,
         "probe": {"outcome": o, "summary": "No answer within 20 s" if o == "timeout" else "ok",
                   "http_status": None, "seconds": 20.0}} for i, o in rows]}


def test_a_retest_probes_only_the_failed_catalogue_and_keeps_the_first_failure():
    data = results(("other", "pass"), ("x-oai", "timeout"))
    c, calls = client([200, 200, 200])
    assert report.retest(data, [cat()], c) == ["x-oai"]
    row = data["catalogues"][1]
    assert [str(u) for u in calls if "Identify" in str(u)] == [
        "https://x.example/oai?verb=Identify"]
    assert row["probe"]["outcome"] == "pass"
    assert row["retest"]["full_run"]["outcome"] == "timeout"
    assert data["generated"] == "2026-12-27T07:23:18Z"
    assert "tested again" in report._probe_cell(row["probe"], row["retest"])
    assert report.failing(data) == []


def test_a_retest_with_the_same_failure_changes_nothing():
    data = results(("x-oai", "timeout"))
    before = copy.deepcopy(data)
    c, calls = client(["timeout"])
    assert report.retest(data, [cat()], c) == []
    assert len(calls) == 1 and data == before


def test_the_retest_command_contacts_nothing_when_no_catalogue_failed(tmp_path):
    f = tmp_path / "results.json"
    f.write_text(json.dumps(results(("x-oai", "pass"))))
    new = tmp_path / "new.json"
    out = CliRunner().invoke(app, ["retest", "--results", str(f), "--out", str(new)])
    assert out.exit_code == 0 and out.output.endswith("changed=false\n")
    assert not new.exists()
