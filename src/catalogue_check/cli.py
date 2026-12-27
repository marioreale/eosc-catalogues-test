"""Command line entry point.

Planned phases, mirroring eosc-basic-compliance: `collect` queries each
catalogue endpoint and stores the raw responses as evidence; `assess` derives
verdicts offline from that evidence; `report` renders HTML, Markdown, CSV and
JSON. Only `version` and `catalogues` (list and validate catalogues.yaml)
exist so far.
"""

from pathlib import Path

import typer

from catalogue_check import __version__
from catalogue_check.config import ConfigError, load

app = typer.Typer(add_completion=False, help="Query, check and assess EOSC Node catalogues.")

DEFAULT_CATALOGUES = Path("catalogues.yaml")


@app.command()
def version() -> None:
    """Print the version."""
    typer.echo(__version__)


@app.command()
def catalogues(
    file: Path = typer.Option(DEFAULT_CATALOGUES, "--file", help="Catalogue configuration."),
) -> None:
    """List the configured catalogues."""
    try:
        entries = load(file)
    except ConfigError as exc:
        typer.echo(f"Configuration error: {exc}", err=True)
        raise typer.Exit(2) from exc
    if not entries:
        typer.echo("No catalogues configured yet.")
        return
    for c in entries:
        typer.echo(f"{c.id:24} {c.node:12} {c.protocol:17} {c.endpoint}")
    services = sum(c.type == "service-catalogue" for c in entries)
    typer.echo(
        f"\n{len(entries)} catalogue(s): {services} service, "
        f"{len(entries) - services} research product."
    )


@app.command()
def report(
    file: Path = typer.Option(DEFAULT_CATALOGUES, "--file", help="Catalogue configuration."),
    out: Path = typer.Option(Path("site/results.json"), "--out", help="Where to write the JSON."),
    probe: bool = typer.Option(True, "--probe/--no-probe",
                               help="Contact the catalogues: probe each endpoint, then list "
                                    "services, data providers and hosting repositories. "
                                    "--no-probe uses no network."),
    junit: Path | None = typer.Option(None, "--junit", help="pytest JUnit XML to include."),
    md: Path | None = typer.Option(None, "--markdown", help="Also write the results as Markdown."),
    helpdesks: Path = typer.Option(Path("node-helpdesks.yaml"), "--helpdesks",
                                   help="Node helpdesks from the node landing pages."),
    hosting: Path = typer.Option(Path("hosting-repositories.yaml"), "--hosting",
                                 help="Known names of the aggregators' hosting repositories."),
) -> None:
    """Check, probe and inventory every catalogue, and write the results as JSON.

    For each catalogue in the configuration: the checks of its entry, then one
    request to its endpoint (the availability probe). For each Service Catalogue
    that answered, every service it lists, read page by page; for each Research
    Product Catalogue that answered, the unique data providers it gets its records
    from and the hosting repositories that hold them, with their number of
    records. Then the services by scientific domain, and the unique data providers
    and hosting repositories across all catalogues.

    With --no-probe, only the configuration checks are written and no catalogue is
    contacted. A full run takes a few minutes. The JSON is what the results page
    (site/) reads; see docs/README.md, "Running it locally".
    """
    from catalogue_check import report as rep

    try:
        entries = load(file)
    except ConfigError as exc:
        typer.echo(f"Configuration error: {exc}", err=True)
        raise typer.Exit(2) from exc
    tests = rep.junit_summary(junit) if junit and junit.exists() else None
    from catalogue_check import helpdesks as hd
    from catalogue_check import hosting as hr

    data = rep.build(entries, probe, tests, hd.load(helpdesks), hr.load(hosting))
    rep.write(data, out)
    if md:
        md.parent.mkdir(parents=True, exist_ok=True)
        md.write_text(rep.markdown(data), encoding="utf-8")
    answered = sum((r["probe"] or {}).get("outcome") == "pass" for r in data["catalogues"])
    typer.echo(f"Wrote {out}: {len(entries)} catalogue(s)"
               + (f", {answered} answered the probe." if probe else "."))


@app.command()
def retest(
    results: Path = typer.Option(Path("results/results.json"), "--results",
                                 help="Results of the last run, to update."),
    file: Path = typer.Option(DEFAULT_CATALOGUES, "--file", help="Catalogue configuration."),
    out: Path = typer.Option(Path("site/results.json"), "--out", help="Where to write the JSON."),
    md: Path | None = typer.Option(None, "--markdown", help="Also write the results as Markdown."),
    hosting: Path = typer.Option(Path("hosting-repositories.yaml"), "--hosting",
                                 help="Known names of the aggregators' hosting repositories."),
) -> None:
    """Test again only the catalogues that failed in the last run.

    Contacts no catalogue when none failed. Writes the results only when an
    answer has changed. The last line is changed=true or changed=false.
    """
    import json

    from catalogue_check import hosting as hr
    from catalogue_check import report as rep

    data = json.loads(results.read_text(encoding="utf-8"))
    before = rep.failing(data)
    changed: list[str] = []
    if before:
        with rep.new_client() as client:
            changed = rep.retest(data, load(file), client, hr.load(hosting))
    after = rep.failing(data)
    typer.echo(f"Failing before: {', '.join(before) or 'none'}. "
               f"Failing now: {', '.join(after) or 'none'}.")
    if changed:
        rep.write(data, out)
        if md:
            md.write_text(rep.markdown(data), encoding="utf-8")
    typer.echo(f"changed={'true' if changed else 'false'}")


@app.command(name="helpdesks")
def helpdesks_cmd(
    source: str = typer.Option(None, "--source",
                               help="eosc-basic-compliance results.json, URL or file."),
    out: Path = typer.Option(Path("node-helpdesks.yaml"), "--out", help="Where to write."),
) -> None:
    """Refresh the node helpdesks snapshot from the node landing page checks."""
    from catalogue_check import helpdesks as hd

    source = source or hd.SOURCE
    data = hd.fetch(source)
    entries = hd.from_compliance(data)
    out.write_text(hd.dump(entries, source, str(data.get("generated_at", ""))), encoding="utf-8")
    found = sum(bool(e["url"]) for e in entries)
    typer.echo(f"Wrote {out}: {found} of {len(entries)} node(s) with a helpdesk route.")


@app.command(name="hosting")
def hosting_cmd(
    file: Path = typer.Option(DEFAULT_CATALOGUES, "--file", help="Catalogue configuration."),
    out: Path = typer.Option(Path("hosting-repositories.yaml"), "--out", help="Where to write."),
) -> None:
    """Refresh the names of the aggregators' hosting repositories.

    One request per repository identifier: several minutes when B2FIND is slow.
    """
    from datetime import UTC, datetime

    import httpx

    from catalogue_check import hosting as hr

    headers = {"User-Agent": f"eosc-catalogues-test/{__version__}"}
    with httpx.Client(timeout=60, follow_redirects=True, headers=headers) as client:
        names = hr.fetch(load(file), client, typer.echo)
    run = datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    out.write_text(hr.dump(names, run), encoding="utf-8")
    typer.echo(f"Wrote {out}: {sum(map(len, names.values()))} hosting repositories.")


@app.command()
def bundle(
    site: Path = typer.Option(Path("site"), "--site", help="Built site, with results.json."),
    out: Path = typer.Option(Path("results/index.html"), "--out", help="Where to write the page."),
) -> None:
    """Write the results page as one self-contained HTML file."""
    from catalogue_check import report as rep

    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(rep.bundle(site), encoding="utf-8")
    typer.echo(f"Wrote {out} ({out.stat().st_size // 1024} KB).")
