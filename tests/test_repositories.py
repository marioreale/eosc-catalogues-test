"""The repositories a Research Product Catalogue provides.

Each test serves a small catalogue from httpx.MockTransport, so no network is
used.
"""

import textwrap

import httpx
import pytest

from catalogue_check.config import Catalogue, ConfigError, load
from catalogue_check.repositories import repositories

OAI_ENDPOINT = "https://agg.example/oai"
PROV_NS = "http://www.openarchives.org/OAI/2.0/provenance"


def _rp(repos: dict | None = None, **kw) -> Catalogue:
    return Catalogue(id="agg-oai", node="egi", name="Aggregator", type="research-product-catalogue",
                     protocol="oai-pmh", endpoint=OAI_ENDPOINT, source="production",
                     repositories=repos or {}, **kw)


def _record(n: int, origins: list[str], label: str = "") -> str:
    """A record whose provenance nests `origins`, the outermost first."""
    about = ""
    for base in reversed(origins):
        about = (f"<originDescription harvestDate=\"2026-12-01\" altered=\"false\">"
                 f"<baseURL>{base}</baseURL>{about}</originDescription>")
    if about:
        about = f"<about><provenance xmlns=\"{PROV_NS}\">{about}</provenance></about>"
    lab = f"<s:source xmlns:s=\"https://s.example/\">{label}</s:source>" if label else ""
    return (f"<record><header><identifier>oai:x:{n}</identifier></header>"
            f"<metadata><m>{lab}</m></metadata>{about}</record>")


def _oai(pages: list[list[str]]):
    calls = []

    def handler(request: httpx.Request) -> httpx.Response:
        p = request.url.params
        calls.append(dict(p))
        if p.get("verb") == "Identify":
            name = "Repo A" if "a.example" in str(request.url) else None
            body = (f"<Identify><repositoryName>{name}</repositoryName></Identify>" if name
                    else "<error code=\"badVerb\"/>")
        else:
            i = int(p.get("resumptionToken", 0))
            more = (f"<resumptionToken completeListSize=\"{sum(map(len, pages))}\">{i + 1}"
                    "</resumptionToken>" if i + 1 < len(pages) else "<resumptionToken/>")
            body = f"<ListRecords>{''.join(pages[i])}{more}</ListRecords>"
        return httpx.Response(200, text=f"<OAI-PMH xmlns=\"http://www.openarchives.org/OAI/2.0/\">"
                                        f"{body}</OAI-PMH>")

    return httpx.Client(transport=httpx.MockTransport(handler)), calls


def test_a_single_repository_is_the_catalogue_itself():
    r = repositories(_rp(website="https://agg.example/"), {"repositoryName": "Agg"}, None)
    assert r["method"] == "self" and r["count"] == 1 and r["requests"] == 0
    assert r["repositories"][0] == {"name": "Agg", "url": "https://agg.example/",
                                    "base_url": OAI_ENDPOINT, "records": None,
                                    "records_how": None, "source": "the catalogue itself"}


def _lister(pages: list[list[str]], size: int | None = None, formats=("oai_dc",)):
    """ListIdentifiers in pages of headers (a header is "" or "deleted")."""
    calls = []

    def handler(request: httpx.Request) -> httpx.Response:
        p = request.url.params
        calls.append(dict(p))
        if p.get("verb") == "ListMetadataFormats":
            body = "<ListMetadataFormats>" + "".join(
                f"<metadataFormat><metadataPrefix>{f}</metadataPrefix></metadataFormat>"
                for f in formats) + "</ListMetadataFormats>"
        elif p.get("metadataPrefix") and p["metadataPrefix"] not in formats:
            body = '<error code="cannotDisseminateFormat"/>'
        else:
            i = int(p.get("resumptionToken", 0))
            cls = f' completeListSize="{size}"' if size is not None else ""
            more = (f"<resumptionToken{cls}>{i + 1}</resumptionToken>" if i + 1 < len(pages)
                    else "<resumptionToken/>")
            heads = "".join(f'<header status="{h}"><identifier>x</identifier></header>' if h
                            else "<header><identifier>x</identifier></header>" for h in pages[i])
            body = f"<ListIdentifiers>{heads}{more}</ListIdentifiers>"
        return httpx.Response(200, text=f'<OAI-PMH xmlns="http://www.openarchives.org/OAI/2.0/">'
                                        f"{body}</OAI-PMH>")

    return httpx.Client(transport=httpx.MockTransport(handler)), calls


def test_a_single_repository_takes_the_record_total_its_catalogue_reports():
    client, calls = _lister([[""] * 3, [""] * 3], size=123456)
    r = repositories(_rp(), {"repositoryName": "Agg"}, client)
    x = r["repositories"][0]
    assert (x["records"], x["records_how"], r["requests"]) == (123456, "reported", 1)
    assert calls == [{"verb": "ListIdentifiers", "metadataPrefix": "oai_dc"}]


def test_without_a_reported_total_the_identifiers_are_counted_in_another_format():
    client, calls = _lister([["", "deleted", ""], ["", ""]], formats=("oai_openaire",))
    r = repositories(_rp(), {}, client)
    x = r["repositories"][0]
    assert (x["records"], x["records_how"]) == (4, "counted")
    assert [c.get("verb") for c in calls] == ["ListIdentifiers", "ListMetadataFormats",
                                              "ListIdentifiers", "ListIdentifiers"]
    assert calls[2]["metadataPrefix"] == "oai_openaire" and r["notes"] == []


