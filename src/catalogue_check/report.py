"""Per-catalogue results for the online report.

Two kinds of result, kept apart:

- configuration checks: what the test suite asserts about catalogues.yaml,
  evaluated entry by entry (no network);
- an availability probe: one HTTP request per endpoint (GET /services for a
  Service Catalogue, ?verb=Identify for an OAI-PMH base URL), made once more
  after RETRY_DELAY seconds when the first one fails, for whatever reason
  (the first attempt is kept under first_attempt). An answer shows
  that the endpoint is up and speaks the expected format, nothing about
  compliance or record quality;
- a service inventory, for Service Catalogues whose probe answered: every
  service the catalogue lists, read page by page with the EEN services API
  paging parameters (from, quantity), with its id, name, webpage, a short
  summary and its scientific domains. It shows what a catalogue contains; it
  does not validate the records;
- data providers and hosting repositories, for Research Product Catalogues
  whose probe answered: the different, unique data providers the catalogue
  gets its records from, and the hosting repositories that hold the records,
  by registry identifier (see catalogue_check.repositories).
"""

from __future__ import annotations

import base64
import html as html_lib
import json
import os
import re
import time
import xml.etree.ElementTree as ET
from dataclasses import asdict
from datetime import UTC, datetime
from pathlib import Path

import httpx

from catalogue_check import __version__
from catalogue_check.config import PROTOCOL_FOR_TYPE, Catalogue
from catalogue_check.repositories import repositories
from catalogue_check.rome import rome_time

# Node ids and names of eosc-basic-compliance's nodes.yaml (16 nodes), plus Latvia
# and Scholarly Commons.
NODE_NAMES = {
    "bbmri-eric": "BBMRI-ERIC",
    "cern": "CERN",
    "eosc-cz": "EOSC Node Czechia",
    "eosc-dto": "EOSC DTO (D4Science)",
    "data-terra": "Data Terra",
    "eosc-fi": "EOSC Finland",
    "panosc": "PaNOSC",
    "eudat": "EUDAT",
    "egi": "EGI",
    "geant": "GÉANT",
    "eosc-pl": "EOSC Node Poland",
    "eosc-it": "EOSC Node Italy",
    "eosc-sk": "EOSC Node Slovakia",
    "ebrains-ri": "EBRAINS-RI",
    "life-sciences-connect": "Life Sciences Connect",
    "eosc-de": "EOSC Node Germany",
    "eosc-lv": "EOSC Node Latvia",
    "scholarly-commons": "EOSC Node Scholarly Commons",
}

OAI_NS = "{http://www.openarchives.org/OAI/2.0/}"
TIMEOUT = 20.0
RETRY_DELAY = 30.0  # seconds before probing again an endpoint that did not answer


def config_checks(c: Catalogue) -> list[dict]:
    def check(key: str, label: str, passed: bool, detail: str = "") -> dict:
        return {"key": key, "label": label, "passed": passed, "detail": detail}

    out = [
        check("fields", "All required fields present", True,
              "id, node, name, type, protocol, endpoint, source"),
        check("node", "Node is a known EOSC Node", c.node in NODE_NAMES, c.node),
        check("protocol", "Protocol matches catalogue type",
              PROTOCOL_FOR_TYPE.get(c.type) == c.protocol, f"{c.type} → {c.protocol}"),
        check("https", "Endpoint uses HTTPS", c.endpoint.startswith("https://"), c.endpoint),
    ]
    if c.protocol == "oai-pmh":
        out.append(check("oai-base", "OAI-PMH base URL has no ?verb=",
                         "verb=" not in c.endpoint))
    if c.source == "resource-hub":
        out.append(check("source", "Resource Hub entry names its Hub record",
                         c.listed == {} and "Hub record 21.11166/" in c.note, c.source))
    elif c.source == "maintainer":
        out.append(check("source", "Maintainer entry says when it was added",
                         c.listed == {} and "Added on " in c.note, c.source))
    else:
        out.append(check("source", "Endpoint taken from the production sheet",
                         c.source == "production", c.source))
    return out


def _probe_services(r: httpx.Response) -> tuple[bool, str, dict]:
    try:
        body = r.json()
    except ValueError:
        return False, "Answered, but not with JSON", {}
    facts: dict = {}
    if isinstance(body, list):
        facts["items on first page"] = len(body)
    elif isinstance(body, dict):
        for k in ("total", "totalCount", "count"):
            if isinstance(body.get(k), int):
                facts["total declared"] = body[k]
                break
        for k in ("results", "items", "data", "services"):
            if isinstance(body.get(k), list):
                facts["items on first page"] = len(body[k])
                break
    return True, "Answered with JSON", facts


