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
  Optional `set`: {id, name, url}, when the node's records are one OAI-PMH set
  of a larger repository (a Zenodo community). Only that set is counted, and the
  data provider has its name and homepage; the hosting repository is still the
  whole repository. A set without records is reported in a note, not counted
  as 0.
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

What this lists are the catalogue's data providers: the sources it collects
records from. A data provider can itself gather several repositories (B2FIND's
CESSDA gathers the national social science archives). The result also has
`hosting`: the hosting repositories, the services where the records are kept,
as far as the catalogue declares them:

- ckan-organizations: the repositoryID of the records (a re3data, FAIRsharing,
  OpenDOAR or ROR identifier), counted with one facet query; each identifier is
  one hosting repository, named by the repositoryName of its records. The names
  come from hosting-repositories.yaml (see hosting.py); only identifiers not in
  it are looked up, one request each, within MAX_HOSTING_SECONDS. An identifier
  whose name was not obtained is still counted, and shown by its identifier.
  Records without a repositoryID are left out, and the coverage says how many.
- self: the catalogue itself, with the registry identifier set in
  catalogues.yaml (`repositories.id`), if any.
- provenance: the same list as the data providers; the records name no other.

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
MAX_HOSTING_SECONDS = 120  # time budget to look up the names of new repository identifiers


def id_url(rid: str | None) -> str:
    """The registry page of a repository identifier."""
    if not rid:
        return ""
    scheme, _, value = rid.partition(":")
    if scheme == "re3data":
        return f"https://www.re3data.org/repository/{value}"
    if scheme == "fairsharing":
        return (f"https://doi.org/{value}" if value.startswith("10.")
                else f"https://fairsharing.org/{value}")
    if scheme == "opendoar":
        return f"https://v2.sherpa.ac.uk/id/repository/{value}"
    return rid if rid.startswith(("https://", "http://")) else ""


def site_of(url: str) -> str:
    """https://host/path -> https://host/"""
    p = urlsplit(url)
    return f"{p.scheme}://{p.netloc}/" if p.scheme and p.netloc else ""


def _self(c: Catalogue, facts: dict) -> dict:
    """The repository behind a catalogue: all of it, whatever set is counted."""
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
    oai_set = ((c.repositories or {}).get("set") or {}).get("id")
    only = {"set": oai_set} if oai_set else {}
    params: dict = {"verb": "ListIdentifiers", "metadataPrefix": prefix, **only}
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
            if code == "noRecordsMatch" and oai_set:
                return None, None, requests, [f"Records not counted: the OAI-PMH set {oai_set} "
                                              "has no records or does not exist."]
            if code == "noRecordsMatch":
                return counted, "counted", requests, []
            if not retried and "resumptionToken" not in params:
                retried = True
                other = _first_prefix(c, client, exclude=prefix)
                requests += 1
                if other:
                    prefix = other
                    params = {"verb": "ListIdentifiers", "metadataPrefix": prefix, **only}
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


def _ckan(c: Catalogue, client: httpx.Client, names: dict[str, dict]) -> dict:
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
    result = _result("ckan-organizations", repos, complete=complete,
                     records_read=sum(r["records"] for r in repos), requests=requests,
                     seconds=round(time.monotonic() - started, 1), notes=notes)
    providers = {}
    for o in orgs:
        m = LINK.search(o.get("description") or "")
        providers[o.get("name")] = (o.get("title") or o.get("name") or "",
                                    m.group(1) if m else "")
    result["hosting"] = _ckan_hosting(api, providers, client, names)
    return result


def _facets(client: httpx.Client, url: str, params: dict) -> tuple[int, dict[str, list]]:
    r = client.get(url, params={"rows": 0, **params})
    r.raise_for_status()
    res = r.json().get("result") or {}
    facets = {k: [(i.get("name"), i.get("count") or 0) for i in (v.get("items") or [])]
              for k, v in (res.get("search_facets") or {}).items()}
    return int(res.get("count") or 0), facets


def search_url(api: str) -> str:
    """The package_search address next to a CKAN organization_list address."""
    return api.rsplit("/", 1)[0] + "/package_search"


def hosting_ids(client: httpx.Client, search: str) -> tuple[int, list[tuple[int, str]]]:
    """The records of a CKAN aggregator, and each repositoryID they declare with
    its number of records, the largest first. One request."""
    total, f = _facets(client, search, {"facet.field": '["repositoryID"]', "facet.limit": -1})
    return total, sorted(((n, rid) for rid, n in f.get("repositoryID", []) if rid and n),
                         key=lambda t: (-t[0], t[1]))


