# Documentation

How `eosc-catalogues-test` works: what it reads, what it checks, how GitHub
runs it and what each test asserts.

- [Overview](#overview)
- [The configuration file](#the-configuration-file)
- [The three layers of checks](#the-three-layers-of-checks)
- [Workflows](#workflows)
- [Repositories](#5-repositories)
- [The 54 tests](#the-54-tests)
- [What the results page shows](#what-the-results-page-shows)
- [What is not tested](#what-is-not-tested)
- [Running it locally](#running-it-locally)

To install, configure and run the suite, add a catalogue, re-run it online and
re-publish the results, see the [deployment guide](deployment-guide.md).

## Overview

![How the test suite works](img/overview.svg)

The suite has one input, `catalogues.yaml`, which lists every catalogue to test.
Three layers act on it:

| Layer | Where | Network | What it does |
|---|---|---|---|
| Validation | `src/catalogue_check/config.py` | no | Rejects a malformed file before anything else runs. |
| Test suite | `tests/` (pytest) | no | 54 tests: the committed file, the validation rules, the service inventory, the data providers and the hosting repositories. |
| Availability probe | `src/catalogue_check/report.py` | yes | One request per endpoint, with the answer recorded; made once more after 30 s if it failed. |
| Service inventory | `src/catalogue_check/report.py` | yes | Every service of each Service Catalogue that answered, read page by page. |

The probe and the test results are written to `site/results.json`. They can
be seen in two places:

- the results page on GitHub Pages,
  <https://marioreale.github.io/eosc-catalogues-test/>;
- the [`results/`](../results/) directory of the repository, which holds the
  same page as one self-contained file, `results/index.html`, with styles,
  script, data and logos inlined ([open it](https://htmlpreview.github.io/?https://github.com/marioreale/eosc-catalogues-test/blob/main/results/index.html)). Next to it are
  `results.json` and [`results/README.md`](../results/README.md), the same
  results as a Markdown table that GitHub shows directly.

GitHub shows HTML files in a repository as source code, so the link opens
`results/index.html` through HTML Preview (htmlpreview.github.io), which
renders HTML files of public GitHub repositories as web pages.
Because nothing in the file is loaded from the repository, it shows the same
page from a clone or after download too.

Both are rebuilt by every run of the "results page" workflow.

## The configuration file

`catalogues.yaml` holds 23 catalogues from 16 EOSC Nodes:

- 12 Service Catalogues, queried through the EOSC EU Node services API.
- 11 Research Product Catalogues, queried through OAI-PMH.

```mermaid
flowchart LR
    PS["Production sheet<br/>production_env_node_services.xlsx<br/>19 catalogues, 12 nodes"] --> Y
    RH["EOSC EU Node Resource Hub<br/>Data Sources<br/>3 catalogues, Poland"] --> Y
    MT["Given by the maintainer<br/>3 and 13 December 2026<br/>3 catalogues: Latvia,<br/>Scholarly Commons, Life Sciences Connect"] --> Y
    Y[("catalogues.yaml<br/>23 entries, 16 nodes")]
    Y --> S["12 service-catalogue<br/>protocol: een-services-api"]
    Y --> R["11 research-product-catalogue<br/>protocol: oai-pmh"]
```

Each entry has these fields:

| Field | Required | Meaning |
|---|---|---|
| `id` | yes | Unique key, e.g. `eosc-pl-repod-oai`. |
| `node` | yes | Node id, the same as in `eosc-basic-compliance`'s `nodes.yaml`. |
| `name` | yes | Catalogue name as shown on the page. |
| `type` | yes | `service-catalogue` or `research-product-catalogue`. |
| `protocol` | yes | `een-services-api` or `oai-pmh`; it must match `type`. |
| `endpoint` | yes | The URL that is queried. HTTPS only. For OAI-PMH, the base URL without `?verb=`. |
| `source` | yes | Where the endpoint comes from: `production`, `resource-hub` or `maintainer`. |
| `display_endpoint` | no | A URL shown instead of `endpoint`. Only Czechia has one, and its `note` explains why. |
| `website` | no | The catalogue's home page. |
| `note` | no | Free-text provenance; Resource Hub entries give their Hub record PID. |
| `listed` | no | The sheet's own words, quoted: `comment` and `evaluation_eosc_a` only. Kept in `results.json`, not shown on the results page. |

## The three layers of checks

### 1. Validation

Every command loads the file through `config.load()`. It stops at the first
bad entry with a `ConfigError`, and the CLI exits with status 2.

```mermaid
flowchart TD
    A([entry]) --> B{required fields<br/>present?}
    B -- no --> X[ConfigError: missing ...]
    B -- yes --> C{id already seen?}
    C -- yes --> X2[ConfigError: duplicate id]
    C -- no --> D{type and protocol<br/>known?}
    D -- no --> X3[ConfigError: unknown type / protocol]
    D -- yes --> E{protocol matches type?}
    E -- no --> X4[ConfigError: a ... is queried with ...]
    E -- yes --> F{absolute https URL?}
    F -- no --> X5[ConfigError: endpoint must be an absolute https URL]
    F -- yes --> G{OAI-PMH with ?verb=?}
    G -- yes --> X6[ConfigError: give the OAI-PMH base URL, without ?verb=]
    G -- no --> H{display_endpoint https?}
    H -- no --> X7[ConfigError: display_endpoint must be an https URL]
    H -- yes --> I{listed keys allowed?}
    I -- no --> X8[ConfigError: unknown listed field]
    I -- yes --> OK([Catalogue accepted])
```

### 2. Test suite

pytest runs 54 tests in six files; they are described [below](#the-54-tests).
None of them uses the network.

- `tests/test_config.py` checks the committed `catalogues.yaml` and proves that
  bad entries are rejected.
- `tests/test_cli.py` runs the command-line tool.
- `tests/test_inventory.py` reads small catalogues served by `httpx.MockTransport`
  and checks the paging of the service inventory.

### 3. Availability probe

`catalogue-check report` sends exactly one GET to each endpoint. It uses a
20-second timeout, follows redirects, and sends the User-Agent
`eosc-catalogues-test/<version>`.

```mermaid
flowchart TD
    E([catalogue]) --> T{protocol}
    T -- een-services-api --> S["GET endpoint"]
    T -- oai-pmh --> O["GET endpoint?verb=Identify"]
    S --> N{answer?}
    O --> N
    N -- "no answer in 20 s" --> TO[timeout]
    N -- "connection / TLS error" --> ER[error]
    N -- "HTTP not 200" --> FA[fail]
    N -- "HTTP 200" --> P{parse}
    P -- "services: JSON?" --> SJ{JSON}
    SJ -- no --> FA
    SJ -- yes --> PASS1["pass<br/>records item counts if declared"]
    P -- "OAI: XML with Identify,<br/>no OAI error?" --> OX{Identify}
    OX -- no --> FA
    OX -- yes --> PASS2["pass<br/>records repositoryName, protocolVersion,<br/>baseURL, earliestDatestamp"]
    PASS2 --> BU{"baseURL = endpoint?"}
    BU -- no --> NOTE["observation:<br/>Identify declares baseURL ..., not the endpoint queried"]
```

The probe also repeats six configuration checks for each entry, so that each
card on the page shows them:

| Key | Label on the page | Passes when |
|---|---|---|
| `fields` | All required fields present | always, since loading already enforces it |
| `node` | Node is a known EOSC Node | `node` has a display name in `NODE_NAMES` |
| `protocol` | Protocol matches catalogue type | `type` and `protocol` are a valid pair |
| `https` | Endpoint uses HTTPS | `endpoint` starts with `https://` |
| `oai-base` | OAI-PMH base URL has no `?verb=` | OAI-PMH entries only |
| `source` | Endpoint taken from the production sheet | `source: production` |
| `source` | Resource Hub entry names its Hub record | `source: resource-hub`, with no `listed` and `Hub record 21.11166/` in `note` |
| `source` | Maintainer entry says when it was added | `source: maintainer`, with no `listed` and `Added on ` in `note` |

### 4. Service inventory

For each Service Catalogue whose probe answered, `catalogue-check report` then
reads every service the catalogue lists. It is a separate step: the probe
itself still sends one request.

```mermaid
flowchart TD
    A([Service Catalogue, probe passed]) --> G["GET endpoint"]
    G --> R["add the items not seen yet<br/>(keyed by id)"]
    R --> C{"fewer listed than the total declared?"}
    C -- no --> D([done: listed = total])
    C -- yes --> Q["GET endpoint?from=N&quantity=100<br/>(N = services listed so far)"]
    Q --> N{"anything new?"}
    N -- yes --> R
    N -- no --> S([stop: note 'declares a total of X, but Y'])
```

- At most 50 requests per catalogue; an HTTP or JSON error stops the listing
  with a note.
- A server that answers with a different `from` than asked is noted ("ignored
  the from parameter"); duplicates are skipped, so the count stays right. The
  D4Science catalogues (DTO, Italy) do this today.
- Each service is reduced to `id`, `name`, `abbreviation`, `webpage`, a
  `summary` (the `tagline`, or the first 240 characters of the `description`,
  without HTML), its `scientificDomains` and `categories` as labels, and a
  `contact`: the `helpdeskPage`, else the `helpdeskEmail` (as a `mailto:`
  URL, or as a page when the catalogue puts a URL there), else the first
  `publicContacts` email; `null` when the record has none of them. Security
  and main contacts are not used.
- The result is stored per catalogue as `inventory` in `results.json`:
  `total_declared`, `listed`, `complete`, `requests`, `seconds`, `notes`,
  `services`.

Inventory notes appear in the pop-up only; they do not change the card's badge.

#### Node helpdesks (NLP)

For the services whose record gives no contact, the results page shows the
helpdesk of the providing node, as found on the node landing page (NLP). This
suite does not visit the landing pages: it reads point 6 of the checklist,
"Means of contacting the node helpdesk", from the results of
[eosc-basic-compliance](https://github.com/marioreale/eosc-basic-compliance),
and keeps a snapshot in `node-helpdesks.yaml` (run, source, and per node the
landing page, the verdict, the route `url`, its `kind` and the link text).

- The route is the first link the landing page gives for point 6, kept when the
  verdict is PASS or MANUAL_REVIEW; for any other verdict (FIREWALL, FAIL) the
  node has none. A `mailto:` is a helpdesk email; a link whose text or URL
  names a helpdesk, support, ticket or request is a helpdesk page; any other
  is a contact page.
- `catalogue-check report` adds it to each catalogue as `node_helpdesk` in
  `results.json`.
- Refresh the snapshot after a new landing page run with
  `uv run catalogue-check helpdesks` (default source: the published
  `results/results.json` of eosc-basic-compliance; `--source` takes another
  URL or a local file), then commit `node-helpdesks.yaml`.

The snapshot of the run of 10 December 2026 gives a route for 16 of its 19
nodes; GÉANT and Latvia (landing page behind a firewall) and Germany (no route
found) have none.

Each card shows one of the two `source` checks, so OAI-PMH cards show six
checks and Service Catalogue cards show five.

On the results page, selecting a tick opens a pop-up with the check, the
value checked, when it passes, why it matters, and the tests that enforce the
same rule. The texts are kept in `site/check-descriptions.json`.

### 5. Repositories

For each Research Product Catalogue whose probe answered, `catalogue-check
report` lists and counts two things:

- the different, unique **data providers** the catalogue gets its records
  from: the catalogue itself, the sources named by its records, or the
  harvesting sources of an aggregator (B2FIND's CKAN organizations);
- the **hosting repositories** that hold the records: for B2FIND, the
  repository identifiers (`repositoryID`) its records declare; for a catalogue
  that holds its own records, the catalogue itself, with the registry
  identifier set in `catalogues.yaml`. See [Hosting repositories](#hosting-repositories).

The two differ for aggregators of aggregators: in B2FIND, the data provider
CESSDA is one harvesting source, while its records are held by the UK Data
Service, GESIS, SND and other archives. The code is
`src/catalogue_check/repositories.py` (one catalogue) and
`repository_summary()` and `hosting_summary()` in
`src/catalogue_check/report.py` (all catalogues together). Listing them does
not validate them, nor their records. In `results.json` and in this section,
data providers are still called `repositories` (the key names are kept for
compatibility); the results page calls them data providers.

#### What counts as a data provider

A **repository** is a source of research products with an identity of its own:
a server or service that holds records and publishes them, either directly or
through the catalogue. A Research Product Catalogue is one of two kinds:

- **a single repository**: it serves its own records (a Dataverse, an IRIS
  installation, Zenodo, CERN Open Data). It provides one repository, itself;
- **an aggregator**: it gathers records from other repositories (B2FIND, the
  Czech National Metadata Directory, Data Terra). It provides as many
  repositories as there are distinct sources of its records, plus itself when
  some records are its own.

Which kind a catalogue is, and how its sources can be told apart, is not
something OAI-PMH declares. It is therefore set once per catalogue in
`catalogues.yaml`, field `repositories` (absent means a single repository),
after reading the catalogue's records. The three methods below are the only
ones; `config.load()` rejects any other value.

#### How each catalogue is counted

**Method `self` (default).** One repository; its records are counted with
`ListIdentifiers` (optional `prefix`, default `oai_dc`).

| Field | Value |
|---|---|
| repositories | exactly **1** |
| name | `repositoryName` of the catalogue's `Identify` answer (from the probe); the catalogue's name in `catalogues.yaml` if Identify gives none |
| URL | the entry's `website`, else `scheme://host/` of the endpoint |
| OAI-PMH URL | the endpoint (or its `display_endpoint`) |
| records | the total the catalogue **reports**, else the total **counted** (see below); `–` if neither could be obtained |

How the records of a `self` catalogue are counted:

1. `ListIdentifiers` with `metadataPrefix` `prefix` (default `oai_dc`). If the
   catalogue answers with an OAI-PMH error (`cannotDisseminateFormat`,
   `badArgument`, …), `ListMetadataFormats` is asked once and the request is
   repeated with the first other format it lists (`oai_openaire` for the IRIS
   catalogues). `noRecordsMatch` means 0 records.
2. **Reported**: if the first page carries a `resumptionToken` with a
   `completeListSize`, that number is the count, in one request. The
   OAI-PMH standard defines it as the size of the complete list, so it may
   include deleted records.
3. **Counted**: otherwise the headers are counted page by page, following
   `resumptionToken` until it is empty, leaving out those with
   `status="deleted"`. A catalogue that returns its whole list on one page
   (no token) is counted from that page.
4. The count stops after 100 pages or 90 s (60 s per request: Zenodo takes
   about 10–25 s for its first page), or at an HTTP, XML or OAI-PMH error,
   with a note; the records are then not counted (`–`).

When the node's records are only one OAI-PMH set of a larger repository, the
optional `set` (`id`, `name`, `url`) restricts the count to it: every request
carries `set=<id>`, and the data provider has the name and homepage of the set.
The hosting repository is still the whole repository, with the records of the
set. A set that answers `noRecordsMatch` is not counted, with a note. One
catalogue uses it, the European DTO's, whose records are the Zenodo community
[EOSC Node European Digital Twin Ocean](https://zenodo.org/communities/bluecloud)
(`user-bluecloud`, 353 records on 22 December 2026, every version counted).
Until that day all of Zenodo was counted, about 9.5 million records.

**Method `provenance`** (`prefix`, optional `label` and `urls`). Every record is
read and assigned to exactly one source; the number of repositories is the
number of distinct sources.

1. `ListRecords` with the given `metadataPrefix`, then `resumptionToken` until
   the token is empty. Each page is one request.
2. Records whose header has `status="deleted"` are skipped; every other record
   is counted once in `records_read`.
3. Each record gets one **source key**, in this order:
   - with `label` set and the record holding that element (first non-empty
     occurrence, e.g. Data Terra's `earthdata:source`): the label value. All
     the records with the same value are one repository, whatever their
     provenance;
   - otherwise, with an OAI-PMH provenance container
     (`<about><provenance><originDescription>`): the `baseURL` of the
     **innermost** `originDescription`. Provenance nests one level per
     harvest, so the innermost level is the original repository, not an
     intermediate aggregator. Two records with the same `baseURL` are the same
     repository; different `baseURL`s are different repositories, even on the
     same host;
   - otherwise: the catalogue itself (its own records).
4. Each source key becomes one repository, with the number of records it
   holds:

| Source key | Name | URL | OAI-PMH or source URL |
|---|---|---|---|
| a label | the label value | its entry in `urls`, else the site of the most frequent provenance `baseURL` of its records, else the catalogue's URL | that most frequent `baseURL`, else the catalogue's endpoint |
| a provenance `baseURL` | `repositoryName` of an `Identify` request to that `baseURL` (15 s timeout; for the 60 largest sources at most), else its host | `scheme://host/` of the `baseURL` | the `baseURL` |
| the catalogue itself | the catalogue's name in `catalogues.yaml` | as for `self` | the endpoint |

The listing stops after 200 pages or 240 s, or at an HTTP, XML or OAI-PMH
error, with a note. The count is then marked partial ("from X of Y records").

**Method `ckan-organizations`** (`api`). For an aggregator built on CKAN,
whose data providers are CKAN organizations (B2FIND).

1. `organization_list?all_fields=true&limit=25&offset=N`, for N = 0, 25, 50, …,
   until a page comes back empty.
2. Each organization with `package_count` of at least 1 is **one repository**,
   with that number of records. Organizations without records are left out,
   and the number left out is noted.
3. Name: the organization's `title`, else its `name`. URL: the first
   `[text](https://…)` link in its `description`, normally the provider's home
   page; else its page on the aggregator, `https://<host>/organization/<name>`,
   marked "no link given".

A provider that is itself an aggregator (for example DANS or GFZ in B2FIND)
counts as one repository: the catalogue does not say which repositories are
behind it.

#### Settings and counts of this run

| Catalogue | Method and settings | Read | Data providers |
|---|---|---|---|
| BBMRI-ERIC, CERN Open Data, CNR IRIS, IRIS AperTO, RODARE, Zenodo (EOSC DTO), RepOD, DataverseLV | `self` | `ListIdentifiers` for the record count: 1 request each, 3 for the IRIS catalogues (`oai_dc` refused, then `oai_openaire`), 47 pages for RepOD | 1 each (8) |
| Data Terra research products | `provenance`, `prefix: dcat`, `label: {https://w3id.org/earth-data/terms/}source`, `urls` for HAL, NFDI4Earth and the Data Terra Service Database | 387 records (390 declared, 3 deleted), 2 requests | 4: MTEP 146 (provenance `terra-vocabulary.org`), NFDI4Earth 134, HAL 86 (provenance `api.archives-ouvertes.fr`), Data Terra Service Database 21 |
| National Metadata Directory (Czechia) | `provenance`, `prefix: oai_datacite` | 1,205 of 1,205 records, 121 pages and 2 Identify requests | 3: LINDAT/CLARIAH-CZ 1,174, the directory's own records 21, Zenodo 10 (named by its host, since `https://zenodo.org` does not answer Identify) |
| B2FIND | `ckan-organizations`, `api: https://b2find.eudat.eu/api/3/action/organization_list` | 96 organizations, 5 requests | 95 (one without records left out); 9 have no link in their description |

Why these settings:

- Data Terra's provenance alone gives only two origins and puts NFDI4Earth
  and the Service Database together with the node's own records; the
  `earthdata:source` label of its `dcat` records names all four sources.
- Zenodo (EOSC DTO): the endpoint is all of Zenodo, whose records carry no
  provenance; since 22 December 2026 only the node's community is counted,
  with `set: user-bluecloud`.
- B2FIND's 102 OAI-PMH sets were not used: six are umbrella sets, and
  reading a page of each set is heavy (1.6–2.5 MB and about 10 s per set).
  The organization list gives the same providers in 5 requests.
- The other ten catalogues carry no provenance: each is one repository.

Records of the ten `self` catalogues in the run of 15 December 2026 (the
published results give the counts of each run):

| Catalogue | Records | How |
|---|---|---|
| Zenodo (EOSC DTO) | 9,371,765 | reported; all of Zenodo. Since 22 December 2026 only the node's community is counted (353) |
| CNR IRIS | 463,006 | reported (`oai_openaire`) |
| IRIS AperTO (Università di Torino) | 291,474 | reported (`oai_openaire`) |
| CERN Open Data Portal | 74,646 | reported |
| Most Wiedzy | 24,000 | reported |
| RepOD | 4,676 | counted: 47 pages, deleted ones left out; it reports no total |
| ROHub | 3,703 | reported (`oai_openaire`) |
| RODARE | 1,611 | reported |
| DataverseLV | 94 | counted: one page |
| BBMRI-ERIC | 1 | counted: one page |

#### Unique data providers across catalogues (the summary table)

The table **Research products: unique data providers** merges the lists of all
catalogues, so that a data provider found by two catalogues is counted once.

- Two repositories are **the same** when their URL is the same once the scheme
  (`http://`, `https://`), a leading `www.`, the trailing `/` and the letter
  case are ignored. Without a URL, the name decides (case ignored).
- A merged repository keeps the name of the first catalogue that found it (in
  the order of `catalogues.yaml`), lists every catalogue that found it with
  how and with its own record count, and keeps the **largest** record count
  of them (`records_from` names the catalogue that gave it). The counts are not
  added up: catalogues that find the same repository see the same records,
  and adding would count them twice. RODARE keeps the 1,611 records it
  reports, not the 1,523 B2FIND holds. The European DTO's Zenodo community and
  the Zenodo records the Czech directory harvests have different homepages, so
  they are two data providers.
- **Unique data providers** of a node: the merged list of its catalogues.
  **All nodes**: the merged list of every catalogue. **Contributing nodes**:
  the nodes with at least one catalogue whose repositories were listed in this
  run. **Found in all**: the sum of the per-catalogue counts, before merging.

In the run of 15 December 2026: 112 found, **110 unique**, from **10
contributing nodes**. Zenodo
is found by EOSC DTO (itself) and by the Czech directory (provenance); RODARE
by PaNOSC (itself) and by B2FIND (a data provider). The data is in
`results.json`, per catalogue as `repositories` and in all as
`repository_summary`.

#### Hosting repositories

A data provider is not always a repository: an aggregator's harvesting source
may gather many repositories. The **hosting repositories** are the
repositories that hold the records, named by a registry identifier.

- **B2FIND** (`ckan-organizations`): its records declare `repositoryID`, an
  identifier of the repository that holds them, mostly from re3data, also
  FAIRsharing, OpenDOAR or a ROR URL. One CKAN `package_search` request with
  `rows=0` and `facet.field=["repositoryID"]`, `facet.limit=-1` gives every
  identifier with its number of records, so all of them are always counted.
  The `repositoryName` of each and the organizations (data providers) that
  hold it are kept in `hosting-repositories.yaml`; an identifier not in that
  file is looked up during the run, with one request each
  (`fq=repositoryID:"<id>"`) for at most 120 s. If B2FIND does not give the
  name in that time, the repository is still counted, shown by its identifier,
  and a note says how many. Each
  identifier is **one hosting repository**; its homepage is the one of its
  data provider only when that provider holds this identifier alone. Records
  without `repositoryID` are not counted, and a note says how many.
  Refresh the names now and then, or when a note reports repositories shown by
  their identifier, with `uv run catalogue-check hosting` (one request per
  identifier, several minutes when B2FIND is slow), then commit
  `hosting-repositories.yaml`.
- **A catalogue that holds its own records** (`self`): it is its own hosting
  repository. Its registry identifier is set in `catalogues.yaml` with
  `repositories: {method: self, id: re3data:r3d...}`, so that it is matched
  with the same repository named by another catalogue (RODARE in B2FIND).
  Set for Zenodo, RODARE, CERN Open Data and RepOD.
- **Provenance** catalogues: each origin is one hosting repository, as for
  the data providers.

Identifiers link to their registry: `re3data:r3d…` to
`https://www.re3data.org/repository/r3d…`, `fairsharing:10.…` to
`https://doi.org/10.…`, `opendoar:N` to `https://v2.sherpa.ac.uk/id/repository/N`,
an https URL to itself.

Across catalogues, `hosting_summary()` merges two entries into one hosting
repository when they share a registry identifier (case ignored) **or** a
homepage (compared as for data providers); one shared key is enough. The
largest record count is kept, not the sum. The data is in `results.json`, per
catalogue as `repositories.hosting` and in all as `hosting_summary`.

In the run of 15 December 2026: **82 hosting repositories** from 10 nodes (84
found; Zenodo, named by EOSC DTO and by the
Czech directory, and RODARE, named by PaNOSC and by B2FIND, are each counted
once), 72 of them with a registry identifier. B2FIND: 67 hosting repositories
for its 95 data providers; 1,033,022 of its 1,477,977 records (70%) name one,
444,955 (30%) name none.

```sh
# B2FIND: the repository identifiers of its records, with their record counts
curl -s 'https://b2find.eudat.eu/api/3/action/package_search?rows=0&facet.field=%5B%22repositoryID%22%5D&facet.limit=-1' \
  | jq '.result.facets.repositoryID | length'
```

#### Counting by hand

```sh
# self: one repository, named by Identify
curl -s 'https://rodare.hzdr.de/oai2d?verb=Identify' | grep -o '<repositoryName>[^<]*'

# self: its records, as reported by the first ListIdentifiers page
curl -s 'https://rodare.hzdr.de/oai2d?verb=ListIdentifiers&metadataPrefix=oai_dc' \
  | grep -o 'completeListSize="[0-9]*"'

# provenance: innermost originDescription/baseURL of each record (first page shown)
curl -s 'https://nma.du.cesnet.cz/oai2d?verb=ListRecords&metadataPrefix=oai_datacite' \
  | grep -o '<baseURL>[^<]*' | sort | uniq -c

# ckan-organizations: the data providers with records
curl -s 'https://b2find.eudat.eu/api/3/action/organization_list?all_fields=true&limit=25&offset=0' \
  | jq '[.result[] | select(.package_count > 0) | .title]'
```

The `grep` on `<baseURL>` also shows the outer levels of nested provenance and
reads one page only; the tool counts the innermost level over all pages.
`uv run catalogue-check report` does the whole count (see
[Running it locally](#running-it-locally)).

#### Limits

- The count depends on what each catalogue exposes: records without
  provenance or label are counted as the catalogue's own, even when they come
  from elsewhere.
- A data provider reachable under two different URLs is counted twice in the
  summary; a repository hidden behind an aggregating provider is not a data
  provider, but is counted among the hosting repositories when its records
  name it with `repositoryID`.
- Hosting repositories depend on the identifiers the records declare: for
  B2FIND, 30% of the records name none, and a repository registered under two
  identifiers is counted twice.
- Names and URLs are shown as the sources give them (for example the Czech
  directory's Identify `repositoryName` is `jejej`, so its own records are
  shown under its name in `catalogues.yaml`).

## Workflows

Two GitHub Actions workflows run independently; a third,
["retest failed catalogues"](#failed-catalogues-are-tested-again), follows the second:

```mermaid
flowchart LR
    subgraph T["tests  (.github/workflows/tests.yml)"]
      direction TB
      t1[checkout] --> t2["uv sync --locked"] --> t3["ruff check src tests"] --> t4["pytest -q"]
    end
    subgraph P["results page  (.github/workflows/pages.yml)"]
      direction TB
      p1[checkout] --> p2["uv sync --locked"] --> p3["pytest -q --junitxml=junit.xml || true"]
      p3 --> p4["catalogue-check report --junit junit.xml --out site/results.json"]
      p4 --> p5["catalogue-check bundle: results/index.html, commit"] --> p6["upload site/ as Pages artifact"] --> p7["deploy to GitHub Pages"]
    end
    push(["push to any branch<br/>pull request<br/>manual"]) --> T
    main(["push to main<br/>manual"]) --> P
    p7 --> web[("marioreale.github.io/<br/>eosc-catalogues-test")]
    p5 --> repo[("results/ in the repository")]
```

| | tests | results page |
|---|---|---|
| File | `.github/workflows/tests.yml` | `.github/workflows/pages.yml` |
| Triggers | every push, every pull request, manual | push to `main`, manual |
| Steps | install the locked dependencies, lint with ruff, run pytest | install, run pytest with JUnit XML output, probe, build `results.json` and `results/README.md`, write the self-contained copy of the page to `results/` and commit it, publish |
| Fails when | lint or any test fails | a step itself breaks; a failing test does not stop publication (`\|\| true`) |
| Uses the network | no | yes (the probe) |
| Permissions | `contents: read` | `contents: write` (to commit `results/`), `pages: write`, `id-token: write` |

A failing test turns the "tests" workflow red. The results page is still
published, and it shows the failure in its test list. The probe runs only in
"results page", so an endpoint that is down never fails CI.

The copy in `results/` is committed by the workflow itself, as
`github-actions[bot]`, with the message
`results: copy of the results page from <commit>`. Commits pushed with the
workflow token start no further workflow run, so the copy does not trigger a
new publication. A run whose results are unchanged commits nothing.

### Failed catalogues are tested again

A probe that fails is made once more after 30 seconds, within the same run. If
a catalogue still fails, "results page" starts
`.github/workflows/retest.yml`, which tests it again 1, 2, 6 and 12 hours after
the full run (`catalogue-check retest`, one request per attempt):

- only the catalogues still failing are contacted, so the attempts stop as soon
  as one succeeds;
- results are committed and published only when an answer has changed; the
  dashboard is then rebuilt too, and otherwise is not;
- after 12 hours the catalogue waits for the next full run. A new full run with
  a failure cancels the attempts still waiting and starts again from its time.

The waiting is done by the wait timers of the environments `retest-1h`,
`retest-2h`, `retest-6h` and `retest-12h` (60, 120, 360 and 720 minutes, under
Settings > Environments), so no runner is kept busy. An attempt whose
environment has no timer stops with an error.

```mermaid
sequenceDiagram
    participant Dev as Commit on main
    participant GH as GitHub Actions
    participant Ep as Catalogue endpoints (23)
    participant Rp as results/ in the repository
    participant Pg as GitHub Pages
    Dev->>GH: push
    par tests
      GH->>GH: uv sync --locked, ruff, pytest
    and results page
      GH->>GH: pytest --junitxml=junit.xml
      loop each catalogue
        GH->>Ep: GET endpoint (or ?verb=Identify)
        Ep-->>GH: status, body, time
      end
      GH->>GH: write site/results.json and results/README.md
      GH->>Rp: commit the self-contained page to results/
      GH->>Pg: upload site/ and deploy
    end
```

## The 54 tests

### `tests/test_config.py`: the committed file and the validation rules

| # | Test | What it asserts | Why |
|---|---|---|---|
| 1 | `test_the_first_catalogues_are_configured` | There are 23 entries; 12 are Service Catalogues; there are 16 distinct nodes. | Any entry added or removed by mistake shows up as a failing count. |
| 2 | `test_ids_are_unique_and_nodes_are_known` | No `id` appears twice, and every `node` is one of the 18 known node ids: the 16 of `eosc-basic-compliance`, plus Latvia and Scholarly Commons. | Results from the two projects can be joined by node. |
| 3 | `test_type_and_protocol_agree` | Each entry's `protocol` is the one its `type` requires. | A Service Catalogue is never probed with OAI-PMH, and the reverse. |
| 4 | `test_endpoints_are_https_and_oai_bases_have_no_verb` | Every endpoint starts with `https://`; no OAI-PMH endpoint contains `verb=`. | The probe adds `?verb=Identify` itself; a copied request URL would break it. |
| 5 | `test_every_entry_comes_from_the_production_sheet_but_known_exceptions` | `source` is `production` for every node except the known exceptions listed in `KNOWN_EXCEPTIONS` (today Poland, `resource-hub`, and Latvia, Scholarly Commons and Life Sciences Connect, `maintainer`). `listed` holds only `comment` and `evaluation_eosc_a`. | Provenance stays explicit; only the production sheet's two columns are quoted. |
| 6 | `test_resource_hub_entries_quote_nothing_and_name_their_record` | There are exactly 3 Resource Hub entries. None has `listed`, and each `note` cites a `Hub record 21.11166/…` PID. | The Hub has no comment column, so nothing is attributed to it, and each entry can be traced. |
| 7 | `test_a_display_endpoint_is_explained_in_the_note` | Only `eosc-cz-nmd-oai` has a `display_endpoint`. It differs from `endpoint`, and both URLs appear in the note. | Showing one URL while querying another is always disclosed. |
| 8 | `test_bad_entries_are_rejected[…queried with]` | A Service Catalogue declared with `oai-pmh` is rejected. | Checks the type/protocol rule in `config.load()`. |
| 9 | `test_bad_entries_are_rejected[…unknown type]` | A type such as `dataset-catalogue` is rejected. | Only the two catalogue types exist. |
| 10 | `test_bad_entries_are_rejected[…https URL]` | An `http://` endpoint is rejected. | HTTPS only. |
| 11 | `test_bad_entries_are_rejected[…without ?verb=]` | An OAI-PMH endpoint ending in `?verb=Identify` is rejected. | Base URLs only. |
| 12 | `test_duplicate_ids_are_rejected` | Two entries with the same `id` are rejected. | Ids are keys on the page and in the JSON. |
| 13 | `test_unknown_listed_fields_are_rejected` | `listed: {status: …}` is rejected. | Quotes are limited to the two production-sheet columns; for example, the sheet's status is not carried over. |
| 14 | `test_every_known_node_has_a_display_name` | `NODE_NAMES` in `report.py` covers exactly the 18 known nodes. | Every card can show a readable node name. |

Tests 8 to 11 are one parametrized test, `test_bad_entries_are_rejected`. Each
case writes a small invalid file to a temporary directory and expects a
`ConfigError` with the given message.

### `tests/test_cli.py`: the command-line tool

| # | Test | What it asserts | Why |
|---|---|---|---|
| 15 | `test_version` | `catalogue-check version` exits 0 and prints the package version. | The command-line tool installs and starts. |
| 16 | `test_catalogues_lists_the_configured_ones` | `catalogue-check catalogues` exits 0, lists `bbmri-eric-services`, and ends with `23 catalogue(s): 12 service, 11 research product.` | The listing command reads the committed file and counts it correctly. |
| 17 | `test_an_empty_list_is_reported` | An empty `catalogues: []` file prints `No catalogues configured yet.` and exits 0. | An empty file is reported, not treated as an error. |
| 18 | `test_a_bad_file_is_a_configuration_error` | An entry with only an `id` makes the command exit with status 2. | A malformed file stops the tool with a distinct exit code. |
| 19 | `test_report_without_probe_writes_per_catalogue_checks` | `catalogue-check report --no-probe` writes JSON with 23 catalogues. Each has a node name, no probe result, no service inventory, and all its configuration checks passing. | The results page's data file is built correctly, without using the network. |

### `tests/test_inventory.py`: the service inventory

Each test serves a small catalogue through `httpx.MockTransport`, in the EEN
services API envelope `{total, from, to, results}`; no network is used.

| # | Test | What it asserts | Why |
|---|---|---|---|
| 20 | `test_inventory_reads_a_catalogue_of_one_page` | A catalogue of 6 services on one page is read in 1 request, with no paging parameters. Each service keeps its id, name, webpage, a plain-text summary, its scientific domains and categories as labels, and its contact. | The count on each card and the list in the pop-up come from this reduction of each record. |
| 21 | `test_inventory_pages_with_from_and_quantity` | A catalogue of 21 services, 10 per page, is read completely in 2 requests; the second asks for `from=10&quantity=100`. | Catalogues larger than one page, such as Data Terra and PaNOSC, are listed in full. |
| 22 | `test_inventory_copes_with_a_server_that_ignores_from` | A server that ignores `from` but honours `quantity` still yields all 34 distinct services, and the inventory notes that `from` was ignored. | The D4Science catalogues (DTO, Italy) behave this way; duplicates must not inflate the count. |
| 23 | `test_inventory_reports_a_listing_short_of_the_declared_total` | A catalogue that declares 5 services but returns 3 is reported as incomplete (3 of 5), stops after a page with nothing new, and says so in a note. | A count on a card never hides a gap between what a catalogue declares and what it returns. |
| 24 | `test_contacts_and_domains_of_the_services` | The contact is the helpdesk page, else the helpdesk email (a URL given there counts as a page), else the first public contact; a security or main contact alone gives none. Grouping by domain puts a service with two domains under both, one with none under "No domain given", orders domains by size with "Other" last, and skips catalogues without an inventory. | The table "Services by scientific domain" and its pop-ups are built from exactly this. |
| 25 | `test_helpdesk_falls_back_on_the_node_landing_page` | From the node landing page checks (eosc-basic-compliance, point 6), each node keeps the first route its landing page gives: a `mailto:` is a helpdesk email, a link named Contact a contact page; a node whose landing page could not be read (FIREWALL) has none. A service shows its own contact first, else its node helpdesk, else none. The grouping by domain carries the node helpdesk to every service. | The "Helpdesk contact" column of the domain pop-ups is built from exactly this, and says where each contact comes from. |

### `tests/test_repositories.py`: the repositories of a Research Product Catalogue

Each test serves a small catalogue through `httpx.MockTransport`; no network is
used.

| # | Test | What it asserts | Why |
|---|---|---|---|
| 26 | `test_a_single_repository_is_the_catalogue_itself` | Without a `repositories` field, the catalogue is one repository, named by its Identify `repositoryName`, with its website and endpoint; without a client, no request is sent and its records are not counted. | Eight of the eleven catalogues are one repository each. |
| 27 | `test_a_single_repository_takes_the_record_total_its_catalogue_reports` | A catalogue that is one repository is asked `ListIdentifiers` with `oai_dc`; the `completeListSize` of its first `resumptionToken` is its number of records, marked reported, in 1 request. | CERN Open Data, the two IRIS catalogues, RODARE and Zenodo report their total. |
| 28 | `test_without_a_reported_total_the_identifiers_are_counted_in_another_format` | A catalogue that cannot answer in `oai_dc` is asked again in the first format of `ListMetadataFormats`; without a reported total, the identifiers of every page are counted, deleted ones left out, and marked counted. | The IRIS catalogues only serve `oai_openaire`; RepOD gives no total, BBMRI-ERIC and DataverseLV return their whole list in one page. |
| 29 | `test_provenance_groups_records_by_their_innermost_origin` | Records read over two `ListRecords` pages are grouped by the innermost provenance `baseURL`; an origin is named by its Identify answer, else by its host; records without provenance are the catalogue's own; the second page is asked with `resumptionToken` only. | The Czech National Metadata Directory harvests LINDAT and Zenodo; a re-harvested record belongs to its original source. |
| 30 | `test_a_source_label_names_the_repository_before_the_provenance` | With a `label` element, records are grouped by its value first: one repository per label value, whatever the provenance of its records, with the homepage from `urls` and the most frequent provenance `baseURL`; records without the label fall back on their provenance. | Data Terra tells apart NFDI4Earth and its Service Database only by `earthdata:source`. |
| 31 | `test_ckan_organizations_are_the_data_providers_of_an_aggregator` | Each CKAN organization with records is one repository, its URL the first link of its description, else its page on the aggregator; empty ones are left out with a note. | B2FIND's data providers are its organizations. |
| 32 | `test_hosting_repositories_are_the_repository_ids_of_the_aggregator_records` | For an aggregator, each repository identifier (`repositoryID`) its records declare is one hosting repository, counted through CKAN facets: its name, its registry identifier and link, its number of records, and the data providers that hold it; the homepage of the provider is taken only when the provider holds that identifier alone; the records without an identifier are counted in a note. | B2FIND's 95 data providers include aggregators (CESSDA, DANS, GFZ); the repositories that hold the records are named by their re3data, FAIRsharing or OpenDOAR identifier. |
| 33 | `test_a_self_catalogue_is_its_own_hosting_repository_with_its_identifier` | A catalogue that is one data provider is also its own hosting repository, with the registry identifier set in `catalogues.yaml` (`repositories.id`) and its link. | So that RODARE, found by PaNOSC and by B2FIND, is one hosting repository, matched by its re3data identifier. |
| 34 | `test_bad_repositories_settings_are_rejected[…unknown repositories method]` | An unknown method is rejected. | Only the three methods exist. |
| 35 | `test_bad_repositories_settings_are_rejected[…needs a prefix]` | `provenance` without a `prefix` is rejected. | ListRecords needs a metadataPrefix. |
| 36 | `test_bad_repositories_settings_are_rejected[…https api URL]` | `ckan-organizations` with an `http://` api is rejected. | HTTPS only. |
| 37 | `test_bad_repositories_settings_are_rejected[…https URLs]` | A `urls` entry that is not an `https://` URL is rejected. | Homepages set by hand are HTTPS too. |
| 38 | `test_bad_repositories_settings_are_rejected[…a registry identifier]` | A repositories `id` that is not a registry identifier (`re3data:r3d...`, `fairsharing:...`, `opendoar:...` or an https URL) is rejected. | Hosting repositories are matched by identifier; a bare r3d number would never match. |
| 39 | `test_bad_repositories_settings_are_rejected[…of a self catalogue]` | A repositories `id` on a catalogue whose method is not `self` is rejected. | An aggregator holds many repositories; their identifiers come from its records. |
| 40 | `test_the_summary_counts_unique_repositories_and_contributing_nodes` | Data providers found by several catalogues are merged on their homepage (scheme, `www.` and trailing slash aside), with the largest record count kept, not their sum, and the catalogue that gave it, and each catalogue kept; the totals count contributing nodes, catalogues, data providers found and unique data providers; a catalogue without repositories is left out. | The table "Research products: unique data providers" never counts a data provider twice, such as RODARE (PaNOSC and B2FIND). |
| 41 | `test_the_hosting_summary_merges_by_registry_identifier_or_homepage` | Hosting repositories are merged across catalogues when they share a registry identifier (case aside) or a homepage, one shared key being enough; the largest record count is kept and every catalogue that found them is listed; the totals count nodes, catalogues, repositories found, unique ones and those with an identifier. | Zenodo is named by EOSC DTO, by the Czech directory and possibly by B2FIND under different homepages or identifiers; it is one hosting repository. |
| 42 | `test_rome_time_uses_cet_in_winter_and_cest_in_summer` | A UTC timestamp is shown in Rome time: 17 December 2026, 17:27 CET for 16:27 UTC, 20 October 2026, 22:13 CEST for 20:13 UTC; summer time starts and ends at 01:00 UTC on the last Sunday of March and of October. | Every date and time on the results page and in the reports is shown in Rome time, while results.json keeps UTC. |
| 43 | `test_rome_date_moves_past_midnight_and_keeps_bad_values` | The Rome date of 22:53 UTC on 7 October 2026 is 8 October; a value that is not a timestamp is shown unchanged, an empty one as nothing. | A run late in the evening (UTC) belongs to the next day in Rome; a malformed timestamp must not stop a report. |
| 44 | `test_a_timeout_is_probed_again_and_the_second_answer_counts` | A first probe that times out is made once more; the second answer is the result, and the first is kept with it. | One slow answer is not an outage. |
| 45 | `test_an_http_5xx_is_probed_again` | A server-side error (HTTP 503) is probed again; when the second attempt fails too, the result is a failure, with the first attempt kept. | Server errors are often short. |
| 46 | `test_a_good_answer_is_not_probed_again` | A probe that passed is not made a second time; an HTTP 404 is. | Only failures add a request. |
| 47 | `test_the_markdown_cell_names_the_first_attempt` | The Markdown results say that the answer came on the 2nd attempt and what the first one gave. | A reader sees that the endpoint was slow. |
| 48 | `test_known_hosting_names_are_not_asked_again_and_slow_lookups_lose_no_repository` | A hosting repository whose name is in `hosting-repositories.yaml` is not looked up again; with no time left for lookups, every repository is still counted with its records, shown by its identifier, and the note on records without an identifier counts only those. | B2FIND can be slow: the count must not depend on its speed. |
| 49 | `test_the_hosting_names_file_is_written_and_read_back` | The names read from an aggregator are written to the file and read back unchanged, with the time of the run in Rome time; without the file, no name is known. | The file is written by `catalogue-check hosting` and read by every run. |
| 50 | `test_only_the_set_of_the_node_is_counted_in_a_shared_repository` | When a self catalogue has a set, only that OAI-PMH set is asked for and counted, in every metadata format tried; the data provider has the set's name and homepage, while the hosting repository stays the whole repository; a set without records gives a note, not a count of 0. | The European DTO Node's records are one community of Zenodo; counting all of Zenodo gave the Node about 9.5 million records that are not its own. |
| 51 | `test_bad_repositories_settings_are_rejected[…one OAI-PMH set]` | A repositories set without its id, name and https URL is rejected. | A set without a name or homepage would be shown as the whole repository. |
| 52 | `test_a_retest_probes_only_the_failed_catalogue_and_keeps_the_first_failure` | A retest contacts only the catalogues that failed; when one answers, its result becomes the new answer, the failure of the full run is kept with it, and the time of the full run does not change. | A retest corrects one result; it is not a new full run. |
| 53 | `test_a_retest_with_the_same_failure_changes_nothing` | A catalogue that fails in the same way leaves the results exactly as they were. | Unchanged results are not published again, and the dashboard is not rebuilt. |
| 54 | `test_the_retest_command_contacts_nothing_when_no_catalogue_failed` | `catalogue-check retest` on results without failures ends with `changed=false` and writes nothing. | Once every catalogue answers, the later attempts do nothing. |

On the [results page](https://marioreale.github.io/eosc-catalogues-test/),
selecting a test in the Test suite list opens these descriptions. They are kept
in `site/test-descriptions.json`.

## What the results page shows

The page reads `results.json` and shows one card per catalogue. Service
Catalogues appear in green, Research Product Catalogues in pink. Each card
has its node's logo, and the page can be filtered by node. Selecting a logo
opens, in a new tab, the node's page on eosc.eu, the one linked from the node's
card in the EOSC Nodes tab of [Building the EOSC Federation](https://eosc.eu/building-the-eosc-federation)
(for example `https://eosc.eu/building-the-eosc-federation/eosc-node-czechia`). The same page is
published on GitHub Pages and copied to `results/` in the repository.

Each Service Catalogue card also has a **Services** row: the number of services
listed in this run, the total the catalogue declares, the number of requests, and
its three most frequent scientific domains. **List all** opens a pop-up with
every service, sorted by name: name and abbreviation, summary, id, scientific
domains and a link to its webpage, with a filter box. Inventory notes, if any,
are shown at the top of the pop-up.

At the end of the Service Catalogues section, the table **Services by
scientific domain** groups all the listed services by the scientific domains
their records declare. Each row gives the domain, the number of services, the
providing nodes with their counts, and a summary: the number of nodes and the
largest one, the three main categories, and three example services. A service
with several domains is counted under each. The button of each row opens a
pop-up with every service of the domain: its summary, the providing node and
catalogue, the **service endpoint URL** (the `webpage` of the record), and the
**helpdesk contact**: the contact of the record when it gives one, else the
node helpdesk found on the node landing page (NLP, see
[Node helpdesks](#node-helpdesks-nlp)); each contact says which of the two it
is. The same grouping is in `results/README.md`.

Each Research Product Catalogue card has a **Data providers** row: the number
of different, unique data providers the catalogue gets its records from, how
they were found (see [Repositories](#5-repositories)), and the records and
requests read. **List all** opens a pop-up with every data provider: its name,
its homepage, its OAI-PMH or source URL, its number of records and how it was
found, with a filter box. Below it, a **Hosting repositories** row gives the
number of hosting repositories, how many have a registry identifier and how
many records name one; its **List all** opens them with their homepage, their
registry identifier (linked to the registry), their number of records and the
data providers that hold them. `results/README.md` lists both, per catalogue.

At the end of the Research Product Catalogues section, the table **Research
products: unique data providers** gives the total number of unique data
providers, of hosting repositories and of contributing nodes, and per node its
catalogues, its unique data providers and its hosting repositories. A data
provider found by more than one catalogue (same homepage, scheme, `www.` and
trailing slash aside) is counted once, with the largest record count found,
not the sum; a hosting repository, when it has the same registry identifier or
the same homepage. Each count opens the data providers or the hosting
repositories of the node, or of all nodes, with the catalogues that found them;
the pop-ups for all nodes add a **Contributing node** column, after the
homepage URL, naming the node (or nodes) whose catalogues found each one. The
same table is in `results/README.md`, and the data in `results.json` as
`repository_summary` and `hosting_summary`.

| Badge | Meaning |
|---|---|
| UP | All configuration checks passed, and the probe passed with no observation. |
| UP · NOTE | The probe passed but recorded an observation, e.g. Identify declares a different `baseURL`. Select the badge to read the note in a pop-up. |
| TIMEOUT | No answer within 20 s. |
| DOWN | The probe returned `fail` (not HTTP 200, or not the expected format) or `error` (connection or TLS). |
| CONFIG FAILS | At least one configuration check failed. |
| NOT PROBED | The JSON was built with `--no-probe`. |

The header counts catalogues, unique data providers, nodes, endpoints that answered, and tests
passed. The test list comes from the JUnit XML of the same run. Selecting one of the boxes
opens a pop-up listing what it counts, from the same `results.json`; the unique data providers
box instead goes to the table **Research products: unique data providers** at the end of the
Research Product Catalogues section:

| Box | Pop-up |
|---|---|
| Service Catalogues | Each Service Catalogue, its endpoint, its contributing node and the number of services it lists; selecting the number opens the list of its services. |
| Research Product Catalogues | Each Research Product Catalogue, its OAI-PMH base URL, its contributing node and the number of data providers it has; selecting the number opens the list of its data providers. |
| unique data providers | No pop-up: a link to the table Research products: unique data providers (`#rp-summary`), which lists the unique data providers and hosting repositories per node and in all, each count with its own pop-up. The box shows the total and the number of contributing nodes, from `repository_summary` in `results.json`. |
| contributing nodes | Each node with the catalogues it contributes, marked Service or Research Product. |
| endpoints answered the probe | Each endpoint queried, its node and the probe result (HTTP status, time); endpoints that did not answer first. |
| tests passed | Each test case, its file and its outcome; failed tests first. |

## What is not tested

- Compliance with the EOSC EU Node services API schema or the OpenAIRE
  guidelines.
- OAI-PMH harvesting: `ListRecords` is read only for the aggregators whose
  repositories are found by provenance (Data Terra, Czech National Metadata
  Directory), to count each record's source; records are not validated or kept.
- Validation of the service records: the inventory lists what each Service
  Catalogue returns, without checking it against the EEN services API schema.
- Metadata quality, including DCAT/DCAT-AP.
- Authentication, rate limits, or behaviour over time; each run sends a single
  request per endpoint.

A green probe only means the endpoint was up and answered in the expected
format at the time of the run.

## Running it locally

```sh
uv sync --locked
uv run ruff check src tests
uv run pytest -q                                   # the 54 tests, offline
uv run catalogue-check catalogues                  # list and validate catalogues.yaml
uv run catalogue-check report --no-probe           # results.json without network
uv run pytest -q --junitxml=junit.xml
uv run catalogue-check report --junit junit.xml --out site/results.json
python3 -m http.server -d site 8000                # then open http://localhost:8000
uv run catalogue-check report --junit junit.xml --out site/results.json --markdown results/README.md
uv run catalogue-check bundle                      # results/index.html, one self-contained file
uv run catalogue-check helpdesks                   # refresh node-helpdesks.yaml from eosc-basic-compliance
uv run catalogue-check hosting                     # refresh hosting-repositories.yaml from B2FIND
```

Adding a Service or Research Product Catalogue, a new node, re-running the
suite online and re-publishing the results are described step by step in the
[deployment guide](deployment-guide.md).
