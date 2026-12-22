# eosc-catalogues-test

Queries the **Service Catalogues** and **Research Product (Resource) Catalogues**
of EOSC Nodes, checks them for compliance, and assesses the content of their
records.

It is a sibling of
[eosc-basic-compliance](https://github.com/marioreale/eosc-basic-compliance),
which checks Node Landing Pages, and uses the same technologies: Python for
collection and checks, HTML (with Markdown, CSV and JSON) for the reports.

How the test suite works, its workflows and every test are described in
[docs/](docs/README.md). To install, configure and run it, add a Service or
Research Product Catalogue, re-run it online and re-publish the results, see
the [deployment guide](docs/deployment-guide.md).

## Scope

1. **Query.** Read each node's catalogue through its public endpoint, the one
   registered as a Data Source with the EOSC EU Node, and store the raw
   responses as evidence.
2. **Compliance.** Check the endpoint and its records against the technical
   contract: for a Service Catalogue, `GET /services` and records that map to
   the Service Bundle schema with its mandatory fields, as set out in the EOSC
   EU Node interoperability guidelines. Where a node also publishes DCAT or
   DCAT-AP, that profile is checked separately.
3. **Content.** Assess what the records say: whether mandatory fields are
   filled in with meaningful values, whether service-level terms of use and
   access policy URLs are present and resolve, and how the catalogue compares
   with what the node declares elsewhere.

## Principles, as in eosc-basic-compliance

- **Evidence first.** Collection is the only phase that touches the network;
  every verdict is derived offline from stored evidence and can be re-derived.
- **Separate scopes.** Technical conformance of a catalogue, a node's
  declarations and the checklist's policy requirements are different questions,
  with separate verdicts. A valid response does not show that a catalogue is in
  production or has been harvested.
- **Human review where needed.** Results the tool cannot decide are marked for
  review, not passed or failed.

## Status

`catalogues.yaml` lists **23 catalogues of 16 nodes**: 12 Service Catalogues
queried through the EOSC EU Node services API (`GET /services`) and 11 Research
Product Catalogues queried through OAI-PMH.

For each Service Catalogue, the results page also shows how many services it
lists, read page by page during the run, and a **List all** pop-up with every
service (name, summary, id, scientific domains, webpage). A table at the end
of the section, **Services by scientific domain**, sums them up by domain, with
a pop-up per domain listing each service, its providing node, its service
endpoint URL and a helpdesk contact: the record's own, or else the node
helpdesk found on the node landing page (NLP), from the landing page checks of
[eosc-basic-compliance](https://github.com/marioreale/eosc-basic-compliance)
kept in `node-helpdesks.yaml`. In the run of 15
December 2026 the 12 Service Catalogues listed **135 services**, from 1 (Life
Sciences Connect) to 34 (EOSC DTO).

For each Research Product Catalogue, the card shows how many different, unique
data providers it gets its records from, with a **List all** pop-up giving the name and URLs
of each one (homepage, and OAI-PMH or source URL) and its number of records.
Ten catalogues are one data provider each; the aggregators are counted from their
records' OAI-PMH provenance (Czech National Metadata Directory: 3, with
LINDAT/CLARIAH-CZ and Zenodo), from a source label of their records (Data
Terra: 4, MTEP, NFDI4Earth, HAL and the Data Terra Service Database), or from
their list of data providers (B2FIND: 95). A table at the end of the section,
**Research products: unique data providers**, gives the total of unique data
providers (one found by two catalogues, such as RODARE, is counted once) and of
contributing nodes, with a pop-up per node. In the run of 15 December 2026 the
13 Research Product Catalogues had **110 unique data providers** from **10
contributing nodes** (112 found; Zenodo and RODARE are each found by two
catalogues and counted once): B2FIND 95, Data Terra 4, the Czech National
Metadata Directory 3, Poland 3 (three catalogues), Italy 2 (CNR IRIS and IRIS
AperTO), and one each for the other five nodes.

A data provider is a source the catalogue harvests; for an aggregator it may
itself gather several repositories (in B2FIND, CESSDA, DANS or GFZ). The same
table therefore also gives the **hosting repositories**: the repositories that
hold the records, named by the repository identifier (`repositoryID`: re3data,
FAIRsharing, OpenDOAR) the records declare, and merged across catalogues by
identifier or homepage. In the same run: **82 hosting repositories** from 10
nodes (84 found; Zenodo and RODARE are again each counted once), 72 with a
registry identifier; B2FIND has 67 of them for its 95 data providers. 444,955
of B2FIND's 1,477,977 records (30%) name no identifier, so their repositories
are not counted. See
[Repositories](docs/README.md#5-repositories), which explains how both are found and counted.

Since 22 December 2026 the European DTO Node counts only its own Zenodo
community, [EOSC Node European Digital Twin Ocean](https://zenodo.org/communities/bluecloud)
(353 records that day), and no longer all of Zenodo (about 9.5 million). That
community is now a data provider of its own, separate from the Zenodo records
the Czech directory harvests; Zenodo stays one hosting repository.

> **Note: how data providers are counted.** A data provider is a distinct
> data source behind a Research Product Catalogue. A catalogue that serves only its
> own records counts as **1**, and its number of records is the total its
> OAI-PMH `ListIdentifiers` answer reports (`completeListSize`), else the
> identifiers counted page by page. For an aggregator, the harvested records are
> grouped by the source they declare: the OAI-PMH `<provenance>` origin
> (`baseURL`), or a configured source label, which always counts as one
> data provider; for B2FIND, each data-provider organisation with at least one
> record counts as one. Across catalogues, homepage URLs are compared without
> scheme, `www.` and trailing slash, so a data provider found by two catalogues is
> counted once, with the largest record count found (not the sum). Only records
> actually harvested within the page and time limits are counted. Full rules and commands to repeat the count are in
> [Repositories](docs/README.md#5-repositories).

Every endpoint but those of Poland, Latvia, Scholarly Commons and Life
Sciences Connect comes from the production sheet
`production_env_node_services.xlsx` (shared in October 2026): its "Service
Catalogue registered" column (tab "Services") and its "Research Product
Catalogue registered" column (tab "Research product catalogues"). Where the
sheet comments on a catalogue ("Comments", "Evaluation / EOSC-A"), the entry
quotes it in `listed`, without judging it.

Poland's research product catalogue (RepOD) is not in the production sheet;
it comes from the EOSC EU Node Resource Hub's
[Data Sources](https://open-science-cloud.ec.europa.eu/resources/datasources),
read through its public catalogue API on 4 November 2026. The Hub has no
comment column, so it quotes nothing; its note gives the Hub record PID. Most
Wiedzy and ROHub, two more Hub entries for Poland, were removed from the suite
on 17 December 2026.

Latvia's research product catalogue (DataverseLV, `dv.dataverse.lv/oai`) is
not in the production sheet either; the maintainer added it on 3 December
2026, after its Identify response confirmed the base URL.

The Service Catalogues of EOSC Node Scholarly Commons
(`eosc.scholarlycommons.eu/api/eosc/v1/services`) and EOSC Node Life Sciences
Connect (`node.eosc-lifesciences-connect.eu/catalogue/services`) are not in
the production sheet either; the maintainer added them on 13 December 2026,
after both listings answered in the services API format.

Left out: two rows of the research product tab that are web pages, not OAI-PMH
endpoints (Finland's `metax.fairdata.fi`, Poland's `odis.ecudo.pl`).

| Node | Service Catalogue | Research Product Catalogue(s) |
|---|---|---|
| BBMRI-ERIC | `eosc-catalogue.bbmri-eric.eu/services` | `eosc-catalogue.bbmri-eric.eu/oai` |
| CERN | | CERN Open Data (`opendata.cern/oai2d`) |
| Czechia | | National Metadata Directory (shown as `nma.du.cesnet.cz/oai2d`, queried at `test1.nma.du.cesnet.cz/oai2d`) |
| Data Terra | `services.earth-data.eu/services` | `resources.earth-data.eu/oai` |
| DTO | `gcat.d4science.org/.../EOSC-Node-DTO/services` | Zenodo community EOSC Node European Digital Twin Ocean (`zenodo.org/oai2d`, set `user-bluecloud`) |
| EGI | `egi-eosc-catalogue.dyn.cloud.e-infra.cz/services` | |
| EUDAT | `portal.eudat.eu/api/services` | B2FIND (`b2find.eudat.eu/oai`) |
| Finland | `data.eosc.fi/v1/services` | |
| GÉANT | `geant-node-catalogue.geant.org/services` | |
| Italy | `gcat.d4science.org/.../EOSC-IT_Node/services` | CNR IRIS, IRIS AperTO (UniTo) (`/oai/openaire4`) |
| Life Sciences Connect | `node.eosc-lifesciences-connect.eu/catalogue/services` (maintainer) | |
| PaNOSC | `pan-training.eu/service-catalogue/api/v3/services` | RODARE (`rodare.hzdr.de/oai2d`) |
| Latvia | | DataverseLV (`dv.dataverse.lv/oai`) (maintainer) |
| Scholarly Commons | `eosc.scholarlycommons.eu/api/eosc/v1/services` (maintainer) | |
| Poland | | RepOD (`repod.icm.edu.pl/oai`) (Resource Hub) |
| Slovakia | `sc.eosc.sk/api/v1/services` | |

Czechia: the page shows the intended production address
`https://nma.du.cesnet.cz/oai2d`, but the probe queries
`https://test1.nma.du.cesnet.cz/oai2d`, the address the sheet lists. On
4 November 2026 the production address presented a generic certificate and
answered 404 (field `display_endpoint` and the entry's note).

## Results page

The per-catalogue results can be seen in two places, both rebuilt by the
`results page` workflow on every push to `main` (or by hand, through
*Run workflow*):

- the results page, **https://marioreale.github.io/eosc-catalogues-test/**;
- the [`results/`](results/) directory of this repository, which holds the
  same page as one self-contained file, `results/index.html` (styles, script,
  data and logos inlined): [open it](https://htmlpreview.github.io/?https://github.com/marioreale/eosc-catalogues-test/blob/main/results/index.html). The file also works from a clone or
  after download. Next to it are `results.json` and
  [`results/README.md`](results/README.md), the same results as a Markdown
  table that GitHub shows directly.

Each run:

1. runs the test suite (`pytest`, results included in the page);
2. runs `catalogue-check report`, which, for each catalogue, evaluates the
   configuration checks entry by entry and sends one request to its endpoint
   (`GET` for a Service Catalogue, `?verb=Identify` for OAI-PMH), recording
   the HTTP status, the time taken and a few facts from the answer; for each
   Service Catalogue that answered, it then reads every service it lists, page
   by page (the service inventory), and for each Research Product Catalogue the
   data providers and hosting repositories it provides;
3. writes the self-contained copy of the page to `results/` (`catalogue-check
   bundle`) and commits it, as `github-actions[bot]`;
4. publishes `site/` (static HTML reading `results.json`) to GitHub Pages.

A card is green when the endpoint answered in the expected format, amber when
it answered but something deserves a look (for example an Identify `baseURL`
that differs from the endpoint queried) or timed out, and red when it did not
answer or a configuration check failed. None of this is a compliance verdict.
Each Service Catalogue card also shows the number of services listed and a
**List all** button that opens them all in a pop-up; each Research Product
Catalogue card, the number of unique data providers and of hosting
repositories, each with a pop-up giving their names and URLs; see
[What the results page shows](docs/README.md#what-the-results-page-shows).

```bash
uv sync
uv run catalogue-check version
uv run catalogue-check catalogues   # list and validate catalogues.yaml
uv run catalogue-check report       # check, probe and inventory every catalogue: site/results.json
uv run catalogue-check bundle       # write results/index.html, the self-contained page
uv run pytest -q
```

`uv run catalogue-check --help` lists the commands, and
`uv run catalogue-check <command> --help` explains one. `report` checks, probes
and inventories every catalogue, and writes the results as JSON:

- for each catalogue in `catalogues.yaml`: the checks of its entry, then one
  request to its endpoint (the availability probe);
- for each Service Catalogue that answered: every service it lists, read page
  by page;
- for each Research Product Catalogue that answered: the unique data
  providers it gets its records from and the hosting repositories that hold
  them, with their number of records;
- then the services by scientific domain, and the unique data providers and
  hosting repositories across all catalogues.

With `--no-probe`, only the configuration checks are written and no catalogue
is contacted. A full run takes a few minutes. Its other options are `--file`
(the configuration, default `catalogues.yaml`), `--out` (default
`site/results.json`), `--junit` (pytest results to include), `--markdown` (the
results also as Markdown), `--helpdesks` (default `node-helpdesks.yaml`) and
`--hosting` (default `hosting-repositories.yaml`, the names of B2FIND's hosting
repositories, refreshed with `uv run catalogue-check hosting`).

Step by step, including adding a catalogue and re-running the suite online:
[docs/deployment-guide.md](docs/deployment-guide.md).
