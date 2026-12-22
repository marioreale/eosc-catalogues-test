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


def test_only_the_set_of_the_node_is_counted_in_a_shared_repository():
    part = {"id": "user-x", "name": "X community", "url": "https://agg.example/communities/x"}
    c = _rp({"method": "self", "id": "re3data:r3d1", "set": part})
    client, calls = _lister([["", ""], [""]], size=3, formats=("oai_openaire",))
    r = repositories(c, {"repositoryName": "Agg"}, client)
    (x,), (h,) = r["repositories"], r["hosting"]["repositories"]
    assert (x["name"], x["url"], x["records"]) == (part["name"], part["url"], 3)
    assert (h["name"], h["url"], h["id"], h["records"]) == (
        "Agg", "https://agg.example/", "re3data:r3d1", 3)
    assert [q.get("set") for q in calls] == ["user-x", None, "user-x"]  # also in the other format

    def empty(request):
        return httpx.Response(200, text='<OAI-PMH xmlns="http://www.openarchives.org/OAI/2.0/">'
                                        '<error code="noRecordsMatch"/></OAI-PMH>')
    r = repositories(c, {}, httpx.Client(transport=httpx.MockTransport(empty)))
    assert r["repositories"][0]["records"] is None and "set user-x" in r["notes"][0]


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


def _ckan_client(orgs: list[dict], search: dict[str, tuple[int, dict]]) -> httpx.Client:
    """A CKAN aggregator: organization_list pages, and package_search facets
    looked up by the fq parameter ('' for the query without one)."""
    def handler(request: httpx.Request) -> httpx.Response:
        p = request.url.params
        if request.url.path.endswith("/package_search"):
            count, facets = search.get(p.get("fq", ""), (0, {}))
            return httpx.Response(200, json={"result": {"count": count, "search_facets": {
                k: {"items": [{"name": n, "count": c} for n, c in v]}
                for k, v in facets.items()}}})
        off = int(p["offset"])
        return httpx.Response(200, json={"result": orgs[off:off + 25]})

    return httpx.Client(transport=httpx.MockTransport(handler))


def test_ckan_organizations_are_the_data_providers_of_an_aggregator():
    orgs = [{"name": "p1", "title": "Provider 1", "package_count": 7,
             "description": "See [Provider 1](https://p1.example/) for more."},
            {"name": "p2", "title": "Provider 2", "package_count": 3, "description": ""},
            {"name": "p3", "title": "Empty", "package_count": 0}]

    api = "https://agg.example/api/3/action/organization_list"
    client = _ckan_client(orgs, {})
    r = repositories(_rp({"method": "ckan-organizations", "api": api}), {}, client)
    assert r["complete"] and r["count"] == 2 and r["records_read"] == 10
    assert [(x["name"], x["url"]) for x in r["repositories"]] == [
        ("Provider 1", "https://p1.example/"),
        ("Provider 2", "https://agg.example/organization/p2")]
    assert r["notes"] == ["1 data provider(s) without records left out."]


def test_hosting_repositories_are_the_repository_ids_of_the_aggregator_records():
    orgs = [{"name": "p1", "title": "Provider 1", "package_count": 7,
             "description": "See [Provider 1](https://p1.example/) for more."},
            {"name": "p2", "title": "Provider 2", "package_count": 5,
             "description": "[Provider 2](https://p2.example/)"}]
    search = {
        "": (12, {"repositoryID": [("re3data:r3d1", 7), ("re3data:r3d2", 2),
                                   ("fairsharing:10.25504/FAIRsharing.x", 1)]}),
        'repositoryID:"re3data:r3d1"': (7, {"organization": [("p1", 7)],
                                            "repositoryName": [("Repo One", 7)]}),
        'repositoryID:"re3data:r3d2"': (2, {"organization": [("p2", 2)],
                                            "repositoryName": [("Archive Two", 2)]}),
        'repositoryID:"fairsharing:10.25504/FAIRsharing.x"': (
            1, {"organization": [("p2", 1)], "repositoryName": []}),
    }
    api = "https://agg.example/api/3/action/organization_list"
    r = repositories(_rp({"method": "ckan-organizations", "api": api}), {},
                     _ckan_client(orgs, search))
    h = r["hosting"]
    assert (r["count"], h["count"], h["records_with_id"], h["records_total"]) == (2, 3, 10, 12)
    got = {x["id"]: (x["name"], x["url"], x["id_url"], x["providers"]) for x in h["repositories"]}
    # Provider 1 holds one identifier only, so its homepage is the repository's.
    assert got["re3data:r3d1"] == ("Repo One", "https://p1.example/",
                                   "https://www.re3data.org/repository/r3d1", ["Provider 1"])
    # Provider 2 gathers two repositories: neither takes its homepage.
    assert got["re3data:r3d2"][:2] == ("Archive Two", "")
    assert got["fairsharing:10.25504/FAIRsharing.x"][:3] == (
        "fairsharing:10.25504/FAIRsharing.x", "", "https://doi.org/10.25504/FAIRsharing.x")
    assert h["notes"] == ["2 of 12 records (17%) name no repository identifier; their "
                          "hosting repositories are not counted."]


