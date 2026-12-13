"""The repositories a Research Product Catalogue provides.

A Research Product Catalogue is either one repository serving its own records
or an aggregator of records from other repositories. How its repositories are
found is set per catalogue in catalogues.yaml (`repositories.method`):

- self (the default): the catalogue is one repository. Its name is the
  repositoryName of the probe's Identify answer. Its number of records is
  asked with ListIdentifiers (metadataPrefix `prefix`, else oai_dc, else the
  first format of ListMetadataFormats): the completeListSize of the first
  resumptionToken when the catalogue reports it ("reported"), else the
  headers of every page, deleted ones left out ("counted"), within
  MAX_COUNT_PAGES pages and MAX_COUNT_SECONDS seconds.
- provenance: the records name their source in the standard OAI-PMH
  provenance container (<about><provenance><originDescription><baseURL>).
  Every record is read with ListRecords and the given metadataPrefix; each
  distinct origin baseURL (the innermost originDescription, the original
  source) is one repository, named by its own Identify answer when it is an
  OAI-PMH server, else by its host. Records without provenance come from the
  catalogue itself and are named after it.
  Optional `label`: an element of the metadata (Clark notation,
  {namespace}local) naming the source of a record. When a record has it, the
  label is the repository instead of the provenance origin (Data Terra's
  earthdata:source tells apart sources that share no provenance). Optional
  `urls`: label -> homepage, set by hand in catalogues.yaml, used before the
  site of the provenance origin.
- ckan-organizations: the aggregator lists its data providers as CKAN
  organizations (B2FIND). Each organization with at least one record is one
  repository; its URL is the first link of its description, else its page on
  the aggregator.

Each repository has `records` and `records_how`: "reported" or "counted"
(self), "read" (provenance: the records read), "provider" (ckan-organizations:
the aggregator's package_count), or None when no count was obtained.

Listing the repositories does not validate them.
"""

from __future__ import annotations

import re
import time
import xml.etree.ElementTree as ET
from urllib.parse import urlsplit

import httpx

from catalogue_check.config import Catalogue

OAI = "{http://www.openarchives.org/OAI/2.0/}"
PROV = "{http://www.openarchives.org/OAI/2.0/provenance}"
MAX_OAI_PAGES = 200      # ListRecords pages read at most per catalogue
MAX_SECONDS = 240        # time budget of a provenance harvest
MAX_IDENTIFY = 60        # origins looked up with Identify at most
CKAN_PAGE = 25           # organizations per page (CKAN's limit for all_fields)
MAX_CKAN_PAGES = 40
MAX_COUNT_PAGES = 100    # ListIdentifiers pages read at most to count records (self)
MAX_COUNT_SECONDS = 90   # time budget of that count
COUNT_TIMEOUT = 60.0     # per request: Zenodo takes ~25 s for its first page
LINK = re.compile(r"\]\((https?://[^\s)\"]+)")


def site_of(url: str) -> str:
    """https://host/path -> https://host/"""
    p = urlsplit(url)
    return f"{p.scheme}://{p.netloc}/" if p.scheme and p.netloc else ""


def _self(c: Catalogue, facts: dict) -> dict:
    return {
        "name": facts.get("repositoryName") or c.name,
        "url": c.website or site_of(c.display_endpoint or c.endpoint),
        "base_url": c.display_endpoint or c.endpoint,
        "records": None,
        "records_how": None,
        "source": "the catalogue itself",
    }