def test_provenance_groups_records_by_their_innermost_origin():
    a, b = "https://a.example/oai", "https://b.example/api"
    pages = [[_record(1, [OAI_ENDPOINT, a]), _record(2, [a]), _record(3, [])],
             [_record(4, [b]), _record(5, [a])]]
    client, calls = _oai(pages)
    r = repositories(_rp({"method": "provenance", "prefix": "oai_dc"}), {}, client)
    assert r["complete"] and r["records_read"] == 5 and r["records_declared"] == 5
    assert [(x["name"], x["records"]) for x in r["repositories"]] == [
        ("Repo A", 3), ("Aggregator", 1), ("b.example", 1)]
    assert r["repositories"][0]["url"] == "https://a.example/"
    assert r["repositories"][2]["source"].endswith("named by its host")
    assert calls[0] == {"verb": "ListRecords", "metadataPrefix": "oai_dc"}
    assert calls[1] == {"verb": "ListRecords", "resumptionToken": "1"}


def test_a_source_label_names_the_repository_before_the_provenance():
    a = "https://a.example/oai"
    pages = [[_record(1, [a], "HAL"), _record(2, [], "HAL"), _record(3, [], "Own DB"),
              _record(4, [a])]]
    client, _ = _oai(pages)
    r = repositories(_rp({"method": "provenance", "prefix": "dcat",
                          "label": "{https://s.example/}source",
                          "urls": {"HAL": "https://hal.example/"}}), {}, client)
    got = {x["name"]: (x["url"], x["base_url"], x["records"]) for x in r["repositories"]}
    # one repository per label, whatever the provenance of its records
    assert r["count"] == 3 and [x["name"] for x in r["repositories"]].count("HAL") == 1
    assert got["HAL"] == ("https://hal.example/", a, 2)
    assert got["Own DB"] == ("https://agg.example/", OAI_ENDPOINT, 1) and got["Repo A"][2] == 1


def test_ckan_organizations_are_the_data_providers_of_an_aggregator():
    orgs = [{"name": "p1", "title": "Provider 1", "package_count": 7,
             "description": "See [Provider 1](https://p1.example/) for more."},
            {"name": "p2", "title": "Provider 2", "package_count": 3, "description": ""},
            {"name": "p3", "title": "Empty", "package_count": 0}]

    def handler(request: httpx.Request) -> httpx.Response:
        off = int(request.url.params["offset"])
        return httpx.Response(200, json={"result": orgs[off:off + 25]})

    api = "https://agg.example/api/3/action/organization_list"
    client = httpx.Client(transport=httpx.MockTransport(handler))
    r = repositories(_rp({"method": "ckan-organizations", "api": api}), {}, client)
    assert r["complete"] and r["count"] == 2 and r["records_read"] == 10
    assert [(x["name"], x["url"]) for x in r["repositories"]] == [
        ("Provider 1", "https://p1.example/"),
        ("Provider 2", "https://agg.example/organization/p2")]
    assert r["notes"] == ["1 data provider(s) without records left out."]


@pytest.mark.parametrize("repos, message", [
    ("{method: harvest}", "unknown repositories method"),
    ("{method: provenance}", "needs a prefix"),
    ("{method: ckan-organizations, api: http://x.example/api}", "https api URL"),
    ("{method: provenance, prefix: dcat, urls: {A: http://a.example/}}", "https URLs"),
])
def test_bad_repositories_settings_are_rejected(tmp_path, repos, message):
    f = tmp_path / "c.yaml"
    f.write_text(textwrap.dedent(f"""\
        catalogues:
          - id: x-oai
            node: egi
            name: X
            type: research-product-catalogue
            protocol: oai-pmh
            endpoint: https://x.example/oai
            source: production
            repositories: {repos}
        """))
    with pytest.raises(ConfigError, match=message):
        load(f)


def test_the_summary_counts_unique_repositories_and_contributing_nodes():
    from catalogue_check.report import repository_summary

    def row(node, name, repos):
        return {"node": node, "node_name": node.upper(), "name": name, "repositories": {
            "count": len(repos), "complete": True,
            "repositories": [{"name": n, "url": u, "base_url": None, "records": c,
                              "source": "s"} for n, u, c in repos]}}

    rows = [row("dto", "Zenodo", [("Zenodo", "https://zenodo.org/", None)]),
            row("cz", "NMD", [("LINDAT", "https://lindat.example/", 9),
                              ("zenodo.org", "http://www.zenodo.org", 2)]),
            row("cz", "Other", [("LINDAT", "https://lindat.example", 1)]),
            {"node": "x", "node_name": "X", "name": "Down", "repositories": None}]
    s = repository_summary(rows)
    t = s["total"]
    assert (t["nodes"], t["catalogues"], t["listed"], t["count"]) == (2, 3, 4, 2)
    assert [(n["node"], n["count"], n["catalogues"]) for n in s["nodes"]] == [
        ("cz", 2, ["NMD", "Other"]), ("dto", 1, ["Zenodo"])]
    lindat, zenodo = t["repositories"]
    assert (lindat["name"], lindat["records"], len(lindat["found_by"])) == ("LINDAT", 9, 2)
    assert lindat["records_from"] == "NMD"  # the largest count, not the sum
    assert (zenodo["name"], zenodo["records"]) == ("Zenodo", 2)
    assert [f["catalogue"] for f in zenodo["found_by"]] == ["Zenodo", "NMD"]