def test_known_hosting_names_are_not_asked_again_and_slow_lookups_lose_no_repository(monkeypatch):
    orgs = [{"name": "p1", "title": "Provider 1", "package_count": 10, "description": ""}]
    asked = []
    search = {"": (20, {"repositoryID": [("re3data:r3d1", 7), ("re3data:r3d2", 2),
                                         ("re3data:r3d3", 1)]}),
              'repositoryID:"re3data:r3d2"': (2, {"organization": [("p1", 2)],
                                                  "repositoryName": [("Archive Two", 2)]})}
    known = {"re3data:r3d1": {"name": "Repo One", "organizations": ["p1"]},
             "re3data:gone": {"name": "No longer declared", "organizations": []}}
    c = _rp({"method": "ckan-organizations",
             "api": "https://agg.example/api/3/action/organization_list"})

    def run():
        client = _ckan_client(orgs, search)
        client.event_hooks["request"].append(lambda q: asked.append(q.url.params.get("fq")))
        return repositories(c, {}, client, known)["hosting"]

    h = run()
    assert 'repositoryID:"re3data:r3d1"' not in asked and h["requests"] == 3
    assert [x["name"] for x in h["repositories"]] == ["Repo One", "Archive Two", "re3data:r3d3"]

    # No time left for lookups: all three still counted, with all their records.
    monkeypatch.setattr("catalogue_check.repositories.MAX_HOSTING_SECONDS", -1)
    h = run()
    assert (h["count"], h["complete"], h["records_with_id"], h["requests"]) == (3, True, 10, 1)
    assert [x["name"] for x in h["repositories"]] == ["Repo One", "re3data:r3d2", "re3data:r3d3"]
    assert h["notes"] == [
        "2 of 3 repositories shown by their identifier only: the aggregator did not give "
        "their name in time.",
        "10 of 20 records (50%) name no repository identifier; their hosting repositories "
        "are not counted."]


def test_the_hosting_names_file_is_written_and_read_back(tmp_path):
    from catalogue_check import hosting

    search = {"": (3, {"repositoryID": [("re3data:r3d1", 3)]}),
              'repositoryID:"re3data:r3d1"': (3, {"organization": [("p1", 3)],
                                                  "repositoryName": [("Repo Oné", 3)]})}
    c = _rp({"method": "ckan-organizations",
             "api": "https://agg.example/api/3/action/organization_list"})
    names = hosting.fetch([c, _rp()], _ckan_client([], search))
    assert names == {"agg-oai": {"re3data:r3d1": {"name": "Repo Oné", "organizations": ["p1"]}}}
    path = tmp_path / "hosting.yaml"
    assert hosting.load(path) == {}
    path.write_text(hosting.dump(names, "2026-12-22T10:00:00Z"), encoding="utf-8")
    assert "22 December 2026, 11:00 CET" in path.read_text(encoding="utf-8")
    assert hosting.load(path) == names


def test_a_self_catalogue_is_its_own_hosting_repository_with_its_identifier():
    r = repositories(_rp({"method": "self", "id": "re3data:r3d100012757"},
                         website="https://agg.example/"), {"repositoryName": "Agg"}, None)
    (h,) = r["hosting"]["repositories"]
    assert (h["name"], h["url"], h["id"]) == ("Agg", "https://agg.example/", "re3data:r3d100012757")
    assert h["id_url"] == "https://www.re3data.org/repository/r3d100012757"


@pytest.mark.parametrize("repos, message", [
    ("{method: harvest}", "unknown repositories method"),
    ("{method: provenance}", "needs a prefix"),
    ("{method: ckan-organizations, api: http://x.example/api}", "https api URL"),
    ("{method: provenance, prefix: dcat, urls: {A: http://a.example/}}", "https URLs"),
    ("{method: self, id: r3d100012757}", "a registry identifier"),
    ("{method: provenance, prefix: dcat, id: re3data:r3d1}", "of a self catalogue"),
    ("{method: self, set: {id: user-x, name: X}}", "one OAI-PMH set"),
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


def test_the_hosting_summary_merges_by_registry_identifier_or_homepage():
    from catalogue_check.report import hosting_summary

    def row(node, name, repos):
        return {"node": node, "node_name": node.upper(), "name": name, "repositories": {
            "hosting": {"method": "x", "count": len(repos), "complete": True, "notes": [],
                        "repositories": [{"name": n, "url": u, "id": i, "records": c,
                                          "source": "s"} for n, u, i, c in repos]}}}

    rows = [row("dto", "Zenodo", [("Zenodo", "https://zenodo.org/", "re3data:r3d100010468", 9)]),
            # same identifier, other homepage: one repository
            row("cz", "NMD", [("zenodo", "http://www.zenodo.org", "RE3DATA:r3d100010468", 2),
                              ("LINDAT", "", "re3data:r3d1", 5)]),
            # no identifier, same homepage as the first: one repository
            row("eu", "Agg", [("Zenodo.org", "https://zenodo.org", None, 1),
                              ("Other", "https://other.example/", None, 3)])]
    t = hosting_summary(rows)["total"]
    assert (t["nodes"], t["catalogues"], t["listed"]) == (3, 3, 5)
    assert (t["count"], t["identified"]) == (3, 2)
    zenodo = t["repositories"][0]
    assert (zenodo["name"], zenodo["records"]) == ("Zenodo", 9)
    assert zenodo["id"] == "re3data:r3d100010468"
    assert [f["catalogue"] for f in zenodo["found_by"]] == ["Zenodo", "NMD", "Agg"]
