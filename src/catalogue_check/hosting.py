"""The names of an aggregator's hosting repositories, kept between runs.

An aggregator (B2FIND) gives all the repository identifiers of its records, with
their number of records, in one answer; the name of each repository and the data
providers that hold it take one more request per identifier, which can be slow.
Names hardly change, so this suite keeps them in hosting-repositories.yaml,
refreshed with `catalogue-check hosting`, and a run asks the aggregator only
about the identifiers the file does not have.
"""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

import httpx
import yaml

from catalogue_check.config import Catalogue
from catalogue_check.repositories import hosting_details, hosting_ids, search_url
from catalogue_check.rome import rome_time

METHOD = "ckan-organizations"
ATTEMPTS = 3
HEADER = """\
# The hosting repositories of the aggregators, by repository identifier.
#
# Written by `catalogue-check hosting`; do not edit by hand. Read from the
# aggregator on {run}: the name its records give the repository
# (repositoryName; null when they give none) and the data providers that hold it
# (CKAN organizations).
#
# Only names are kept here. The list of identifiers and the numbers of records
# are read from the aggregator in every run; an identifier that is not in this
# file is looked up during the run.

"""


def fetch(catalogues: list[Catalogue], client: httpx.Client,
          log: Callable[[str], None] = lambda _: None) -> dict[str, dict[str, dict]]:
    """catalogue id -> repository identifier -> {name, organizations}, with one
    request per identifier and no time limit. An identifier that fails
    ATTEMPTS times is left out."""
    out: dict[str, dict[str, dict]] = {}
    for c in catalogues:
        if (c.repositories or {}).get("method") != METHOD:
            continue
        search = search_url(c.repositories["api"])
        _, ids = hosting_ids(client, search)
        out[c.id] = {}
        for i, (_, rid) in enumerate(ids, 1):
            for _ in range(ATTEMPTS):
                if (found := hosting_details(client, search, rid)) is not None:
                    out[c.id][rid] = found
                    break
            log(f"{c.id}: {i} of {len(ids)}  {rid}" + ("" if found else "  no answer, left out"))
    return out


def dump(names: dict[str, dict[str, dict]], run: str) -> str:
    body = yaml.safe_dump({"run": run, "catalogues": names}, sort_keys=False,
                          allow_unicode=True, width=100)
    return HEADER.format(run=rome_time(run)) + body


def load(path: Path) -> dict[str, dict[str, dict]]:
    """catalogue id -> repository identifier -> {name, organizations}. Empty when
    the file does not exist: every identifier is then looked up during the run."""
    if not path.exists():
        return {}
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    return data.get("catalogues") or {}