def _probe_oai(r: httpx.Response) -> tuple[bool, str, dict]:
    try:
        root = ET.fromstring(r.content)
    except ET.ParseError:
        return False, "Answered, but not with XML", {}
    err = root.find(f"{OAI_NS}error")
    if err is not None:
        return False, f"OAI-PMH error: {err.get('code', '')}", {}
    ident = root.find(f"{OAI_NS}Identify")
    if ident is None:
        return False, "XML without an Identify element", {}
    facts = {}
    for tag in ("repositoryName", "protocolVersion", "baseURL", "earliestDatestamp"):
        el = ident.find(f"{OAI_NS}{tag}")
        if el is not None and el.text:
            facts[tag] = el.text.strip()
    return True, "Answered Identify", facts


PAGE_SIZE = 100   # services asked for per page by the inventory
MAX_PAGES = 50    # hard stop for the inventory, whatever the server answers
SUMMARY_CHARS = 240


def _service_page(body: object) -> tuple[list[dict], int | None]:
    """The items of one page of a services response, and the declared total."""
    if isinstance(body, list):
        return [i for i in body if isinstance(i, dict)], None
    if not isinstance(body, dict):
        return [], None
    total = next((body[k] for k in ("total", "totalCount", "count")
                  if isinstance(body.get(k), int) and not isinstance(body.get(k), bool)), None)
    items = next((body[k] for k in ("results", "items", "data", "services")
                  if isinstance(body.get(k), list)), [])
    return [i for i in items if isinstance(i, dict)], total


def _plain(text: object) -> str:
    """Text without HTML tags or entities, on one line."""
    text = re.sub(r"<[^>]+>", " ", str(text or ""))
    return re.sub(r"\s+", " ", html_lib.unescape(text)).strip()


def _shorten(text: str, limit: int = SUMMARY_CHARS) -> str:
    if len(text) <= limit:
        return text
    cut = text[:limit].rsplit(" ", 1)[0].rstrip(",;:.")
    return cut + " …"


def _vocab_label(value: object, prefix: str) -> str:
    """'scientific_domain-natural_sciences' -> 'Natural sciences'."""
    v = str(value or "")
    if v.startswith(prefix):
        v = v[len(prefix):]
    v = v.replace("_", " ").replace("-", " · ").strip()
    return v[:1].upper() + v[1:]


EMAIL = re.compile(r"^[^@\s/]+@[^@\s/]+\.[^@\s/]+$")


def _contact(s: dict) -> dict | None:
    """Where a user can reach the service, from its record.

    In order: the helpdesk page, the helpdesk email (some catalogues put a URL
    there), then the first public contact's email. Security contacts and the
    main contact are not used. None when the record gives none of them.
    """
    def as_url(value: object, page: str, email: str) -> dict | None:
        v = str(value or "").strip()
        if v.startswith(("https://", "http://")):
            return {"url": v, "kind": page}
        if v.startswith("mailto:"):
            v = v[len("mailto:"):]
        if EMAIL.match(v):
            return {"url": "mailto:" + v, "kind": email}
        return None

    found = (as_url(s.get("helpdeskPage"), "helpdesk page", "helpdesk email")
             or as_url(s.get("helpdeskEmail"), "helpdesk page", "helpdesk email"))
    if found:
        return found
    for pc in s.get("publicContacts") or []:
        if isinstance(pc, dict) and (found := as_url(pc.get("email"), "public contact",
                                                      "public contact")):
            return found
    return None


def service_entry(item: dict) -> dict:
    """One service of a catalogue, reduced to what the results page shows."""
    s = item.get("service") if isinstance(item.get("service"), dict) else item
    domains = []
    for d in s.get("scientificDomains") or []:
        label = _vocab_label(d.get("scientificDomain") if isinstance(d, dict) else d,
                             "scientific_domain-")
        if label and label not in domains:
            domains.append(label)
    categories = []
    for cat in s.get("categories") or []:
        v = str(cat.get("category") if isinstance(cat, dict) else cat or "")
        label = _vocab_label(v.rsplit("-", 1)[-1], "") if v else ""
        if label and label not in categories:
            categories.append(label)
    summary = _plain(s.get("tagline")) or _shorten(_plain(s.get("description")))
    return {
        "id": str(item.get("id") or s.get("id") or ""),
        "name": _plain(s.get("name")) or "(no name)",
        "abbreviation": _plain(s.get("abbreviation")),
        "webpage": str(s.get("webpage") or "").strip(),
        "summary": summary,
        "domains": domains,
        "categories": categories,
        "contact": _contact(s),
    }