def hosting_details(client: httpx.Client, search: str, rid: str) -> dict | None:
    """The name of a repositoryID and the organizations that hold it, or None
    when the aggregator did not answer. One request."""
    try:
        _, g = _facets(client, search, {"fq": f'repositoryID:"{rid}"', "facet.limit": 5,
                                        "facet.field": '["organization","repositoryName"]'})
    except (httpx.HTTPError, ValueError):
        return None
    names = [x for x, _ in g.get("repositoryName", []) if x]
    return {"name": names[0] if names else None,
            "organizations": [o for o, _ in g.get("organization", []) if o]}


def _ckan_hosting(api: str, providers: dict[str, tuple[str, str]], client: httpx.Client,
                  names: dict[str, dict]) -> dict:
    """Hosting repositories of a CKAN aggregator, from the repositoryID of its records."""
    started = time.monotonic()
    search = search_url(api)
    notes: list[str] = []
    try:
        total, ids = hosting_ids(client, search)
    except (httpx.HTTPError, ValueError) as exc:
        return {**_result("repository-id", [], complete=False, requests=1,
                          notes=[f"Repository identifiers not read ({type(exc).__name__})."]),
                "records_with_id": None, "records_total": None}
    requests = 1
    found: list[dict] = []
    unnamed = 0
    for n, rid in ids:
        details = names.get(rid)
        if details is None and time.monotonic() - started <= MAX_HOSTING_SECONDS:
            details = hosting_details(client, search, rid)
            requests += 1
        unnamed += details is None
        details = details or {}
        found.append({"id": rid, "records": n, "orgs": details.get("organizations") or [],
                      "name": details.get("name")})
    if unnamed:
        notes.append(f"{unnamed} of {len(ids)} repositories shown by their identifier only: the "
                     "aggregator did not give their name in time.")
    ids_of: dict[str, set[str]] = {}
    for x in found:
        for o in x["orgs"]:
            ids_of.setdefault(o, set()).add(x["id"])
    repos = []
    for x in found:
        # The data provider's homepage is the repository's only when the two
        # are one: one provider holds the identifier, and only this one.
        one = x["orgs"][0] if len(x["orgs"]) == 1 and len(ids_of[x["orgs"][0]]) == 1 else None
        home = providers.get(one, ("", ""))[1] if one else ""
        repos.append({"name": x["name"] or x["id"], "url": home, "base_url": None,
                      "id": x["id"], "id_url": id_url(x["id"]), "records": x["records"],
                      "records_how": "declared",
                      "providers": [providers.get(o, (o, ""))[0] or o for o in x["orgs"]],
                      "source": "repositoryID of the records"
                      + (", homepage of its data provider" if home else "")})
    with_id = sum(r["records"] for r in repos)
    if total and with_id < total:
        share = 100 * (total - with_id) / total
        notes.append(f"{total - with_id:,} of {total:,} records ({share:.0f}%) name no "
                     "repository identifier; their hosting repositories are not counted.")
    return {**_result("repository-id", repos, records_read=with_id,
                      records_declared=total, requests=requests,
                      seconds=round(time.monotonic() - started, 1), notes=notes),
            "records_with_id": with_id, "records_total": total}


def _same_hosting(method: str, result: dict, rid: str | None) -> dict:
    """The hosting repositories of a catalogue whose records name no other source
    than its data providers: the same list, with the identifier set for a self
    catalogue."""
    rid = rid if method == "self" else None
    repos = [{**x, "id": rid, "id_url": id_url(rid)} for x in result["repositories"]]
    with_id = sum(x["records"] or 0 for x in repos) if rid else None
    return {**result, "repositories": repos, "notes": [],
            "records_with_id": with_id, "records_total": None}


def repositories(c: Catalogue, facts: dict, client: httpx.Client,
                 names: dict[str, dict] | None = None) -> dict:
    """`names`: the known hosting repositories of this catalogue (hosting.py)."""
    method = (c.repositories or {}).get("method", "self")
    if method == "provenance":
        r = _provenance(c, facts, client)
        r["hosting"] = _same_hosting("provenance", r, None)
        return r
    if method == "ckan-organizations":
        return _ckan(c, client, names or {})
    started = time.monotonic()
    repo = _self(c, facts)
    if client is not None:
        repo["records"], repo["records_how"], requests, notes = _count(c, client)
    else:
        requests, notes = 0, []
    r = _result("self", [repo], records_read=None, requests=requests,
                seconds=round(time.monotonic() - started, 1), notes=notes)
    r["hosting"] = _same_hosting("self", r, (c.repositories or {}).get("id"))
    if part := (c.repositories or {}).get("set"):
        # The records are one set of the repository: the data provider is the
        # set, the hosting repository stays the whole repository.
        r["repositories"] = [{**repo, "name": part["name"], "url": part["url"],
                              "source": f"OAI-PMH set {part['id']} of the catalogue"}]
    return r
