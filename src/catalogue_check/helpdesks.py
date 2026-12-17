"""Node helpdesks, as found on the node landing pages (NLP).

The results page falls back on them for services whose record gives no
contact. They come from eosc-basic-compliance, which checks the node landing
pages: checklist point 6, "Means of contacting the node helpdesk". This suite
does not visit the landing pages itself; it keeps a snapshot of that point in
node-helpdesks.yaml, refreshed with `catalogue-check helpdesks`.
"""

from __future__ import annotations

import re
from pathlib import Path

import httpx
import yaml

from catalogue_check.rome import rome_time

SOURCE = ("https://raw.githubusercontent.com/marioreale/eosc-basic-compliance/main/"
          "results/results.json")
POINT = "6"
# Evidence lines of point 6 that name the route: '"Helpdesk" -> https://...'.
ROUTE = re.compile(r'^"(?P<text>.*)" -> (?P<url>(?:https?|mailto):\S+)$')
# Verdicts for which the route is kept. MANUAL_REVIEW keeps it too: the landing
# page links to a contact route that the checker could not confirm as a helpdesk.
KEEP = {"PASS", "MANUAL_REVIEW"}
# Link texts or URLs that name a helpdesk; any other route is a contact page.
HELPDESK_WORDS = re.compile(r"help|desk|support|ticket|request", re.I)


def _kind(url: str, text: str) -> str:
    if url.startswith("mailto:"):
        return "helpdesk email"
    return "helpdesk page" if HELPDESK_WORDS.search(text + " " + url) else "contact page"


def from_compliance(data: dict) -> list[dict]:
    """Point 6 of each node of an eosc-basic-compliance results.json.

    One entry per node: its id and name, the landing page, the verdict and,
    when the verdict is PASS or MANUAL_REVIEW, the first route the landing
    page gives (url, kind and the link text). Other verdicts give url None.
    """
    out = []
    for n in data.get("nodes") or []:
        point = next((r for r in n.get("results") or [] if str(r.get("point_id")) == POINT),
                     None)
        verdict = (point or {}).get("verdict", "NOT_CHECKED")
        entry = {"node": n.get("id"), "name": n.get("name"), "landing_page": n.get("url"),
                 "verdict": verdict, "url": None, "kind": None, "link_text": None}
        if verdict in KEEP:
            for line in point.get("evidence") or []:
                if m := ROUTE.match(str(line)):
                    url = m["url"]
                    entry.update(url=url, link_text=m["text"],
                                 kind=_kind(url, m["text"]))
                    break
        out.append(entry)
    return out


def fetch(source: str) -> dict:
    """The compliance results, from a URL or a local file."""
    if source.startswith(("https://", "http://")):
        r = httpx.get(source, timeout=60, follow_redirects=True)
        r.raise_for_status()
        return r.json()
    import json
    return json.loads(Path(source).read_text(encoding="utf-8"))


HEADER = """\
# Node helpdesks, as found on the node landing pages (NLP).
#
# Written by `catalogue-check helpdesks`; do not edit by hand. Source: checklist
# point 6, "Means of contacting the node helpdesk", of the eosc-basic-compliance
# results ({source}), run of {run}.
#
# The results page shows a node's helpdesk for the services whose record gives
# no contact. url is the first route the landing page gives, kept when the
# verdict is PASS, or MANUAL_REVIEW (a contact route the checker could not
# confirm as a helpdesk); it is null for any other verdict (for example
# FIREWALL: the landing page could not be read).

"""


def dump(entries: list[dict], source: str, run: str) -> str:
    body = yaml.safe_dump({"run": run, "source": source, "nodes": entries},
                          sort_keys=False, allow_unicode=True, width=100)
    return HEADER.format(source=source, run=rome_time(run)) + body


def load(path: Path) -> dict[str, dict]:
    """node id -> entry. Empty when the file does not exist."""
    if not path.exists():
        return {}
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    run = data.get("run", "")
    return {e["node"]: {**e, "run": run} for e in data.get("nodes") or [] if e.get("node")}