def inventory(c: Catalogue, client: httpx.Client) -> dict:
    """Every service a Service Catalogue lists, read page by page.

    The first request is the plain GET of the endpoint, as in the probe. While
    fewer services than the declared total have been read, the next page is
    asked for with from=<services read so far> and quantity=PAGE_SIZE. Items
    already seen are skipped, so a server that ignores `from` but honours
    `quantity` is still read completely; a page that brings nothing new ends
    the listing.
    """
    started = time.monotonic()
    services: dict[str, dict] = {}
    notes: list[str] = []
    requests = 0
    total = None
    ignored_from = False

    def add(items: list[dict]) -> int:
        new = 0
        for item in items:
            e = service_entry(item)
            key = e["id"] or f"#{len(services)}"
            if key not in services:
                services[key] = e
                new += 1
        return new

    params: dict | None = None
    while requests < MAX_PAGES:
        requests += 1
        try:
            r = client.get(c.endpoint, params=params)
            r.raise_for_status()
            body = r.json()
        except (httpx.HTTPError, ValueError) as exc:
            notes.append(f"Listing stopped after {len(services)} services: "
                         f"{type(exc).__name__} on request {requests}")
            break
        items, declared = _service_page(body)
        if total is None:
            total = declared
        if params and isinstance(body, dict) and body.get("from") not in (None, params["from"]):
            ignored_from = True
        if not add(items) and params:
            break
        if total is None or len(services) >= total:
            break
        params = {"from": len(services), "quantity": PAGE_SIZE}

    if ignored_from:
        notes.append("The server ignored the from parameter; the listing relied on quantity")
    if total is not None and len(services) != total:
        notes.append(f"Declares a total of {total}, but {len(services)} distinct services "
                     "could be listed")
    listed = sorted(services.values(), key=lambda e: e["name"].casefold())
    return {
        "total_declared": total,
        "listed": len(listed),
        "complete": total is None or len(listed) >= total,
        "requests": requests,
        "seconds": round(time.monotonic() - started, 2),
        "notes": notes,
        "services": listed,
    }


def probe(c: Catalogue, client: httpx.Client) -> dict:
    if c.protocol == "oai-pmh":
        url = c.endpoint + ("&" if "?" in c.endpoint else "?") + "verb=Identify"
    else:
        url = c.endpoint
    started = time.monotonic()
    try:
        r = client.get(url)
    except httpx.TimeoutException:
        return {"url": url, "outcome": "timeout", "summary": f"No answer within {TIMEOUT:.0f} s",
                "http_status": None, "seconds": round(time.monotonic() - started, 2), "facts": {},
                "observations": []}
    except httpx.HTTPError as exc:
        return {"url": url, "outcome": "error", "summary": type(exc).__name__,
                "http_status": None, "seconds": round(time.monotonic() - started, 2), "facts": {},
                "observations": []}
    seconds = round(time.monotonic() - started, 2)
    base = {"url": url, "http_status": r.status_code, "seconds": seconds,
            "content_type": r.headers.get("content-type", "")}
    if r.status_code != 200:
        return {**base, "outcome": "fail", "summary": f"HTTP {r.status_code}", "facts": {},
                "observations": []}
    ok, summary, facts = (_probe_oai if c.protocol == "oai-pmh" else _probe_services)(r)
    notes = []
    declared = facts.get("baseURL")
    if declared and declared != c.endpoint:
        notes.append(f"Identify declares baseURL {declared}, not the endpoint queried")
    return {**base, "outcome": "pass" if ok else "fail", "summary": summary, "facts": facts,
            "observations": notes}


def probe_with_retry(c: Catalogue, client: httpx.Client, delay: float | None = None) -> dict:
    """probe(), and once more after ``delay`` seconds if the first one
    failed. The second result is reported, with the first under first_attempt."""
    first = probe(c, client)
    if first["outcome"] == "pass":
        return first
    time.sleep(RETRY_DELAY if delay is None else delay)
    second = probe(c, client)
    keep = ("outcome", "summary", "http_status", "seconds")
    second["first_attempt"] = {k: first.get(k) for k in keep}
    return second


def run_url() -> str:
    """The page of this GitHub Actions run; empty when run elsewhere."""
    if not os.environ.get("GITHUB_RUN_ID"):
        return ""
    return (f"{os.environ['GITHUB_SERVER_URL']}/{os.environ['GITHUB_REPOSITORY']}"
            f"/actions/runs/{os.environ['GITHUB_RUN_ID']}")


def new_client() -> httpx.Client:
    return httpx.Client(timeout=TIMEOUT, follow_redirects=True,
                        headers={"User-Agent": f"eosc-catalogues-test/{__version__}",
                                 "Accept": "application/json, text/xml, */*"})


def contents(c: Catalogue, p: dict | None, client: httpx.Client,
             hosting: dict[str, dict[str, dict]] | None) -> tuple[dict | None, dict | None]:
    """(services, repositories) of a catalogue that answered its probe."""
    if not p or p["outcome"] != "pass":
        return None, None
    if c.protocol == "een-services-api":
        return inventory(c, client), None
    return None, repositories(c, p.get("facts") or {}, client, (hosting or {}).get(c.id))


def failing(data: dict) -> list[str]:
    """The ids of the catalogues that failed their last probe."""
    return [r["id"] for r in data["catalogues"]
            if r.get("probe") and r["probe"]["outcome"] != "pass"]


