"""Load and validate catalogues.yaml."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urlsplit

import yaml

TYPES = {"service-catalogue", "research-product-catalogue"}
PROTOCOLS = {"een-services-api", "oai-pmh"}
# A Service Catalogue is queried through the EEN services API, a Research
# Product Catalogue through OAI-PMH; any other pairing is a configuration slip.
PROTOCOL_FOR_TYPE = {
    "service-catalogue": "een-services-api",
    "research-product-catalogue": "oai-pmh",
}
# What the production sheet says, quoted: its "Comments" and "Evaluation /
# EOSC-A" columns.
LISTED_KEYS = {"comment", "evaluation_eosc_a"}
REQUIRED = ("id", "node", "name", "type", "protocol", "endpoint", "source")


# How the repositories of a Research Product Catalogue are found (see
# catalogue_check.repositories): the catalogue is one repository ("self", the
# default), the records name their source in OAI-PMH provenance, or the
# aggregator lists its data providers as CKAN organizations.
REPOSITORY_METHODS = {"self", "provenance", "ckan-organizations"}
# A registry identifier of a repository: re3data, FAIRsharing, OpenDOAR or a URL
# (ROR). Set as repositories.id on a self catalogue, it matches the catalogue
# with the same repository declared by another catalogue.
REPOSITORY_ID = re.compile(r"^(re3data:r3d\d+|fairsharing:\S+|opendoar:\d+|https://\S+)$")


class ConfigError(ValueError):
    pass


@dataclass(frozen=True)
class Catalogue:
    id: str
    node: str
    name: str
    type: str
    protocol: str
    endpoint: str
    source: str
    website: str = ""
    display_endpoint: str = ""
    note: str = ""
    listed: dict = field(default_factory=dict)
    repositories: dict = field(default_factory=dict)


def load(path: Path) -> list[Catalogue]:
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    entries = data.get("catalogues") or []
    out: list[Catalogue] = []
    seen: set[str] = set()
    for i, e in enumerate(entries):
        where = f"{path}: entry {i + 1}"
        missing = [k for k in REQUIRED if not e.get(k)]
        if missing:
            raise ConfigError(f"{where}: missing {', '.join(missing)}")
        if e["id"] in seen:
            raise ConfigError(f"{where}: duplicate id {e['id']!r}")
        seen.add(e["id"])
        if e["type"] not in TYPES:
            raise ConfigError(f"{where}: unknown type {e['type']!r}")
        if e["protocol"] not in PROTOCOLS:
            raise ConfigError(f"{where}: unknown protocol {e['protocol']!r}")
        if PROTOCOL_FOR_TYPE[e["type"]] != e["protocol"]:
            expected = PROTOCOL_FOR_TYPE[e["type"]]
            raise ConfigError(f"{where}: a {e['type']} is queried with {expected}")
        parts = urlsplit(e["endpoint"])
        if parts.scheme != "https" or not parts.netloc or " " in e["endpoint"]:
            raise ConfigError(f"{where}: endpoint must be an absolute https URL")
        if e["protocol"] == "oai-pmh" and "verb=" in parts.query:
            raise ConfigError(f"{where}: give the OAI-PMH base URL, without ?verb=")
        shown = e.get("display_endpoint") or ""
        if shown and not shown.startswith("https://"):
            raise ConfigError(f"{where}: display_endpoint must be an https URL")
        unknown = set(e.get("listed") or {}) - LISTED_KEYS
        if unknown:
            raise ConfigError(f"{where}: unknown listed field(s) {', '.join(sorted(unknown))}")
        repos = e.get("repositories") or {}
        if repos:
            if e["type"] != "research-product-catalogue":
                raise ConfigError(f"{where}: repositories is for Research Product Catalogues")
            method = repos.get("method")
            if method not in REPOSITORY_METHODS:
                raise ConfigError(f"{where}: unknown repositories method {method!r}")
            if method == "provenance" and not repos.get("prefix"):
                raise ConfigError(f"{where}: repositories method provenance needs a prefix")
            if method == "ckan-organizations" and not str(repos.get("api", "")).startswith(
                    "https://"):
                raise ConfigError(f"{where}: repositories method ckan-organizations needs "
                                  "an https api URL")
            urls = repos.get("urls") or {}
            if not isinstance(urls, dict) or any(
                    not str(u).startswith("https://") for u in urls.values()):
                raise ConfigError(f"{where}: repositories urls must map labels to https URLs")
            if repos.get("id") is not None and (method != "self" or not REPOSITORY_ID.match(
                    str(repos["id"]))):
                raise ConfigError(f"{where}: repositories id must be a registry identifier "
                                  "(re3data:r3d..., fairsharing:..., opendoar:... or an https "
                                  "URL) of a self catalogue")
            part = repos.get("set")
            if part is not None and (method != "self" or not isinstance(part, dict) or not all(
                    part.get(k) for k in ("id", "name", "url")) or not str(part["url"]).startswith(
                    "https://")):
                raise ConfigError(f"{where}: repositories set must give the id, name and https "
                                  "url of one OAI-PMH set of a self catalogue")
            if repos.get("label") and not str(repos["label"]).startswith("{"):
                raise ConfigError(f"{where}: repositories label must be {{namespace}}local")
        out.append(
            Catalogue(
                **{k: e[k] for k in REQUIRED},
                website=e.get("website") or "",
                display_endpoint=shown,
                note=e.get("note") or "",
                listed=e.get("listed") or {},
                repositories=repos,
            )
        )
    return out