def _count(c: Catalogue, client: httpx.Client) -> tuple[int | None, str | None, int, list[str]]:
    """(records, how, requests, notes) of a self catalogue, from ListIdentifiers."""
    started = time.monotonic()
    prefix = (c.repositories or {}).get("prefix") or "oai_dc"
    params: dict = {"verb": "ListIdentifiers", "metadataPrefix": prefix}
    requests = counted = 0
    retried = False
    while True:
        if requests >= MAX_COUNT_PAGES or time.monotonic() - started > MAX_COUNT_SECONDS:
            return None, None, requests, [f"Records not counted: stopped after {requests} "
                                          f"ListIdentifiers pages ({counted} records so far)."]
        try:
            r = client.get(c.endpoint, params=params, timeout=COUNT_TIMEOUT)
            requests += 1
            root = ET.fromstring(r.content)
        except (httpx.HTTPError, ET.ParseError) as exc:
            return None, None, requests, [f"Records not counted: ListIdentifiers failed "
                                          f"({type(exc).__name__})."]
        err = root.find(f"{OAI}error")
        if err is not None:
            code = err.get("code", "")
            if code == "noRecordsMatch":
                return counted, "counted", requests, []
            if not retried and "resumptionToken" not in params:
                retried = True
                other = _first_prefix(c, client, exclude=prefix)
                requests += 1
                if other:
                    prefix = other
                    params = {"verb": "ListIdentifiers", "metadataPrefix": prefix}
                    continue
            return None, None, requests, [f"Records not counted: ListIdentifiers answered "
                                          f"OAI-PMH error {code}."]
        token = root.find(f".//{OAI}resumptionToken")
        size = token.get("completeListSize") if token is not None else None
        if "resumptionToken" not in params and size and size.strip().isdigit():
            return int(size), "reported", requests, []
        counted += sum(1 for h in root.iter(f"{OAI}header") if h.get("status") != "deleted")
        if token is None or not (token.text or "").strip():
            return counted, "counted", requests, []
        params = {"verb": "ListIdentifiers", "resumptionToken": token.text.strip()}


def _first_prefix(c: Catalogue, client: httpx.Client, exclude: str) -> str | None:
    try:
        r = client.get(c.endpoint, params={"verb": "ListMetadataFormats"}, timeout=COUNT_TIMEOUT)
        root = ET.fromstring(r.content)
    except (httpx.HTTPError, ET.ParseError):
        return None
    found = [t.strip() for e in root.iter(f"{OAI}metadataPrefix") if (t := e.text) and t.strip()]
    return next((x for x in found if x != exclude), None)


def _result(method: str, repos: list[dict], **kw) -> dict:
    repos.sort(key=lambda r: (-(r["records"] or 0), r["name"].casefold()))
    return {"method": method, "count": len(repos), "repositories": repos,
            "complete": kw.get("complete", True), "records_read": kw.get("records_read"),
            "records_declared": kw.get("records_declared"), "requests": kw.get("requests", 0),
            "seconds": kw.get("seconds", 0.0), "notes": kw.get("notes", [])}


def origin(record: ET.Element) -> str | None:
    """baseURL of the innermost originDescription of a record, if any."""
    od = record.find(f"{OAI}about/{PROV}provenance/{PROV}originDescription")
    if od is None:
        return None
    while (inner := od.find(f"{PROV}originDescription")) is not None:
        od = inner
    base = od.findtext(f"{PROV}baseURL")
    return base.strip() if base and base.strip() else None


def identify_name(base: str, client: httpx.Client) -> str | None:
    try:
        r = client.get(base, params={"verb": "Identify"}, timeout=15)
        name = ET.fromstring(r.content).findtext(f"{OAI}Identify/{OAI}repositoryName")
        return name.strip() if name and name.strip() else None
    except (httpx.HTTPError, ET.ParseError):
        return None