def retest(data: dict, catalogues: list[Catalogue], client: httpx.Client,
           hosting: dict[str, dict[str, dict]] | None = None) -> list[str]:
    """Probe again, once, the catalogues of ``data`` that failed, and update
    ``data`` with the answers that differ. Returns the ids that changed.

    A catalogue that answers again also gets its services or repositories, and
    the summaries are made again. The results stay those of the full run
    (``generated``); a changed catalogue says when it was tested again, and how
    it had failed in the full run, under ``retest``. The same failure as before
    changes nothing.
    """
    config = {c.id: c for c in catalogues}
    keep = ("outcome", "summary", "http_status", "seconds")
    ids = set(failing(data))
    changed = []
    for row in data["catalogues"]:
        c = config.get(row["id"])
        if row["id"] not in ids or c is None:
            continue
        old, new = row["probe"], probe(c, client)
        if all(old.get(k) == new.get(k) for k in keep[:3]):
            continue
        first = (row.get("retest") or {}).get("full_run") or {k: old.get(k) for k in keep}
        inv, repos = contents(c, new, client, hosting)
        row.update(probe=new, inventory=inv, repositories=repos, retest={
            "at": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "run_url": run_url(), "full_run": first})
        changed.append(row["id"])
    if changed:
        data["repository_summary"] = repository_summary(data["catalogues"])
        data["hosting_summary"] = hosting_summary(data["catalogues"])
    return changed


def build(catalogues: list[Catalogue], do_probe: bool, tests: dict | None,
          helpdesks: dict[str, dict] | None = None,
          hosting: dict[str, dict[str, dict]] | None = None) -> dict:
    rows = []
    with new_client() as client:
        for c in catalogues:
            p = probe_with_retry(c, client) if do_probe else None
            inv, repos = contents(c, p, client, hosting)
            rows.append({
                **asdict(c),
                "node_name": NODE_NAMES.get(c.node, c.node),
                "checks": config_checks(c),
                "probe": p,
                "inventory": inv,
                "repositories": repos,
                "node_helpdesk": (helpdesks or {}).get(c.node),
            })
    return {
        "generated": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "version": __version__,
        "tests": tests,
        "commit": os.environ.get("GITHUB_SHA", ""),
        "run_url": run_url(),
        "catalogues": rows,
        "repository_summary": repository_summary(rows),
        "hosting_summary": hosting_summary(rows),
    }


def junit_summary(path: Path) -> dict:
    root = ET.parse(path).getroot()
    suite = root if root.tag == "testsuite" else root.find("testsuite")
    cases = []
    for tc in suite.iter("testcase"):
        outcome = "passed"
        if tc.find("failure") is not None or tc.find("error") is not None:
            outcome = "failed"
        elif tc.find("skipped") is not None:
            outcome = "skipped"
        cases.append({"name": tc.get("name"), "file": tc.get("classname"), "outcome": outcome})
    return {
        "total": len(cases),
        "passed": sum(c["outcome"] == "passed" for c in cases),
        "failed": sum(c["outcome"] == "failed" for c in cases),
        "skipped": sum(c["outcome"] == "skipped" for c in cases),
        "cases": cases,
    }


def write(data: dict, out: Path) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


TYPE_LABELS = {"service-catalogue": "Service", "research-product-catalogue": "Research product"}
PAGE_URL = "https://marioreale.github.io/eosc-catalogues-test/"
PREVIEW_URL = (
    "https://htmlpreview.github.io/?https://github.com/"
    "marioreale/eosc-catalogues-test/blob/main/results/index.html"
)


def _cell(text: str) -> str:
    return text.replace("|", "\\|").replace("<", "&lt;").replace(">", "&gt;")


def _probe_cell(p: dict | None, retest: dict | None = None) -> str:
    if not p:
        return "not probed"
    if p["outcome"] == "pass":
        verdict = "Up · note" if p.get("observations") else "Up"
    elif p["outcome"] == "timeout":
        verdict = "Timeout"
    else:
        verdict = "Down"
    status = f"HTTP {p['http_status']} · " if p.get("http_status") else ""
    first = p.get("first_attempt")
    again = f"; 2nd attempt, the 1st: {first['summary']}" if first else ""
    tested_again = (f"; tested again {rome_time(retest['at'])}, in the full run: "
                    f"{retest['full_run']['summary']}" if retest else "")
    return f"{verdict} ({status}{p['seconds']} s{again}{tested_again})"


def _services_cell(inv: dict | None) -> str:
    if not inv:
        return ""
    if inv["complete"] or inv["total_declared"] is None:
        return f"{inv['listed']} listed"
    return f"{inv['listed']} of {inv['total_declared']} listed"


def _repos_cell(rep: dict | None) -> str:
    if not rep:
        return ""
    word = "data provider" if rep["count"] == 1 else "data providers"
    partial = "" if rep["complete"] else " (partial)"
    host = rep.get("hosting")
    if host:
        partial += f", {host['count']} hosting " + (
            "repository" if host["count"] == 1 else "repositories")
    return f"{rep['count']} {word}{partial}"


def _repo_key(x: dict) -> str:
    """A repository found by several catalogues is one: same homepage, scheme,
    www. and trailing slash aside; without a homepage, same name."""
    url = (x.get("url") or "").strip().lower()
    url = re.sub(r"^https?://(www\.)?", "", url).rstrip("/")
    return url or "name:" + (x.get("name") or "").strip().casefold()


