"""The service inventory: reading every service of a Service Catalogue.

Each test serves a small catalogue from httpx.MockTransport, so no network is
used. The pages follow the EEN services API envelope {total, from, to, results}.
"""

import httpx

from catalogue_check.config import Catalogue
from catalogue_check.helpdesks import from_compliance
from catalogue_check.report import domains, helpdesk, inventory, service_entry

ENDPOINT = "https://x.example/services"


def _catalogue() -> Catalogue:
    return Catalogue(id="x-services", node="egi", name="X", type="service-catalogue",
                     protocol="een-services-api", endpoint=ENDPOINT, source="production")


def _item(n: int) -> dict:
    return {"id": f"x:{n:02d}", "service": {
        "name": f"Service {n:02d}", "webpage": f"https://x.example/{n}",
        "description": f"<p>Service number&nbsp;{n}</p>",
        "scientificDomains": [{"scientificDomain": "scientific_domain-natural_sciences"}],
        "categories": [{"category": "category-processing_and_analysis-data_analysis"}],
        "helpdeskEmail": "help@x.example"}}


def _server(total: int, page: int, honour_from: bool = True, serve: int | None = None):
    """A catalogue of `total` services, `page` per page unless quantity is given;
    only the first `serve` services (default: all) can actually be returned."""
    served = [_item(n) for n in range(1, (serve or total) + 1)]
    calls = []

    def handler(request: httpx.Request) -> httpx.Response:
        calls.append(dict(request.url.params))
        start = int(request.url.params.get("from", 0)) if honour_from else 0
        size = int(request.url.params.get("quantity", page))
        chunk = served[start:start + size]
        return httpx.Response(200, json={"total": total, "from": start,
                                         "to": start + len(chunk), "results": chunk})

    return httpx.Client(transport=httpx.MockTransport(handler)), calls


def test_inventory_reads_a_catalogue_of_one_page():
    client, calls = _server(total=6, page=10)
    inv = inventory(_catalogue(), client)
    assert (inv["total_declared"], inv["listed"], inv["complete"]) == (6, 6, True)
    assert inv["requests"] == 1
    assert calls == [{}]
    first = inv["services"][0]
    assert first == {"id": "x:01", "name": "Service 01", "abbreviation": "",
                     "webpage": "https://x.example/1", "summary": "Service number 1",
                     "domains": ["Natural sciences"], "categories": ["Data analysis"],
                     "contact": {"url": "mailto:help@x.example", "kind": "helpdesk email"}}
    assert inv["notes"] == []


def test_inventory_pages_with_from_and_quantity():
    client, calls = _server(total=21, page=10)
    inv = inventory(_catalogue(), client)
    assert (inv["listed"], inv["complete"], inv["requests"]) == (21, True, 2)
    assert calls[1] == {"from": "10", "quantity": "100"}
    assert [s["id"] for s in inv["services"]] == [f"x:{n:02d}" for n in range(1, 22)]
    assert inv["notes"] == []


def test_inventory_copes_with_a_server_that_ignores_from():
    client, _ = _server(total=34, page=10, honour_from=False)
    inv = inventory(_catalogue(), client)
    assert (inv["listed"], inv["complete"]) == (34, True)
    assert len({s["id"] for s in inv["services"]}) == 34
    assert any("ignored the from parameter" in n for n in inv["notes"])


def test_inventory_reports_a_listing_short_of_the_declared_total():
    client, _ = _server(total=5, page=10, serve=3)
    inv = inventory(_catalogue(), client)
    assert (inv["total_declared"], inv["listed"], inv["complete"]) == (5, 3, False)
    assert inv["requests"] == 2   # the second page brings nothing new and ends the listing
    assert any("total of 5, but 3" in n for n in inv["notes"])


def test_contacts_and_domains_of_the_services():
    def entry(**service) -> dict:
        return service_entry({"id": "x", "service": {"name": "X", **service}})

    page = entry(helpdeskPage="https://x.example/help", helpdeskEmail="h@x.example")
    assert page["contact"] == {"url": "https://x.example/help", "kind": "helpdesk page"}
    url_in_email = entry(helpdeskEmail="https://x.example/contact")
    assert url_in_email["contact"] == {"url": "https://x.example/contact", "kind": "helpdesk page"}
    public = entry(helpdeskEmail="not an address",
                   publicContacts=[{"email": "p@x.example"}], mainContact={"email": "m@x.example"})
    assert public["contact"] == {"url": "mailto:p@x.example", "kind": "public contact"}
    assert entry(securityContactEmail="s@x.example", webpage="https://x.example")["contact"] is None

    generic = {"scientificDomain": "scientific_domain-generic"}
    other = {"scientificDomain": "scientific_domain-other"}
    a = {**entry(scientificDomains=[generic, other]), "name": "A"}
    b = {**entry(scientificDomains=[generic]), "name": "B"}
    c = {**entry(), "name": "C"}
    rows = [{"node_name": "Node 1", "name": "Cat 1", "inventory": {"services": [b, a]}},
            {"node_name": "Node 2", "name": "Cat 2", "inventory": {"services": [c]}},
            {"node_name": "Node 3", "name": "Cat 3", "inventory": None}]
    grouped = domains(rows)
    assert list(grouped) == ["Generic", "No domain given", "Other"]
    assert [e["name"] for e in grouped["Generic"]] == ["A", "B"]
    assert grouped["No domain given"][0]["node_name"] == "Node 2"


def test_helpdesk_falls_back_on_the_node_landing_page():
    compliance = {"nodes": [
        {"id": "egi", "name": "EGI", "url": "https://egi.example/", "results": [
            {"point_id": "6", "verdict": "PASS",
             "evidence": ['"EGI Helpdesk" -> mailto:helpdesk@egi.example']}]},
        {"id": "cern", "name": "CERN", "url": "https://cern.example/", "results": [
            {"point_id": "6", "verdict": "PASS",
             "evidence": ['"Contact" -> https://cern.example/contact',
                          "followed: https://cern.example/contact -> HTTP 200"]}]},
        {"id": "geant", "name": "GÉANT", "url": "https://geant.example/", "results": [
            {"point_id": "6", "verdict": "FIREWALL", "evidence": ["HTTP 403"]}]},
    ]}
    nlp = {e["node"]: e for e in from_compliance(compliance)}
    assert nlp["egi"]["url"] == "mailto:helpdesk@egi.example"
    assert nlp["egi"]["kind"] == "helpdesk email"
    assert (nlp["cern"]["url"], nlp["cern"]["kind"]) == ("https://cern.example/contact",
                                                         "contact page")
    assert nlp["geant"]["url"] is None and nlp["geant"]["verdict"] == "FIREWALL"

    own = {"url": "https://hd.example/", "kind": "helpdesk page"}
    assert helpdesk({"contact": own, "node_helpdesk": nlp["egi"]})["source"] == "record"
    assert helpdesk({"contact": None, "node_helpdesk": nlp["egi"]}) == {
        "url": "mailto:helpdesk@egi.example", "kind": "helpdesk email",
        "source": "node landing page"}
    assert helpdesk({"contact": None, "node_helpdesk": nlp["geant"]}) is None
    assert helpdesk({"contact": None, "node_helpdesk": None}) is None

    rows = [{"node_name": "EGI", "name": "EGI Services", "node_helpdesk": nlp["egi"],
             "inventory": {"services": [{**service_entry(_item(1)), "contact": None}]}}]
    (entry,) = [e for list_ in domains(rows).values() for e in list_]
    assert helpdesk(entry)["url"] == "mailto:helpdesk@egi.example"