def _provenance(c: Catalogue, facts: dict, client: httpx.Client) -> dict:
    started = time.monotonic()
    prefix = c.repositories["prefix"]
    params: dict = {"verb": "ListRecords", "metadataPrefix": prefix}
    label = c.repositories.get("label")
    # key: ("label", value) for a labelled record, ("origin", baseURL or None)
    # otherwise; origins[key] counts the provenance origins seen under a label.
    counts: dict[tuple[str, str | None], int] = {}
    origins: dict[tuple[str, str | None], dict[str | None, int]] = {}
    notes: list[str] = []
    read = requests = 0
    declared: int | None = None
    complete = False
    while True:
        if requests >= MAX_OAI_PAGES or time.monotonic() - started > MAX_SECONDS:
            notes.append(f"Stopped after {requests} pages ({read} records); the list is "
                         "partial.")
            break
        try:
            r = client.get(c.endpoint, params=params)
            requests += 1
            root = ET.fromstring(r.content)
        except (httpx.HTTPError, ET.ParseError) as exc:
            notes.append(f"Page {requests + 1} failed ({type(exc).__name__}); the list is "
                         "partial.")
            break
        err = root.find(f"{OAI}error")
        if err is not None:
            notes.append(f"OAI-PMH error {err.get('code', '')}; the list is partial.")
            break
        for rec in root.iter(f"{OAI}record"):
            header = rec.find(f"{OAI}header")
            if header is not None and header.get("status") == "deleted":
                continue
            read += 1
            lab = None
            if label:
                lab = next((t.strip() for e in rec.iter(label) if (t := e.text) and t.strip()),
                           None)
            o = origin(rec)
            key = ("label", lab) if lab is not None else ("origin", o)
            counts[key] = counts.get(key, 0) + 1
            seen = origins.setdefault(key, {})
            seen[o] = seen.get(o, 0) + 1
        tok = root.find(f".//{OAI}resumptionToken")
        if tok is not None and tok.get("completeListSize", "").isdigit():
            declared = int(tok.get("completeListSize"))
        if tok is None or not (tok.text or "").strip():
            complete = True
            break
        params = {"verb": "ListRecords", "resumptionToken": tok.text.strip()}
    repos = []
    label_urls = c.repositories.get("urls") or {}
    for i, (key, n) in enumerate(sorted(counts.items(), key=lambda kv: -kv[1])):
        kind, value = key
        if kind == "label":
            lab = value
            # the most frequent provenance origin of the label's records, if any
            found = sorted(((c_, b) for b, c_ in origins[key].items() if b), reverse=True)
            base = found[0][1] if found else None
            url = label_urls.get(lab) or (site_of(base) if base else "")
            repos.append({"name": lab, "url": url or _self(c, facts)["url"],
                          "base_url": base or c.display_endpoint or c.endpoint, "records": n,
                          "records_how": "read",
                          "source": "source label of the records"
                          + (", OAI-PMH provenance" if base else "")})
            continue
        base = value
        if base is None:
            repos.append({**_self(c, facts), "name": c.name, "records": n,
                          "records_how": "read"})
            continue
        name = identify_name(base, client) if i < MAX_IDENTIFY else None
        requests += i < MAX_IDENTIFY
        repos.append({"name": name or urlsplit(base).netloc, "url": site_of(base),
                      "base_url": base, "records": n, "records_how": "read",
                      "source": "OAI-PMH provenance" + ("" if name else ", named by its host")})
    return _result("provenance", repos, complete=complete, records_read=read,
                   records_declared=declared, requests=requests,
                   seconds=round(time.monotonic() - started, 1), notes=notes)


def _ckan(c: Catalogue, client: httpx.Client) -> dict:
    started = time.monotonic()
    api = c.repositories["api"]
    site = site_of(api)
    orgs: list[dict] = []
    notes: list[str] = []
    complete = False
    requests = 0
    for page in range(MAX_CKAN_PAGES):
        try:
            r = client.get(api, params={"all_fields": "true", "limit": CKAN_PAGE,
                                        "offset": page * CKAN_PAGE})
            requests += 1
            batch = r.json().get("result") or []
        except (httpx.HTTPError, ValueError) as exc:
            notes.append(f"Page {page + 1} failed ({type(exc).__name__}); the list is partial.")
            break
        if not batch:
            complete = True
            break
        orgs += [o for o in batch if isinstance(o, dict)]
    repos, empty = [], 0
    for o in orgs:
        n = o.get("package_count") or 0
        if not n:
            empty += 1
            continue
        m = LINK.search(o.get("description") or "")
        repos.append({"name": o.get("title") or o.get("name") or "(no name)",
                      "url": m.group(1) if m else f"{site}organization/{o.get('name', '')}",
                      "base_url": None, "records": n, "records_how": "provider",
                      "source": "data provider" if m else
                      "data provider (no link given; its page on the aggregator)"})
    if empty:
        notes.append(f"{empty} data provider(s) without records left out.")
    return _result("ckan-organizations", repos, complete=complete,
                   records_read=sum(r["records"] for r in repos), requests=requests,
                   seconds=round(time.monotonic() - started, 1), notes=notes)


def repositories(c: Catalogue, facts: dict, client: httpx.Client) -> dict:
    method = (c.repositories or {}).get("method", "self")
    if method == "provenance":
        return _provenance(c, facts, client)
    if method == "ckan-organizations":
        return _ckan(c, client)
    started = time.monotonic()
    repo = _self(c, facts)
    if client is not None:
        repo["records"], repo["records_how"], requests, notes = _count(c, client)
    else:
        requests, notes = 0, []
    return _result("self", [repo], records_read=None, requests=requests,
                   seconds=round(time.monotonic() - started, 1), notes=notes)