def repository_summary(rows: list[dict]) -> dict:
    """The unique data providers of the Research Product Catalogues, per node and
    in all, merged across catalogues (see _repo_key)."""
    def merge(found: list[tuple[dict, dict]]) -> list[dict]:
        out: dict[str, dict] = {}
        for r, x in found:
            k = _repo_key(x)
            m = out.setdefault(k, {"name": x["name"], "url": x.get("url") or "",
                                   "base_url": x.get("base_url"), "records": None,
                                   "records_how": None, "records_from": None,
                                   "found_by": []})
            # The catalogues that find the same repository see the same records,
            # so the largest count is kept, not their sum.
            n = x.get("records")
            if n is not None and (m["records"] is None or n > m["records"]):
                m["records"], m["records_how"], m["records_from"] = (
                    n, x.get("records_how"), r["name"])
            m["found_by"].append({"catalogue": r["name"], "node_name": r["node_name"],
                                  "source": x.get("source") or "", "records": n,
                                  "records_how": x.get("records_how")})
        return sorted(out.values(), key=lambda m: (-(m["records"] or 0), m["name"].casefold()))

    found = [r for r in rows if r.get("repositories")]
    nodes: dict[str, dict] = {}
    for r in found:
        n = nodes.setdefault(r["node"], {"node": r["node"], "node_name": r["node_name"],
                                         "catalogues": [], "pairs": []})
        n["catalogues"].append(r["name"])
        n["pairs"] += [(r, x) for x in r["repositories"]["repositories"]]
    per_node = []
    for n in nodes.values():
        repos = merge(n.pop("pairs"))
        per_node.append({**n, "count": len(repos), "repositories": repos})
    per_node.sort(key=lambda n: (-n["count"], n["node_name"].casefold()))
    every = merge([(r, x) for r in found for x in r["repositories"]["repositories"]])
    listed = sum(r["repositories"]["count"] for r in found)
    return {"nodes": per_node, "total": {
        "nodes": len(per_node), "catalogues": len(found), "listed": listed,
        "count": len(every), "repositories": every,
        "complete": all(r["repositories"]["complete"] for r in found)}}


def _hosting_keys(x: dict) -> list[str]:
    """The keys a hosting repository is matched by: its registry identifier and
    its homepage (see _repo_key), whichever it has."""
    keys = [f"id:{x['id'].strip().lower()}"] if x.get("id") else []
    if x.get("url") or not keys:
        keys.append(_repo_key(x))
    return keys


def hosting_summary(rows: list[dict]) -> dict:
    """The unique hosting repositories of the Research Product Catalogues, per
    node and in all. Two entries are one repository when they share a registry
    identifier or a homepage (one shared key is enough, so a repository known
    by its identifier in one catalogue and by its homepage in another is merged
    through a third that gives both)."""
    def merge(found: list[tuple[dict, dict]]) -> list[dict]:
        parent = list(range(len(found)))

        def root(i: int) -> int:
            while parent[i] != i:
                parent[i] = parent[parent[i]]
                i = parent[i]
            return i
        first: dict[str, int] = {}
        for i, (_, x) in enumerate(found):
            for k in _hosting_keys(x):
                if k in first:
                    parent[root(i)] = root(first[k])
                else:
                    first[k] = i
        groups: dict[int, list[int]] = {}
        for i in range(len(found)):
            groups.setdefault(root(i), []).append(i)
        out = []
        for members in groups.values():
            items = [found[i] for i in members]
            best = max(items, key=lambda rx: rx[1].get("records") or -1)
            m = {"name": best[1]["name"],
                 "url": next((x.get("url") for _, x in items if x.get("url")), ""),
                 "id": next((x.get("id") for _, x in items if x.get("id")), None),
                 "records": best[1].get("records"), "records_how": best[1].get("records_how"),
                 "records_from": best[0]["name"] if best[1].get("records") is not None else None,
                 "found_by": [{"catalogue": r["name"], "node_name": r["node_name"],
                               "source": x.get("source") or "", "records": x.get("records"),
                               "records_how": x.get("records_how"),
                               "providers": x.get("providers") or []} for r, x in items]}
            m["id_url"] = next((x.get("id_url") for _, x in items if x.get("id") == m["id"]), "")
            # The catalogues that find the same repository see the same records,
            # so the largest count is kept, not their sum.
            out.append(m)
        return sorted(out, key=lambda m: (-(m["records"] or 0), m["name"].casefold()))

    found = [r for r in rows if (r.get("repositories") or {}).get("hosting")]
    nodes: dict[str, dict] = {}
    for r in found:
        n = nodes.setdefault(r["node"], {"node": r["node"], "node_name": r["node_name"],
                                         "catalogues": [], "pairs": []})
        n["catalogues"].append(r["name"])
        n["pairs"] += [(r, x) for x in r["repositories"]["hosting"]["repositories"]]
    per_node = []
    for n in nodes.values():
        repos = merge(n.pop("pairs"))
        per_node.append({**n, "count": len(repos), "repositories": repos})
    per_node.sort(key=lambda n: (-n["count"], n["node_name"].casefold()))
    every = merge([(r, x) for r in found for x in r["repositories"]["hosting"]["repositories"]])
    hs = [r["repositories"]["hosting"] for r in found]
    return {"nodes": per_node, "total": {
        "nodes": sum(1 for n in per_node if n["count"]), "catalogues": len(found),
        "listed": sum(h["count"] for h in hs), "count": len(every),
        "identified": sum(1 for m in every if m["id"]), "repositories": every,
        "notes": [f"{r['name']}: {note}" for r in found
                  for note in r["repositories"]["hosting"]["notes"]],
        "complete": all(h["complete"] for h in hs)}}


def _repo_summary_lines(summary: dict, hosting: dict | None = None) -> list[str]:
    t = summary["total"]
    h = (hosting or {}).get("total")
    lines = ["", "## Research products: unique data providers", "",
             f"**{t['count']} unique data providers** from **{t['nodes']} contributing "
             f"nodes** ({t['catalogues']} Research Product Catalogues): the sources the",
             "catalogues get their records from, a repository or, for an aggregator, a",
             "harvesting source that may gather several repositories. A data provider",
             f"found by more than one catalogue is counted once ({t['listed']} found in all)."]
    if h:
        lines += [f"They hold their records in **{h['count']} hosting repositories**, named by",
                  "the records' repository identifier and merged by identifier or homepage",
                  f"across catalogues ({h['identified']} with a registry identifier)."]
        if h["notes"]:
            lines += [""] + [f"- {n}" for n in h["notes"]]
    by_node = {n["node"]: n["count"] for n in (hosting or {}).get("nodes", [])}
    lines += ["", "| Node | Research Product Catalogues | Unique data providers"
              + (" | Hosting repositories |" if h else " |"),
              "|---|---|---|" + ("---|" if h else "")]
    for n in summary["nodes"]:
        lines.append(f"| {_cell(n['node_name'])} | {_cell(', '.join(n['catalogues']))} "
                     f"| {n['count']} |" + (f" {by_node.get(n['node'], '')} |" if h else ""))
    lines.append(f"| **All {t['nodes']} nodes** | {t['catalogues']} | **{t['count']}** |"
                 + (f" **{h['count']}** |" if h else ""))
    return lines


def _repo_lines(rows: list[dict]) -> list[str]:
    lines = ["", "## Data providers of each Research Product Catalogue", "",
             "Found in this run by the method set in `catalogues.yaml` (`repositories`):",
             "the catalogue itself, the OAI-PMH provenance or source label of its",
             "records, or the aggregator's data providers. Sorted by number of records.",
             "Records: read from the records (provenance), the aggregator's count (data",
             "providers), or, for a catalogue that is one repository, the total its",
             "ListIdentifiers answer reports (reported) or the identifiers listed (counted).",
             ""]
    for r in rows:
        rep = r["repositories"]
        lines += ["<details>",
                  f"<summary>{_cell(r['node_name'])} · {_cell(r['name'])}: "
                  f"{_repos_cell(rep)} ({rep['method']})</summary>", ""]
        lines += [f"- {n}" for n in rep["notes"]]
        if rep["notes"]:
            lines.append("")
        lines += ["| # | Data provider | Homepage URL | OAI-PMH or source URL | Records"
                  " | How found |", "|---|---|---|---|---|---|"]
        for i, x in enumerate(rep["repositories"], 1):
            url = x.get("url") or ""
            url = f"<{url}>" if url.startswith(("https://", "http://")) else ""
            base = f"`{_cell(x['base_url'])}`" if x.get("base_url") else ""
            n = "" if x.get("records") is None else f"{x['records']:,}"
            if n and x.get("records_how") in ("reported", "counted"):
                n += f" ({x['records_how']})"
            lines.append(f"| {i} | {_cell(x['name'])} | {url} | {base} | {n} "
                         f"| {_cell(x['source'])} |")
        host = rep.get("hosting")
        if host and host["method"] != "self":
            lines += ["", f"Hosting repositories: {host['count']}, by the repository identifier"
                      " of the records.", ""]
            lines += [f"- {n}" for n in host["notes"]]
            if host["notes"]:
                lines.append("")
            lines += ["| # | Hosting repository | Repository URL | Registry identifier"
                      " | Records | Data provider |", "|---|---|---|---|---|---|"]
            for i, x in enumerate(host["repositories"], 1):
                url = x.get("url") or ""
                url = f"<{url}>" if url.startswith(("https://", "http://")) else ""
                rid = (f"[{_cell(x['id'])}]({x['id_url']})" if x.get("id_url")
                       else _cell(x.get("id") or ""))
                n = "" if x.get("records") is None else f"{x['records']:,}"
                lines.append(f"| {i} | {_cell(x['name'])} | {url} | {rid} | {n} "
                             f"| {_cell(', '.join(x.get('providers') or []))} |")
        lines += ["", "</details>", ""]
    return lines


def domains(rows: list[dict]) -> dict[str, list[dict]]:
    """The listed services grouped by scientific domain, each with its node.

    A service with several domains appears under each of them; one with none
    under "No domain given". Domains are ordered by number of services, with
    "Other" last.
    """
    out: dict[str, list[dict]] = {}
    for r in rows:
        for sv in (r.get("inventory") or {}).get("services", []):
            for d in sv["domains"] or ["No domain given"]:
                out.setdefault(d, []).append({**sv, "node_name": r["node_name"],
                                              "catalogue": r["name"],
                                              "node_helpdesk": r.get("node_helpdesk")})
    for list_ in out.values():
        list_.sort(key=lambda e: (e["name"].casefold(), e["node_name"]))
    return dict(sorted(out.items(), key=lambda kv: (kv[0] == "Other", -len(kv[1]), kv[0])))


def helpdesk(e: dict) -> dict | None:
    """The helpdesk contact of a service: its record's, else its node's (NLP).

    Returns {url, kind, source}, source being "record" or "node landing page";
    None when neither gives one.
    """
    if c := e.get("contact"):
        return {**c, "source": "record"}
    n = e.get("node_helpdesk") or {}
    if n.get("url"):
        return {"url": n["url"], "kind": n.get("kind") or "helpdesk page",
                "source": "node landing page"}
    return None


def _helpdesk_cell(e: dict) -> str:
    h = helpdesk(e)
    if not h:
        return "none found"
    link = f"[{_cell(h['url'].removeprefix('mailto:'))}]({h['url']})"
    return link if h["source"] == "record" else f"{link} (node helpdesk, NLP)"


def _domain_lines(rows: list[dict]) -> list[str]:
    lines = ["", "## Services by scientific domain", "",
             "A service with several domains is counted under each of them. The service URL",
             "is the webpage of the record. The helpdesk contact is the record's helpdesk",
             "page, else its helpdesk email, else its first public contact; when the record",
             "gives none, the node helpdesk found on the node landing page (NLP).", "",
             "| Domain | Services | Providing nodes |", "|---|---|---|"]
    grouped = domains(rows)
    for d, list_ in grouped.items():
        nodes: dict[str, int] = {}
        for e in list_:
            nodes[e["node_name"]] = nodes.get(e["node_name"], 0) + 1
        by_node = ", ".join(f"{n} ({c})" for n, c in
                            sorted(nodes.items(), key=lambda kv: (-kv[1], kv[0])))
        lines.append(f"| {_cell(d)} | {len(list_)} | {_cell(by_node)} |")
    for d, list_ in grouped.items():
        lines += ["", "<details>", f"<summary>{_cell(d)}: {len(list_)} services</summary>", "",
                  "| # | Service | Node | Service URL | Helpdesk contact |",
                  "|---|---|---|---|---|"]
        for i, e in enumerate(list_, 1):
            web = e.get("webpage") or ""
            web = f"<{web}>" if web.startswith(("https://", "http://")) else "none in the record"
            lines.append(f"| {i} | {_cell(e['name'])} | {_cell(e['node_name'])} | {web} "
                         f"| {_helpdesk_cell(e)} |")
        lines += ["", "</details>"]
    return lines


def markdown(data: dict) -> str:
    """The results as Markdown, for reading on GitHub next to the copy of the page."""
    rows = data["catalogues"]
    probed = [r for r in rows if r["probe"]]
    up = sum(r["probe"]["outcome"] == "pass" for r in probed)
    checks = [c for r in rows for c in r["checks"]]
    lines = [
        "# Results",
        "",
        f"The same results as the [results page]({PAGE_URL}), updated by the",
        "`results page` workflow on every run.",
        "",
        f"**[Open the copy of the page in this directory]({PREVIEW_URL})**",
        "(shown through HTML Preview, since GitHub displays HTML files as source).",
        "",
        "- `index.html`: the whole results page in one self-contained file, with styles,",
        "  script, data and logos inlined. It shows the same page when opened through the",
        "  links above, from a clone, or after download (web fonts load when online).",
        "  GitHub itself shows HTML files as source code, not as pages.",
        "- `results.json`: the data of the run.",
        "- `README.md`: this summary.",
        "",
        f"Generated {rome_time(data['generated'])}"
        + (f" from commit `{data['commit'][:7]}`" if data.get("commit") else "")
        + (f" ([CI run]({data['run_url']}))" if data.get("run_url") else "") + ".",
        "",
        f"- Catalogues: {len(rows)} from {len({r['node'] for r in rows})} nodes",
        f"- Configuration checks passed: {sum(c['passed'] for c in checks)} of {len(checks)}",
        f"- Endpoints that answered the probe: {up} of {len(probed)}",
    ]
    t = data.get("tests")
    if t:
        lines.append(f"- Tests: {t['passed']} passed, {t['failed']} failed, "
                     f"{t['skipped']} skipped, of {t['total']}")
    inventories = [r for r in rows if r.get("inventory")]
    if inventories:
        lines.append(f"- Services listed: {sum(r['inventory']['listed'] for r in inventories)}"
                     f" from {len(inventories)} Service Catalogues")
    with_repos = [r for r in rows if r.get("repositories")]
    if with_repos:
        lines.append(f"- Data providers: {sum(r['repositories']['count'] for r in with_repos)}"
                     f" from {len(with_repos)} Research Product Catalogues")
    lines += ["", "| Node | Catalogue | Type | Checks | Probe | Services or data providers"
              " | Notes |",
              "|---|---|---|---|---|---|---|"]
    for r in rows:
        ok = sum(c["passed"] for c in r["checks"])
        endpoint = r.get("display_endpoint") or r["endpoint"]
        notes = _cell("; ".join((r["probe"] or {}).get("observations") or []))
        kind = TYPE_LABELS.get(r["type"], r["type"])
        lines.append(
            f"| {_cell(r['node_name'])} | [{_cell(r['name'])}]({endpoint}) | {kind}"
            f" | {ok}/{len(r['checks'])} | {_probe_cell(r['probe'], r.get('retest'))}"
            f" | {_services_cell(r.get('inventory')) or _repos_cell(r.get('repositories'))}"
            f" | {notes} |")
    if inventories:
        lines += _domain_lines(inventories)
    if inventories:
        lines += ["", "## Services listed by each Service Catalogue", "",
                  "Read from each catalogue's services API in this run, sorted by name.", ""]
        for r in inventories:
            inv = r["inventory"]
            lines += ["<details>",
                      f"<summary>{_cell(r['node_name'])} · {_cell(r['name'])}: "
                      f"{_services_cell(inv)}</summary>", ""]
            lines += [f"- {n}" for n in inv["notes"]]
            if inv["notes"]:
                lines.append("")
            lines += ["| # | Service | Id | Scientific domains |", "|---|---|---|---|"]
            for i, sv in enumerate(inv["services"], 1):
                name = _cell(sv["name"])
                if sv["webpage"].startswith(("http://", "https://")):
                    name = f"[{name}]({sv['webpage'].replace(' ', '%20')})"
                lines.append(f"| {i} | {name} | `{_cell(sv['id'])}` | "
                             f"{_cell(', '.join(sv['domains']))} |")
            lines += ["", "</details>", ""]
    if with_repos:
        lines += _repo_summary_lines(repository_summary(rows), hosting_summary(rows))
        lines += _repo_lines(with_repos)
    lines += ["", "A green probe only means the endpoint is up and speaks the expected format;",
              "none of this is a compliance verdict.", ""]
    return "\n".join(lines)


def bundle(site: Path) -> str:
    """The results page as one self-contained HTML file.

    Stylesheet, script, data, pop-up texts and logos are inlined, so the file
    shows the same page wherever it is opened: from a clone, after download,
    or through an HTML preview of the file on GitHub. Web fonts still load
    from their providers when online.
    """
    def data_uri(path: Path) -> str:
        return "data:image/png;base64," + base64.b64encode(path.read_bytes()).decode()

    def script_json(value: object) -> str:
        return json.dumps(value, ensure_ascii=False).replace("</", "<\\/")

    html = (site / "index.html").read_text(encoding="utf-8")
    css = (site / "style.css").read_text(encoding="utf-8")
    js = (site / "app.js").read_text(encoding="utf-8")
    files = {name: json.loads((site / name).read_text(encoding="utf-8"))
             for name in ("results.json", "check-descriptions.json", "test-descriptions.json")}
    logos = {p.stem: data_uri(p) for p in sorted((site / "logos").glob("*.png"))}
    shim = (
        "<script>\n"
        f"window.EMBEDDED_FILES = {script_json(files)};\n"
        f"window.EMBEDDED_LOGOS = {script_json(logos)};\n"
        "(() => {\n"
        "  const realFetch = window.fetch ? window.fetch.bind(window) : null;\n"
        "  window.fetch = (url, opts) => {\n"
        "    const name = String(url).split('?')[0];\n"
        "    if (name in window.EMBEDDED_FILES) {\n"
        "      return Promise.resolve(new Response(JSON.stringify(window.EMBEDDED_FILES[name]),\n"
        "        { status: 200, headers: { 'Content-Type': 'application/json' } }));\n"
        "    }\n"
        "    return realFetch(url, opts);\n"
        "  };\n"
        "})();\n"
        "</script>\n"
    )
    html = re.sub(r'<link rel="stylesheet" href="style\.css[^"]*">',
                  lambda _: f"<style>\n{css}\n</style>", html)
    inline_js = "<script>\n" + js.replace("</script", "<\\/script") + "\n</script>"
    html = re.sub(r'<script src="app\.js[^"]*"></script>', lambda _: shim + inline_js, html)
    logo = data_uri(site / "eosc-federation-logo.png")
    html = html.replace('src="eosc-federation-logo.png"', f'src="{logo}"')
    return html
