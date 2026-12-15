# Results

The same results as the [results page](https://marioreale.github.io/eosc-catalogues-test/), updated by the
`results page` workflow on every run.

**[Open the copy of the page in this directory](https://htmlpreview.github.io/?https://github.com/marioreale/eosc-catalogues-test/blob/main/results/index.html)**
(shown through HTML Preview, since GitHub displays HTML files as source).

- `index.html`: the whole results page in one self-contained file, with styles,
  script, data and logos inlined. It shows the same page when opened through the
  links above, from a clone, or after download (web fonts load when online).
  GitHub itself shows HTML files as source code, not as pages.
- `results.json`: the data of the run.
- `README.md`: this summary.

Generated 2026-12-15T12:28:56Z from commit `3b9b330` ([CI run](https://github.com/marioreale/eosc-catalogues-test/actions/runs/49539679220)).

- Catalogues: 25 from 16 nodes
- Configuration checks passed: 138 of 138
- Endpoints that answered the probe: 25 of 25
- Tests: 41 passed, 0 failed, 0 skipped, of 41
- Services listed: 135 from 12 Service Catalogues
- Data providers: 112 from 13 Research Product Catalogues

| Node | Catalogue | Type | Checks | Probe | Services or data providers | Notes |
|---|---|---|---|---|---|---|
| BBMRI-ERIC | [EOSC Node BBMRI-ERIC Service Catalogue](https://eosc-catalogue.bbmri-eric.eu/services) | Service | 5/5 | Up (HTTP 200 · 0.57 s) | 6 listed |  |
| EOSC Finland | [EOSC-FI Service Catalogue](https://data.eosc.fi/v1/services) | Service | 5/5 | Up (HTTP 200 · 1.12 s) | 8 listed |  |
| EOSC DTO (D4Science) | [European DTO Service Catalogue](https://gcat.d4science.org/gcat/ext/eosc/EOSC-Node-DTO/services) | Service | 5/5 | Up (HTTP 200 · 1.63 s) | 34 listed |  |
| EOSC Node Slovakia | [EOSC Slovakia - Service Catalogue](https://sc.eosc.sk/api/v1/services) | Service | 5/5 | Up (HTTP 200 · 0.58 s) | 3 listed |  |
| Data Terra | [Data Terra EOSC Node Service Catalogue](https://services.earth-data.eu/services) | Service | 5/5 | Up (HTTP 200 · 0.52 s) | 21 listed |  |
| EUDAT | [EUDAT Node Service Catalogue](https://portal.eudat.eu/api/services) | Service | 5/5 | Up (HTTP 200 · 0.7 s) | 7 listed |  |
| GÉANT | [GEANT Service Catalogue](https://geant-node-catalogue.geant.org/services) | Service | 5/5 | Up (HTTP 200 · 0.72 s) | 4 listed |  |
| EGI | [EGI Service Catalogue](https://egi-eosc-catalogue.dyn.cloud.e-infra.cz/services) | Service | 5/5 | Up (HTTP 200 · 1.25 s) | 16 listed |  |
| EOSC Node Italy | [EOSC Node \| Italy Service Catalogue](https://gcat.d4science.org/gcat/ext/eosc/EOSC-IT_Node/services) | Service | 5/5 | Up (HTTP 200 · 0.44 s) | 6 listed |  |
| PaNOSC | [PaNOSC Service Catalogue](https://pan-training.eu/service-catalogue/api/v3/services) | Service | 5/5 | Up (HTTP 200 · 0.63 s) | 19 listed |  |
| EOSC Node Scholarly Commons | [EOSC Node \| Scholarly Commons Service Catalogue](https://eosc.scholarlycommons.eu/api/eosc/v1/services) | Service | 5/5 | Up (HTTP 200 · 0.55 s) | 10 listed |  |
| Life Sciences Connect | [EOSC Node \| Life Sciences Connect Service Catalogue](https://node.eosc-lifesciences-connect.eu/catalogue/services) | Service | 5/5 | Up (HTTP 200 · 0.72 s) | 1 listed |  |
| BBMRI-ERIC | [EOSC Node BBMRI-ERIC Data Set Catalogue](https://eosc-catalogue.bbmri-eric.eu/oai) | Research product | 6/6 | Up (HTTP 200 · 0.52 s) | 1 data provider, 1 hosting repository |  |
| CERN | [CERN Open Data Portal](https://opendata.cern/oai2d) | Research product | 6/6 | Up (HTTP 200 · 0.87 s) | 1 data provider, 1 hosting repository |  |
| EOSC Node Italy | [CNR IRIS](https://iris.cnr.it/oai/openaire4) | Research product | 6/6 | Up (HTTP 200 · 0.76 s) | 1 data provider, 1 hosting repository |  |
| EOSC Node Italy | [IRIS AperTO (Università di Torino)](https://iris.unito.it/oai/openaire4) | Research product | 6/6 | Up (HTTP 200 · 0.71 s) | 1 data provider, 1 hosting repository |  |
| Data Terra | [Data Terra research products](https://resources.earth-data.eu/oai) | Research product | 6/6 | Up (HTTP 200 · 0.64 s) | 4 data providers, 4 hosting repositories |  |
| PaNOSC | [RODARE (Rossendorf Data Repository)](https://rodare.hzdr.de/oai2d) | Research product | 6/6 | Up (HTTP 200 · 0.77 s) | 1 data provider, 1 hosting repository |  |
| EUDAT | [B2FIND](https://b2find.eudat.eu/oai) | Research product | 6/6 | Up · note (HTTP 200 · 1.42 s) | 95 data providers, 67 hosting repositories | Identify declares baseURL http://131.175.206.246/oai, not the endpoint queried |
| EOSC DTO (D4Science) | [EOSC Node \| EU DTO Zenodo Community](https://zenodo.org/oai2d) | Research product | 6/6 | Up (HTTP 200 · 0.51 s) | 1 data provider, 1 hosting repository |  |
| EOSC Node Czechia | [National Metadata Directory](https://nma.du.cesnet.cz/oai2d) | Research product | 6/6 | Up (HTTP 200 · 1.47 s) | 3 data providers, 3 hosting repositories |  |
| EOSC Node Poland | [Most Wiedzy Open Research Data Catalog](https://mostwiedzy.pl/en/oai-pmh) | Research product | 6/6 | Up · note (HTTP 200 · 1.0 s) | 1 data provider, 1 hosting repository | Identify declares baseURL https://mostwiedzy.pl/en/oai-pmh/, not the endpoint queried |
| EOSC Node Poland | [RepOD Repository for Open Data](https://repod.icm.edu.pl/oai) | Research product | 6/6 | Up (HTTP 200 · 1.95 s) | 1 data provider, 1 hosting repository |  |
| EOSC Node Poland | [ROHub](https://api.rohub.org/api/oai2d/) | Research product | 6/6 | Up · note (HTTP 200 · 0.88 s) | 1 data provider, 1 hosting repository | Identify declares baseURL https://&lt;arguments.base.Str object at 0x7fe4d6654fd0&gt;/api/oai2d/, not the endpoint queried |
| EOSC Node Latvia | [DataverseLV Dataverse OAI Archive](https://dv.dataverse.lv/oai) | Research product | 6/6 | Up (HTTP 200 · 0.72 s) | 1 data provider, 1 hosting repository |  |

## Services by scientific domain

A service with several domains is counted under each of them. The service URL
is the webpage of the record. The helpdesk contact is the record's helpdesk
page, else its helpdesk email, else its first public contact; when the record
gives none, the node helpdesk found on the node landing page (NLP).

| Domain | Services | Providing nodes |
|---|---|---|
| Natural sciences | 62 | Data Terra (20), PaNOSC (19), EOSC DTO (D4Science) (18), EOSC Node Italy (3), EOSC Node Slovakia (2) |
| Generic | 51 | EGI (16), EOSC Finland (8), EOSC Node Scholarly Commons (8), EUDAT (7), EOSC Node Italy (4), GÉANT (4), Data Terra (2), EOSC Node Slovakia (1), Life Sciences Connect (1) |
| Engineering and technology | 17 | EOSC DTO (D4Science) (14), EOSC Node Italy (3) |
| Medical and health sciences | 9 | BBMRI-ERIC (6), PaNOSC (2), EOSC Node Slovakia (1) |
| Agricultural sciences | 8 | EOSC DTO (D4Science) (4), EOSC Node Italy (3), EOSC Node Slovakia (1) |
| Humanities | 2 | EOSC Node Scholarly Commons (2) |
| Social sciences | 2 | EOSC Node Scholarly Commons (2) |
| Other | 6 | EOSC DTO (D4Science) (6) |

<details>
<summary>Natural sciences: 62 services</summary>

| # | Service | Node | Service URL | Helpdesk contact |
|---|---|---|---|---|
| 1 | ACMCC Network Visualisation Tool | Data Terra | <https://dataviz.icare.univ-lille.fr/acsm_dataviz> | [helpdesk@earth-data.eu](mailto:helpdesk@earth-data.eu) (node helpdesk, NLP) |
| 2 | ACTRIS-FR Lidar Panel | Data Terra | <https://dataviz.icare.univ-lille.fr/lidar_panel/> | [helpdesk@earth-data.eu](mailto:helpdesk@earth-data.eu) (node helpdesk, NLP) |
| 3 | AERIS/ICARE Co-location and extraction tool | Data Terra | <https://dataviz.icare.univ-lille.fr/colocation/> | [helpdesk@earth-data.eu](mailto:helpdesk@earth-data.eu) (node helpdesk, NLP) |
| 4 | AERIS/ICARE Stations Hub | Data Terra | <https://dataviz.icare.univ-lille.fr/stations-hub> | [helpdesk@earth-data.eu](mailto:helpdesk@earth-data.eu) (node helpdesk, NLP) |
| 5 | ALBA synchrotron Data Portal | PaNOSC | <https://data.cells.es/> | [helpdesk@panosc.eu](mailto:helpdesk@panosc.eu) |
| 6 | Carbon Data notebooks | EOSC DTO (D4Science) | <https://eosc-dto.d4science.org/web/marineenvironmentalindicators> | [bcdc@uib.no](mailto:bcdc@uib.no) |
| 7 | Carbon-Plankton Dynamics VLab | EOSC DTO (D4Science) | <https://eosc-dto.d4science.org/web/carbonplanktondynamics> | [support@d4science.org](mailto:support@d4science.org) |
| 8 | Catalogue AERIS | Data Terra | <https://www.aeris-data.fr/catalogue/> | [helpdesk@earth-data.eu](mailto:helpdesk@earth-data.eu) (node helpdesk, NLP) |
| 9 | Catalogue THEIA | Data Terra | <https://catalogue.theia.data-terra.org/> | [helpdesk@earth-data.eu](mailto:helpdesk@earth-data.eu) (node helpdesk, NLP) |
| 10 | Coastal Currents from Observations VLab | EOSC DTO (D4Science) | <https://eosc-dto.d4science.org/web/coastalcurrentsfromobservations> | [support@d4science.org](mailto:support@d4science.org) |
| 11 | D4Science Cloud Computing Platform | EOSC Node Italy | <https://eosc.it/web/eosc-it_lab/cloud-computing-platform> | [support@d4science.org](mailto:support@d4science.org) |
| 12 | D4Science Cloud Computing Platform (CCP) | EOSC DTO (D4Science) | <https://eosc-dto.d4science.org/web/eoscnodeeudto-lab/cloud-computing-platform> | [support@d4science.org](mailto:support@d4science.org) |
| 13 | D4Science Galaxy | EOSC DTO (D4Science) | <https://eosc-dto.d4science.org/web/eoscnodeeudto-lab> | [support@d4science.org](mailto:support@d4science.org) |
| 14 | D4Science JupyterLab | EOSC DTO (D4Science) | <https://eosc-dto.d4science.org/web/eoscnodeeudto-lab/jupyterlab> | [support@d4science.org](mailto:support@d4science.org) |
| 15 | D4Science JupyterLab | EOSC Node Italy | <https://eosc.it/web/eosc-it_lab/jupyterlab> | [support@d4science.org](mailto:support@d4science.org) |
| 16 | D4Science RStudio | EOSC DTO (D4Science) | <https://eosc-dto.d4science.org/web/eoscnodeeudto-lab/rstudio> | [support@d4science.org](mailto:support@d4science.org) |
| 17 | D4Science RStudio | EOSC Node Italy | <https://eosc.it/web/eosc-it_lab/rstudio> | [support@d4science.org](mailto:support@d4science.org) |
| 18 | DAALIA | Data Terra | <https://ap.icare.univ-lille.fr/daalia/> | [helpdesk@earth-data.eu](mailto:helpdesk@earth-data.eu) (node helpdesk, NLP) |
| 19 | DAPHNE Public Data Portal | PaNOSC | <https://public-data.desy.de/> | [helpdesk@panosc.eu](mailto:helpdesk@panosc.eu) |
| 20 | DESY Public Data Repository | PaNOSC | <https://public-doi.desy.de/> | [helpdesk@panosc.eu](mailto:helpdesk@panosc.eu) |
| 21 | Digital Surface Models from Optical stereoscopic very-high resolution imagery | Data Terra | <https://en.poleterresolide.fr/on-demand-processing/#/mns> | [helpdesk@earth-data.eu](mailto:helpdesk@earth-data.eu) (node helpdesk, NLP) |
| 22 | Ecosystem Workbench Vlab | EOSC DTO (D4Science) | <https://eosc-dto.d4science.org/web/ecosystem-workbench> | [alexandre.schickele@usys.ethz.ch](mailto:alexandre.schickele@usys.ethz.ch) |
| 23 | Emissions of atmospheric Compounds and Compilation of Ancillary Data | Data Terra | <https://eccad.sedoo.fr/#/catalogue> | [helpdesk@earth-data.eu](mailto:helpdesk@earth-data.eu) (node helpdesk, NLP) |
| 24 | ESRF data repository | PaNOSC | <https://data.esrf.fr> | [helpdesk@panosc.eu](mailto:helpdesk@panosc.eu) |
| 25 | ESRF VISA Service | PaNOSC | <https://visa.esrf.fr> | [helpdesk@panosc.eu](mailto:helpdesk@panosc.eu) |
| 26 | Eutrophication Workbench VLab | EOSC DTO (D4Science) | <https://eosc-dto.d4science.org/web/eutrophication-workbench> | [support@d4science.org](mailto:support@d4science.org) |
| 27 | Galaxy Ecology | Data Terra | <https://ecology.usegalaxy.eu/> | [helpdesk@earth-data.eu](mailto:helpdesk@earth-data.eu) (node helpdesk, NLP) |
| 28 | Galaxy for Earth System Sciences | Data Terra | <https://earth-system.usegalaxy.eu/> | [helpdesk@earth-data.eu](mailto:helpdesk@earth-data.eu) (node helpdesk, NLP) |
| 29 | Genome of Slovakia | EOSC Node Slovakia | <https://gos.cusp.uniba.sk/> | [gos@cusp.uniba.sk](mailto:gos@cusp.uniba.sk) |
| 30 | GEODES | Data Terra | <https://geodes-portal.cnes.fr> | [helpdesk@earth-data.eu](mailto:helpdesk@earth-data.eu) (node helpdesk, NLP) |
| 31 | Geodesy Plotter | Data Terra | <https://www.poleterresolide.fr/geodesy-plotter> | [helpdesk@earth-data.eu](mailto:helpdesk@earth-data.eu) (node helpdesk, NLP) |
| 32 | Global Fisheries Atlas VLab | EOSC DTO (D4Science) | <https://eosc-dto.d4science.org/web/globalfisheriesatlas> | [support@d4science.org](mailto:support@d4science.org) |
| 33 | Human Organ Atlas | PaNOSC | <https://human-organ-atlas.esrf.fr/> | [helpdesk@panosc.eu](mailto:helpdesk@panosc.eu) |
| 34 | HZDR Data Repository RODARE | PaNOSC | <https://rodare.hzdr.de> | [helpdesk@panosc.eu](mailto:helpdesk@panosc.eu) |
| 35 | HZDR Metadata Catalogue SciCat | PaNOSC | <https://scicat.hzdr.de> | [helpdesk@panosc.eu](mailto:helpdesk@panosc.eu) |
| 36 | IAGOS Footprint Viewer | Data Terra | <http://iagos.aeris-data.fr/atmo-access-iagos-footprints-service-user-guide/> | [helpdesk@earth-data.eu](mailto:helpdesk@earth-data.eu) (node helpdesk, NLP) |
| 37 | Integration of Coastal Oceans Observations along Europe VLab | EOSC DTO (D4Science) | <https://eosc-dto.d4science.org/web/icooe> | [support@d4science.org](mailto:support@d4science.org) |
| 38 | Marine Environmental Indicators (MEI) VLab | EOSC DTO (D4Science) | <https://eosc-dto.d4science.org/web/marineenvironmentalindicators> | [support@d4science.org](mailto:support@d4science.org) |
| 39 | Materials Cloud Archive | PaNOSC | <https://archive.materialscloud.org/> | [helpdesk@panosc.eu](mailto:helpdesk@panosc.eu) |
| 40 | MAX IV Metadata Catalogue SciCat | PaNOSC | <https://scicat.maxiv.lu.se> | [helpdesk@panosc.eu](mailto:helpdesk@panosc.eu) |
| 41 | MAX IV Open Data Repository | PaNOSC | <https://doi.maxiv.lu.se> | [helpdesk@panosc.eu](mailto:helpdesk@panosc.eu) |
| 42 | MEI Generator | EOSC DTO (D4Science) | <https://eosc-dto.d4science.org/web/marineenvironmentalindicators> | [oclab@cmcc.it](mailto:oclab@cmcc.it) |
| 43 | OceanPatterns notebooks | EOSC DTO (D4Science) | <https://eosc-dto.d4science.org/web/marineenvironmentalindicators/> | [kevin.balem@ifremer.fr](mailto:kevin.balem@ifremer.fr) |
| 44 | OceanRegimes notebooks | EOSC DTO (D4Science) | <https://eosc-dto.d4science.org/web/marineenvironmentalindicators/> | [kevin.balem@ifremer.fr](mailto:kevin.balem@ifremer.fr) |
| 45 | ODATIS Data Catalogue | Data Terra | <https://www.odatis-ocean.fr/en/data-and-services/data-access/direct-access-to-the-data-catalogue#/search?from=1&to=30> | [helpdesk@earth-data.eu](mailto:helpdesk@earth-data.eu) (node helpdesk, NLP) |
| 46 | ODATIS Resource Catalog | Data Terra | <https://www.odatis-ocean.fr/en/donnees-et-services/acces-aux-donnees/catalogue-de-ressources#/search?from=1&to=30> | [helpdesk@earth-data.eu](mailto:helpdesk@earth-data.eu) (node helpdesk, NLP) |
| 47 | Paleontology data portal | PaNOSC | <https://paleo.esrf.fr> | [helpdesk@panosc.eu](mailto:helpdesk@panosc.eu) |
| 48 | PaN-Finder | PaNOSC | <https://pan-finder.panosc.ess.eu> | [helpdesk@panosc.eu](mailto:helpdesk@panosc.eu) |
| 49 | PaN-Space | PaNOSC | <https://pan-space.hzdr.de> | [helpdesk@panosc.eu](mailto:helpdesk@panosc.eu) |
| 50 | PaN-Training | PaNOSC | <https://pan-training.eu> | [helpdesk@panosc.eu](mailto:helpdesk@panosc.eu) |
| 51 | PaNOSC Data Portal | PaNOSC | <https://data.panosc.eu> | [helpdesk@panosc.eu](mailto:helpdesk@panosc.eu) |
| 52 | PETRA III Public Data Repository | PaNOSC | <https://doi.desy.de/> | [helpdesk@panosc.eu](mailto:helpdesk@panosc.eu) |
| 53 | PSI Data Portal | PaNOSC | <https://doi.psi.ch> | [helpdesk@panosc.eu](mailto:helpdesk@panosc.eu) |
| 54 | RETROCHANGE Use Cases and Open Services | EOSC Node Slovakia | <https://eosc.sk/servicegate/retrochange/> | [helpdesk.eosc@cvtisr.sk](mailto:helpdesk.eosc@cvtisr.sk) |
| 55 | SEANOE Images: Open Repository of Marine Science Images and Videos | Data Terra | <https://images.seanoe.org/> | [helpdesk@earth-data.eu](mailto:helpdesk@earth-data.eu) (node helpdesk, NLP) |
| 56 | SEANOE: Sea scientific open data publication | Data Terra | <https://www.seanoe.org/> | [helpdesk@earth-data.eu](mailto:helpdesk@earth-data.eu) (node helpdesk, NLP) |
| 57 | Storm Severity Index (SSI) notebook | EOSC DTO (D4Science) | <https://eosc-dto.d4science.org/web/marineenvironmentalindicators> | [janwillem.noteboom@knmi.nl](mailto:janwillem.noteboom@knmi.nl) |
| 58 | TeSSHub4EOSC | PaNOSC | <https://tesshub4eosc.hzdr.de/> | [helpdesk@panosc.eu](mailto:helpdesk@panosc.eu) |
| 59 | Volcano Space Observatory | Data Terra | <https://vso.icare.univ-lille.fr/> | [helpdesk@earth-data.eu](mailto:helpdesk@earth-data.eu) (node helpdesk, NLP) |
| 60 | VolcPlume Portal | Data Terra | <https://volcplume.aeris-data.fr> | [helpdesk@earth-data.eu](mailto:helpdesk@earth-data.eu) (node helpdesk, NLP) |
| 61 | webODV in Eutrophication-Workbench | EOSC DTO (D4Science) | <https://eosc-dto.d4science.org/web/eutrophication-workbench> | [sebastian.mieruch@awi.de](mailto:sebastian.mieruch@awi.de) |
| 62 | webODV in Physics-Workbench | EOSC DTO (D4Science) | <https://eosc-dto.d4science.org/web/physics-workbench/> | [sebastian.mieruch@awi.de](mailto:sebastian.mieruch@awi.de) |

</details>

<details>
<summary>Generic: 51 services</summary>

| # | Service | Node | Service URL | Helpdesk contact |
|---|---|---|---|---|
| 1 | AAI & SSO Earth-Data | Data Terra | <https://sso.earth-data.fr> | [helpdesk@earth-data.eu](mailto:helpdesk@earth-data.eu) (node helpdesk, NLP) |
| 2 | AquaINFRA Data Discovery and Access Service | EOSC Finland | <https://www.geoportti.fi/aquainfra> | [info@geoportti.fi](mailto:info@geoportti.fi) |
| 3 | Argos | EOSC Node Scholarly Commons | <https://argos.openaire.eu/portal/> | [https://argos.openaire.eu/portal/support.html](https://argos.openaire.eu/portal/support.html) |
| 4 | B2ACCESS | EUDAT | <https://b2access.eudat.eu/> | [helpdesk@eudat.eu](mailto:helpdesk@eudat.eu) |
| 5 | B2DROP | EUDAT | <https://b2drop.eudat.eu/> | [support@eudat.eu](mailto:support@eudat.eu) |
| 6 | B2FIND | EUDAT | <https://b2find.eudat.eu/> | [helpdesk@eudat.eu](mailto:helpdesk@eudat.eu) |
| 7 | B2HANDLE | EUDAT | <https://www.eudat.eu/service-catalogue/b2handle> | [support@eudat.eu](mailto:support@eudat.eu) |
| 8 | B2SAFE | EUDAT | <https://eudat.eu/service-catalogue/b2safe> | [helpdesk@eudat.eu](mailto:helpdesk@eudat.eu) |
| 9 | B2SHARE | EUDAT | <https://b2share.eudat.eu/> | [support@eudat.eu](mailto:support@eudat.eu) |
| 10 | Check-in | EGI | <https://www.egi.eu/service/check-in/> | [helpdesk@ggus.org](mailto:helpdesk@ggus.org) (node helpdesk, NLP) |
| 11 | Cloud Compute | EGI | <https://www.egi.eu/service/cloud-compute/> | [cloud-compute-support@mailman.egi.eu](mailto:cloud-compute-support@mailman.egi.eu) |
| 12 | Cloud Container Compute | EGI | <https://www.egi.eu/service/cloud-container-compute/> | [helpdesk@ggus.org](mailto:helpdesk@ggus.org) (node helpdesk, NLP) |
| 13 | D4Science Cloud Computing Platform | EOSC Node Italy | <https://eosc.it/web/eosc-it_lab/cloud-computing-platform> | [support@d4science.org](mailto:support@d4science.org) |
| 14 | D4Science Workspace | EOSC Node Italy | <https://eosc.it/web/eosc-it_lab/workspace> | [support@d4science.org](mailto:support@d4science.org) |
| 15 | Data Transfer | EGI | <https://www.egi.eu/service/data-transfer/> | [helpdesk@ggus.org](mailto:helpdesk@ggus.org) (node helpdesk, NLP) |
| 16 | DataCite | EUDAT | <https://eudat.eu/service-catalogue/datacite> | [helpdesk@eudat.eu](mailto:helpdesk@eudat.eu) |
| 17 | DataHub | EGI | <https://www.egi.eu/service/datahub/> | [helpdesk@ggus.org](mailto:helpdesk@ggus.org) (node helpdesk, NLP) |
| 18 | eduVPN | GÉANT | <https://www.eduvpn.org/> | [help@geant.org](mailto:help@geant.org) |
| 19 | Fairdata Services | EOSC Finland | <https://www.fairdata.fi> | [servicedesk@csc.fi](mailto:servicedesk@csc.fi) |
| 20 | File format validation service | EOSC Finland | <https://validation.digitalpreservation.fi/> | [pas-support@csc.fi](mailto:pas-support@csc.fi) |
| 21 | Finto - Finnish Ontology and Vocabulary Service | EOSC Finland | <https://finto.fi/en> | [finto-posti@helsinki.fi](mailto:finto-posti@helsinki.fi) |
| 22 | FitSM Training | EGI | <https://www.egi.eu/service/fitsm-training/> | [helpdesk@ggus.org](mailto:helpdesk@ggus.org) (node helpdesk, NLP) |
| 23 | Galaxy Europe | Life Sciences Connect | <https://catalogue.eosc-lifesciences-connect.eu/platform/galaxy-europe> | [https://eosc-lifesciences-connect.eu/contact-information](https://eosc-lifesciences-connect.eu/contact-information) (node helpdesk, NLP) |
| 24 | GEODES | Data Terra | <https://geodes-portal.cnes.fr> | [helpdesk@earth-data.eu](mailto:helpdesk@earth-data.eu) (node helpdesk, NLP) |
| 25 | GÉANT Data Transfer Node (DTN) Testing Facility | GÉANT | <https://network.geant.org/dtn/> | [https://network.geant.org/contact-the-dtn-tf-team/](https://network.geant.org/contact-the-dtn-tf-team/) |
| 26 | GÉANT security training | GÉANT | <https://security.geant.org/training/> | [https://geant.org/contact/](https://geant.org/contact/) |
| 27 | High-Throughput Compute | EGI | <https://www.egi.eu/service/high-throughput-compute/> | [helpdesk@ggus.org](mailto:helpdesk@ggus.org) (node helpdesk, NLP) |
| 28 | Infrastructure Manager | EGI | <https://www.egi.eu/service/infrastructure-manager/> | [helpdesk@ggus.org](mailto:helpdesk@ggus.org) (node helpdesk, NLP) |
| 29 | IRIS AperTO | EOSC Node Italy | <https://iris.unito.it/> | [catalogo-ricerca@unito.it](mailto:catalogo-ricerca@unito.it) |
| 30 | IRIS CNR | EOSC Node Italy | <https://iris.cnr.it/> | [prodotti.ricerca@cnr.it](mailto:prodotti.ricerca@cnr.it) |
| 31 | ISO 27001 Training | EGI | <https://www.egi.eu/service/iso-27001-training/> | [helpdesk@ggus.org](mailto:helpdesk@ggus.org) (node helpdesk, NLP) |
| 32 | NOMAD Central Platform | EOSC Finland | <https://about.nomad-lab.eu/> | [support@nomad-lab.eu](mailto:support@nomad-lab.eu) |
| 33 | Notebooks | EGI | <https://www.egi.eu/service/notebooks/> | [helpdesk@ggus.org](mailto:helpdesk@ggus.org) (node helpdesk, NLP) |
| 34 | Online Storage | EGI | <https://www.egi.eu/service/online-storage/> | [helpdesk@ggus.org](mailto:helpdesk@ggus.org) (node helpdesk, NLP) |
| 35 | OpenAIRE CONNECT | EOSC Node Scholarly Commons | <https://connect.openaire.eu/> | [https://connect.openaire.eu/support/helpdesk.html](https://connect.openaire.eu/support/helpdesk.html) |
| 36 | OpenAIRE Graph | EOSC Node Scholarly Commons | <https://graph.openaire.eu> | [https://graph.openaire.eu/helpdesk](https://graph.openaire.eu/helpdesk) |
| 37 | OpenAIRE MONITOR | EOSC Node Scholarly Commons | <https://monitor.openaire.eu/> | [https://www.openaire.eu/helpdesk](https://www.openaire.eu/helpdesk) |
| 38 | OpenAIRE PROVIDE | EOSC Node Scholarly Commons | <https://provide.openaire.eu> | [https://www.openaire.eu/helpdesk](https://www.openaire.eu/helpdesk) |
| 39 | OpenAIRE ScholeXplorer | EOSC Node Scholarly Commons | <https://scholexplorer.openaire.eu> | [https://scholexplorer.openaire.eu/contact-us](https://scholexplorer.openaire.eu/contact-us) |
| 40 | OpenAIRE UsageCounts | EOSC Node Scholarly Commons | <https://usagecounts.openaire.eu/> | [https://usagecounts.openaire.eu/contact](https://usagecounts.openaire.eu/contact) |
| 41 | OpenPlato | EOSC Node Scholarly Commons | <https://openplato.eu/> | [helpdesk@openaire.eu](mailto:helpdesk@openaire.eu) |
| 42 | Paituli | EOSC Finland | <https://paituli.csc.fi> | [servicedesk@csc.fi](mailto:servicedesk@csc.fi) |
| 43 | perfSONAR | GÉANT | <https://network.geant.org/perfsonar/> | [https://network.geant.org/contact-the-perfsonar-team/](https://network.geant.org/contact-the-perfsonar-team/) |
| 44 | Replay | EGI | <https://www.egi.eu/service/replay> | [helpdesk@ggus.org](mailto:helpdesk@ggus.org) (node helpdesk, NLP) |
| 45 | Research.fi | EOSC Finland | <https://research.fi/en/> | [tiedejatutkimus@csc.fi](mailto:tiedejatutkimus@csc.fi) |
| 46 | Secret Store | EGI | <https://www.egi.eu/service/secrets-store/> | [helpdesk@ggus.org](mailto:helpdesk@ggus.org) (node helpdesk, NLP) |
| 47 | SK CRIS - Information system for science and research | EOSC Node Slovakia | <https://www.skcris.sk/en> | [skcris.admin@cvtisr.sk](mailto:skcris.admin@cvtisr.sk) |
| 48 | Software Distribution | EGI | <https://www.egi.eu/service/software-distribution/> | [helpdesk@ggus.org](mailto:helpdesk@ggus.org) (node helpdesk, NLP) |
| 49 | The Language Bank of Finland | EOSC Finland | <https://www.kielipankki.fi/language-bank/> | [kielipankki@csc.fi](mailto:kielipankki@csc.fi) |
| 50 | Training Infrastructure | EGI | <https://www.egi.eu/service/training-infrastructure/> | [helpdesk@ggus.org](mailto:helpdesk@ggus.org) (node helpdesk, NLP) |
| 51 | Workload Manager | EGI | <https://www.egi.eu/service/workload-manager/> | [helpdesk@ggus.org](mailto:helpdesk@ggus.org) (node helpdesk, NLP) |

</details>

<details>
<summary>Engineering and technology: 17 services</summary>

| # | Service | Node | Service URL | Helpdesk contact |
|---|---|---|---|---|
| 1 | Beacon - Argo | EOSC DTO (D4Science) | <https://beacon-argo.d4science.org/swagger/> | [info@maris.nl](mailto:info@maris.nl) |
| 2 | Beacon - CMEMS BGC | EOSC DTO (D4Science) | <https://beacon-bgc.d4science.org/swagger/> | [info@maris.nl](mailto:info@maris.nl) |
| 3 | Beacon - CORA-PR (Profiles only) | EOSC DTO (D4Science) | <https://beacon-cora-pr.d4science.org/swagger/> | [info@maris.nl](mailto:info@maris.nl) |
| 4 | Beacon - CORA-TS (Timeseries only) | EOSC DTO (D4Science) | <https://beacon-cora-ts.d4science.org/swagger/> | [info@maris.nl](mailto:info@maris.nl) |
| 5 | Beacon - EMODnet Chemistry | EOSC DTO (D4Science) | <https://beacon-emodnet-chemistry.d4science.org/swagger/> | [info@maris.nl](mailto:info@maris.nl) |
| 6 | Beacon - Merged Eutrophicaton | EOSC DTO (D4Science) | <https://beacon-wb2-eutrophication.d4science.org/swagger/> | [info@maris.nl](mailto:info@maris.nl) |
| 7 | Beacon - Merged Temperature and Salinity | EOSC DTO (D4Science) | <https://beacon-wb1-ts.d4science.org/swagger/> | [info@maris.nl](mailto:info@maris.nl) |
| 8 | Beacon - SeaDataNet CDI | EOSC DTO (D4Science) | <https://beacon-seadatanet.d4science.org/swagger/> | [info@maris.nl](mailto:info@maris.nl) |
| 9 | Beacon - World Ocean Database | EOSC DTO (D4Science) | <https://beacon-wod.d4science.org/swagger/> | [info@maris.nl](mailto:info@maris.nl) |
| 10 | D4Science Cloud Computing Platform | EOSC Node Italy | <https://eosc.it/web/eosc-it_lab/cloud-computing-platform> | [support@d4science.org](mailto:support@d4science.org) |
| 11 | D4Science Cloud Computing Platform (CCP) | EOSC DTO (D4Science) | <https://eosc-dto.d4science.org/web/eoscnodeeudto-lab/cloud-computing-platform> | [support@d4science.org](mailto:support@d4science.org) |
| 12 | D4Science Galaxy | EOSC DTO (D4Science) | <https://eosc-dto.d4science.org/web/eoscnodeeudto-lab> | [support@d4science.org](mailto:support@d4science.org) |
| 13 | D4Science JupyterLab | EOSC DTO (D4Science) | <https://eosc-dto.d4science.org/web/eoscnodeeudto-lab/jupyterlab> | [support@d4science.org](mailto:support@d4science.org) |
| 14 | D4Science JupyterLab | EOSC Node Italy | <https://eosc.it/web/eosc-it_lab/jupyterlab> | [support@d4science.org](mailto:support@d4science.org) |
| 15 | D4Science RStudio | EOSC DTO (D4Science) | <https://eosc-dto.d4science.org/web/eoscnodeeudto-lab/rstudio> | [support@d4science.org](mailto:support@d4science.org) |
| 16 | D4Science RStudio | EOSC Node Italy | <https://eosc.it/web/eosc-it_lab/rstudio> | [support@d4science.org](mailto:support@d4science.org) |
| 17 | D4Science Workspace | EOSC DTO (D4Science) | <https://eosc-dto.d4science.org/web/eoscnodeeudto-lab/workspace> | [support@d4science.org](mailto:support@d4science.org) |

</details>

<details>
<summary>Medical and health sciences: 9 services</summary>

| # | Service | Node | Service URL | Helpdesk contact |
|---|---|---|---|---|
| 1 | BBMRI-ERIC Directory | BBMRI-ERIC | <https://directory.bbmri-eric.eu/ERIC/directory/#/catalogue> | [directory@helpdesk.bbmri-eric.eu](mailto:directory@helpdesk.bbmri-eric.eu) |
| 2 | BBMRI-ERIC Finder | BBMRI-ERIC | <https://finder-dev.bbmri-eric.eu/> | [https://dev3.bbmri-eric.eu/bbmri-helpdesk/](https://dev3.bbmri-eric.eu/bbmri-helpdesk/) (node helpdesk, NLP) |
| 3 | BBMRI-ERIC Helpdesk | BBMRI-ERIC | <https://helpdesk.bbmri-eric.eu/RT> | [info@helpdesk.bbmri-eric.eu](mailto:info@helpdesk.bbmri-eric.eu) |
| 4 | BBMRI-ERIC Locator | BBMRI-ERIC | <https://locator.bbmri-eric.eu/> | [https://dev3.bbmri-eric.eu/bbmri-helpdesk/](https://dev3.bbmri-eric.eu/bbmri-helpdesk/) (node helpdesk, NLP) |
| 5 | BBMRI-ERIC Monitoring | BBMRI-ERIC | <https://status.bbmri-eric.eu/> | [https://dev3.bbmri-eric.eu/bbmri-helpdesk/](https://dev3.bbmri-eric.eu/bbmri-helpdesk/) (node helpdesk, NLP) |
| 6 | BBMRI-ERIC Negotiator | BBMRI-ERIC | <https://negotiator.bbmri-eric.eu/> | [https://dev3.bbmri-eric.eu/bbmri-helpdesk/](https://dev3.bbmri-eric.eu/bbmri-helpdesk/) (node helpdesk, NLP) |
| 7 | Genome of Slovakia | EOSC Node Slovakia | <https://gos.cusp.uniba.sk/> | [gos@cusp.uniba.sk](mailto:gos@cusp.uniba.sk) |
| 8 | Human Organ Atlas | PaNOSC | <https://human-organ-atlas.esrf.fr/> | [helpdesk@panosc.eu](mailto:helpdesk@panosc.eu) |
| 9 | Paleontology data portal | PaNOSC | <https://paleo.esrf.fr> | [helpdesk@panosc.eu](mailto:helpdesk@panosc.eu) |

</details>

<details>
<summary>Agricultural sciences: 8 services</summary>

| # | Service | Node | Service URL | Helpdesk contact |
|---|---|---|---|---|
| 1 | D4Science Cloud Computing Platform | EOSC Node Italy | <https://eosc.it/web/eosc-it_lab/cloud-computing-platform> | [support@d4science.org](mailto:support@d4science.org) |
| 2 | D4Science Cloud Computing Platform (CCP) | EOSC DTO (D4Science) | <https://eosc-dto.d4science.org/web/eoscnodeeudto-lab/cloud-computing-platform> | [support@d4science.org](mailto:support@d4science.org) |
| 3 | D4Science Galaxy | EOSC DTO (D4Science) | <https://eosc-dto.d4science.org/web/eoscnodeeudto-lab> | [support@d4science.org](mailto:support@d4science.org) |
| 4 | D4Science JupyterLab | EOSC DTO (D4Science) | <https://eosc-dto.d4science.org/web/eoscnodeeudto-lab/jupyterlab> | [support@d4science.org](mailto:support@d4science.org) |
| 5 | D4Science JupyterLab | EOSC Node Italy | <https://eosc.it/web/eosc-it_lab/jupyterlab> | [support@d4science.org](mailto:support@d4science.org) |
| 6 | D4Science RStudio | EOSC DTO (D4Science) | <https://eosc-dto.d4science.org/web/eoscnodeeudto-lab/rstudio> | [support@d4science.org](mailto:support@d4science.org) |
| 7 | D4Science RStudio | EOSC Node Italy | <https://eosc.it/web/eosc-it_lab/rstudio> | [support@d4science.org](mailto:support@d4science.org) |
| 8 | RETROCHANGE Use Cases and Open Services | EOSC Node Slovakia | <https://eosc.sk/servicegate/retrochange/> | [helpdesk.eosc@cvtisr.sk](mailto:helpdesk.eosc@cvtisr.sk) |

</details>

<details>
<summary>Humanities: 2 services</summary>

| # | Service | Node | Service URL | Helpdesk contact |
|---|---|---|---|---|
| 1 | GoTriple | EOSC Node Scholarly Commons | <https://www.gotriple.eu/> | [scholarlycommons@openaire.eu](mailto:scholarlycommons@openaire.eu) |
| 2 | Hypotheses | EOSC Node Scholarly Commons | <https://hypotheses.org/> | [scholarlycommons@openaire.eu](mailto:scholarlycommons@openaire.eu) |

</details>

<details>
<summary>Social sciences: 2 services</summary>

| # | Service | Node | Service URL | Helpdesk contact |
|---|---|---|---|---|
| 1 | GoTriple | EOSC Node Scholarly Commons | <https://www.gotriple.eu/> | [scholarlycommons@openaire.eu](mailto:scholarlycommons@openaire.eu) |
| 2 | Hypotheses | EOSC Node Scholarly Commons | <https://hypotheses.org/> | [scholarlycommons@openaire.eu](mailto:scholarlycommons@openaire.eu) |

</details>

<details>
<summary>Other: 6 services</summary>

| # | Service | Node | Service URL | Helpdesk contact |
|---|---|---|---|---|
| 1 | cw Duplicate detection tool deployed on Eutrophication Workbench | EOSC DTO (D4Science) | <https://eosc-dto.d4science.org/web/eutrophication-workbench> | [software@pokapok.org](mailto:software@pokapok.org) |
| 2 | cw Duplicate detection tool deployed on Physics Workbench | EOSC DTO (D4Science) | <https://eosc-dto.d4science.org/web/physics-workbench> | [software@pokapok.org](mailto:software@pokapok.org) |
| 3 | FileForge in Eutrophication Workbench CCP | EOSC DTO (D4Science) | <https://eosc-dto.d4science.org/web/eutrophication-workbench> | [sismer@ifremer.fr](mailto:sismer@ifremer.fr) |
| 4 | FileForge in Physics Workbench CCP | EOSC DTO (D4Science) | <https://eosc-dto.d4science.org/web/physics-workbench> | [sismer@ifremer.fr](mailto:sismer@ifremer.fr) |
| 5 | MinMax Alerts Tool Deployed on Physics Workbench | EOSC DTO (D4Science) | <https://eosc-dto.d4science.org/web/physics-workbench> | [software@pokapok.org](mailto:software@pokapok.org) |
| 6 | Physics Workbench Lab | EOSC DTO (D4Science) | <https://eosc-dto.d4science.org/web/physics-workbench> | [support@d4science.org](mailto:support@d4science.org) |

</details>

## Services listed by each Service Catalogue

Read from each catalogue's services API in this run, sorted by name.

<details>
<summary>BBMRI-ERIC · EOSC Node BBMRI-ERIC Service Catalogue: 6 listed</summary>

| # | Service | Id | Scientific domains |
|---|---|---|---|
| 1 | [BBMRI-ERIC Directory](https://directory.bbmri-eric.eu/ERIC/directory/#/catalogue) | `bbmri-eric:serviceID:EU_Directory` | Medical and health sciences |
| 2 | [BBMRI-ERIC Finder](https://finder-dev.bbmri-eric.eu/) | `bbmri-eric:serviceID:EU_Finder` | Medical and health sciences |
| 3 | [BBMRI-ERIC Helpdesk](https://helpdesk.bbmri-eric.eu/RT) | `bbmri-eric:serviceID:EU_Helpdesk` | Medical and health sciences |
| 4 | [BBMRI-ERIC Locator](https://locator.bbmri-eric.eu/) | `bbmri-eric:serviceID:EU_Locator` | Medical and health sciences |
| 5 | [BBMRI-ERIC Monitoring](https://status.bbmri-eric.eu/) | `bbmri-eric:serviceID:EU_Monitoring` | Medical and health sciences |
| 6 | [BBMRI-ERIC Negotiator](https://negotiator.bbmri-eric.eu/) | `bbmri-eric:serviceID:EU_Negotiator` | Medical and health sciences |

</details>

<details>
<summary>EOSC Finland · EOSC-FI Service Catalogue: 8 listed</summary>

| # | Service | Id | Scientific domains |
|---|---|---|---|
| 1 | [AquaINFRA Data Discovery and Access Service](https://www.geoportti.fi/aquainfra) | `urn:nbn:fi:csc-202606000320003` | Generic |
| 2 | [Fairdata Services](https://www.fairdata.fi) | `urn:nbn:fi:csc-202411000283708` | Generic |
| 3 | [File format validation service](https://validation.digitalpreservation.fi/) | `urn:nbn:fi:csc-202602000317128` | Generic |
| 4 | [Finto - Finnish Ontology and Vocabulary Service](https://finto.fi/en) | `urn:nbn:fi:csc-202603000318377` | Generic |
| 5 | [NOMAD Central Platform](https://about.nomad-lab.eu/) | `doi.org/10.17616/R32K89` | Generic |
| 6 | [Paituli](https://paituli.csc.fi) | `urn:nbn:fi:csc-202402000273195` | Generic |
| 7 | [Research.fi](https://research.fi/en/) | `urn:nbn:fi:csc-202510000316004` | Generic |
| 8 | [The Language Bank of Finland](https://www.kielipankki.fi/language-bank/) | `urn:nbn:fi:csc-202510000315997` | Generic |

</details>

<details>
<summary>EOSC DTO (D4Science) · European DTO Service Catalogue: 34 listed</summary>

- The server ignored the from parameter; the listing relied on quantity

| # | Service | Id | Scientific domains |
|---|---|---|---|
| 1 | [Beacon - Argo](https://beacon-argo.d4science.org/swagger/) | `EOSC-Node-DTO:beacon_-_argo` | Engineering and technology |
| 2 | [Beacon - CMEMS BGC](https://beacon-bgc.d4science.org/swagger/) | `EOSC-Node-DTO:beacon_-_cmems_bgc` | Engineering and technology |
| 3 | [Beacon - CORA-PR (Profiles only)](https://beacon-cora-pr.d4science.org/swagger/) | `EOSC-Node-DTO:beacon_cora-pr` | Engineering and technology |
| 4 | [Beacon - CORA-TS (Timeseries only)](https://beacon-cora-ts.d4science.org/swagger/) | `EOSC-Node-DTO:beacon_cora-ts` | Engineering and technology |
| 5 | [Beacon - EMODnet Chemistry](https://beacon-emodnet-chemistry.d4science.org/swagger/) | `EOSC-Node-DTO:beacon_-_emodnet_chemistry` | Engineering and technology |
| 6 | [Beacon - Merged Eutrophicaton](https://beacon-wb2-eutrophication.d4science.org/swagger/) | `EOSC-Node-DTO:beacon_-_merged_eutrophicaton` | Engineering and technology |
| 7 | [Beacon - Merged Temperature and Salinity](https://beacon-wb1-ts.d4science.org/swagger/) | `EOSC-Node-DTO:beacon_-_merged_t_s` | Engineering and technology |
| 8 | [Beacon - SeaDataNet CDI](https://beacon-seadatanet.d4science.org/swagger/) | `EOSC-Node-DTO:beacon_-_seadatanet_cdi` | Engineering and technology |
| 9 | [Beacon - World Ocean Database](https://beacon-wod.d4science.org/swagger/) | `EOSC-Node-DTO:beacon_-_world_ocean_database` | Engineering and technology |
| 10 | [Carbon Data notebooks](https://eosc-dto.d4science.org/web/marineenvironmentalindicators) | `EOSC-Node-DTO:carbon_data_notebooks` | Natural sciences |
| 11 | [Carbon-Plankton Dynamics VLab](https://eosc-dto.d4science.org/web/carbonplanktondynamics) | `EOSC-Node-DTO:carbon-plankton_dynamics_vlab` | Natural sciences |
| 12 | [Coastal Currents from Observations VLab](https://eosc-dto.d4science.org/web/coastalcurrentsfromobservations) | `EOSC-Node-DTO:coastal_currents_from_observations_vlab` | Natural sciences |
| 13 | [cw Duplicate detection tool deployed on Eutrophication Workbench](https://eosc-dto.d4science.org/web/eutrophication-workbench) | `EOSC-Node-DTO:cw_duplicates_tool` | Other |
| 14 | [cw Duplicate detection tool deployed on Physics Workbench](https://eosc-dto.d4science.org/web/physics-workbench) | `EOSC-Node-DTO:cw_duplicate_detection_tool_deployed_on_physical_workbench` | Other |
| 15 | [D4Science Cloud Computing Platform (CCP)](https://eosc-dto.d4science.org/web/eoscnodeeudto-lab/cloud-computing-platform) | `EOSC-Node-DTO:d4science_cloud_computing_platform_ccp_` | Agricultural sciences, Engineering and technology, Natural sciences |
| 16 | [D4Science Galaxy](https://eosc-dto.d4science.org/web/eoscnodeeudto-lab) | `EOSC-Node-DTO:d4science_galaxy` | Agricultural sciences, Engineering and technology, Natural sciences |
| 17 | [D4Science JupyterLab](https://eosc-dto.d4science.org/web/eoscnodeeudto-lab/jupyterlab) | `EOSC-Node-DTO:d4science_jupyterlab` | Agricultural sciences, Engineering and technology, Natural sciences |
| 18 | [D4Science RStudio](https://eosc-dto.d4science.org/web/eoscnodeeudto-lab/rstudio) | `EOSC-Node-DTO:d4science_rstudio` | Natural sciences, Agricultural sciences, Engineering and technology |
| 19 | [D4Science Workspace](https://eosc-dto.d4science.org/web/eoscnodeeudto-lab/workspace) | `EOSC-Node-DTO:workspace` | Engineering and technology |
| 20 | [Ecosystem Workbench Vlab](https://eosc-dto.d4science.org/web/ecosystem-workbench) | `EOSC-Node-DTO:ecosystem_workbench_vlab_description` | Natural sciences |
| 21 | [Eutrophication Workbench VLab](https://eosc-dto.d4science.org/web/eutrophication-workbench) | `EOSC-Node-DTO:eutrophication_workbench_vlab` | Natural sciences |
| 22 | [FileForge in Eutrophication Workbench CCP](https://eosc-dto.d4science.org/web/eutrophication-workbench) | `EOSC-Node-DTO:fileforge_in_eutrophication_workbench_ccp` | Other |
| 23 | [FileForge in Physics Workbench CCP](https://eosc-dto.d4science.org/web/physics-workbench) | `EOSC-Node-DTO:fileforge_on_physics_workbench_ccp` | Other |
| 24 | [Global Fisheries Atlas VLab](https://eosc-dto.d4science.org/web/globalfisheriesatlas) | `EOSC-Node-DTO:global_fisheries_atlas_vlab` | Natural sciences |
| 25 | [Integration of Coastal Oceans Observations along Europe VLab](https://eosc-dto.d4science.org/web/icooe) | `EOSC-Node-DTO:integration_of_coastal_oceans_observations_along_europe_vlab` | Natural sciences |
| 26 | [Marine Environmental Indicators (MEI) VLab](https://eosc-dto.d4science.org/web/marineenvironmentalindicators) | `EOSC-Node-DTO:marine_environmental_indicators_mei_vlab` | Natural sciences |
| 27 | [MEI Generator](https://eosc-dto.d4science.org/web/marineenvironmentalindicators) | `EOSC-Node-DTO:mei_generator` | Natural sciences |
| 28 | [MinMax Alerts Tool Deployed on Physics Workbench](https://eosc-dto.d4science.org/web/physics-workbench) | `EOSC-Node-DTO:minmax_alerts_tool_deployed_on_physical_workbench` | Other |
| 29 | [OceanPatterns notebooks](https://eosc-dto.d4science.org/web/marineenvironmentalindicators/) | `EOSC-Node-DTO:oceanpatterns` | Natural sciences |
| 30 | [OceanRegimes notebooks](https://eosc-dto.d4science.org/web/marineenvironmentalindicators/) | `EOSC-Node-DTO:oceanregimes_notebooks` | Natural sciences |
| 31 | [Physics Workbench Lab](https://eosc-dto.d4science.org/web/physics-workbench) | `EOSC-Node-DTO:physics_workbench_lab` | Other |
| 32 | [Storm Severity Index (SSI) notebook](https://eosc-dto.d4science.org/web/marineenvironmentalindicators) | `EOSC-Node-DTO:storm_severity_index_ssi_notebook_` | Natural sciences |
| 33 | [webODV in Eutrophication-Workbench](https://eosc-dto.d4science.org/web/eutrophication-workbench) | `EOSC-Node-DTO:webodv_in_eutrophication-workbench` | Natural sciences |
| 34 | [webODV in Physics-Workbench](https://eosc-dto.d4science.org/web/physics-workbench/) | `EOSC-Node-DTO:webodv_in_physics-workbench` | Natural sciences |

</details>

<details>
<summary>EOSC Node Slovakia · EOSC Slovakia - Service Catalogue: 3 listed</summary>

| # | Service | Id | Scientific domains |
|---|---|---|---|
| 1 | [Genome of Slovakia](https://gos.cusp.uniba.sk/) | `urn:uuid:d06a5b18-9860-475c-9579-ce3c3eb68de9` | Medical and health sciences, Natural sciences |
| 2 | [RETROCHANGE Use Cases and Open Services](https://eosc.sk/servicegate/retrochange/) | `urn:uuid:abe193c2-2f86-4fe6-bc08-d6305bfe0f90` | Agricultural sciences, Natural sciences |
| 3 | [SK CRIS - Information system for science and research](https://www.skcris.sk/en) | `urn:uuid:a027264f-8525-4130-9f45-e0729fbaf89f` | Generic |

</details>

<details>
<summary>Data Terra · Data Terra EOSC Node Service Catalogue: 21 listed</summary>

| # | Service | Id | Scientific domains |
|---|---|---|---|
| 1 | [AAI & SSO Earth-Data](https://sso.earth-data.fr) | `d14b71d1-c2c6-4115-ba94-1259cc71d828` | Generic |
| 2 | [ACMCC Network Visualisation Tool](https://dataviz.icare.univ-lille.fr/acsm_dataviz) | `f990057f-d665-4611-ba68-f715229a8b19` | Natural sciences |
| 3 | [ACTRIS-FR Lidar Panel](https://dataviz.icare.univ-lille.fr/lidar_panel/) | `4f41b6e4-c4c2-45f3-9652-65bd509e4678` | Natural sciences |
| 4 | [AERIS/ICARE Co-location and extraction tool](https://dataviz.icare.univ-lille.fr/colocation/) | `8b3bb343-b5e2-4555-92ea-0b04c23d3328` | Natural sciences |
| 5 | [AERIS/ICARE Stations Hub](https://dataviz.icare.univ-lille.fr/stations-hub) | `596ee687-3464-4d72-b4a6-f46a523b42ba` | Natural sciences |
| 6 | [Catalogue AERIS](https://www.aeris-data.fr/catalogue/) | `1e7dbaad-0ba2-4305-9edc-f73b89f7624e` | Natural sciences |
| 7 | [Catalogue THEIA](https://catalogue.theia.data-terra.org/) | `f2bbdb9c-59ea-441a-a90f-0dc03b2c546b` | Natural sciences |
| 8 | [DAALIA](https://ap.icare.univ-lille.fr/daalia/) | `406c61a9-99d8-493b-9b45-59c0c02617b7` | Natural sciences |
| 9 | [Digital Surface Models from Optical stereoscopic very-high resolution imagery](https://en.poleterresolide.fr/on-demand-processing/#/mns) | `9d8f7fcc-1244-441e-ac75-b0684f923762` | Natural sciences |
| 10 | [Emissions of atmospheric Compounds and Compilation of Ancillary Data](https://eccad.sedoo.fr/#/catalogue) | `7d8d4912-270d-4902-89ce-1aea90ad3d6d` | Natural sciences |
| 11 | [Galaxy Ecology](https://ecology.usegalaxy.eu/) | `058f8a6a-fd57-42d4-b0fc-7c8296af5153` | Natural sciences |
| 12 | [Galaxy for Earth System Sciences](https://earth-system.usegalaxy.eu/) | `baf92fec-79b2-42d6-be4f-3a524bc074f1` | Natural sciences |
| 13 | [GEODES](https://geodes-portal.cnes.fr) | `f262cf89-ea79-408c-8ced-cfa63f85c4de` | Generic, Natural sciences |
| 14 | [Geodesy Plotter](https://www.poleterresolide.fr/geodesy-plotter) | `0f38021c-32c7-446c-abfb-5c090f21affb` | Natural sciences |
| 15 | [IAGOS Footprint Viewer](http://iagos.aeris-data.fr/atmo-access-iagos-footprints-service-user-guide/) | `6edfc640-70e4-4937-a6a6-b9f2958a8653` | Natural sciences |
| 16 | [ODATIS Data Catalogue](https://www.odatis-ocean.fr/en/data-and-services/data-access/direct-access-to-the-data-catalogue#/search?from=1&to=30) | `319e4e87-4346-4d35-9e85-692caa78ffbe` | Natural sciences |
| 17 | [ODATIS Resource Catalog](https://www.odatis-ocean.fr/en/donnees-et-services/acces-aux-donnees/catalogue-de-ressources#/search?from=1&to=30) | `53356f1e-ddc5-4a43-ae98-fb23cf6479ca` | Natural sciences |
| 18 | [SEANOE Images: Open Repository of Marine Science Images and Videos](https://images.seanoe.org/) | `c7547ed9-2844-4dc1-9412-3924072fa5a1` | Natural sciences |
| 19 | [SEANOE: Sea scientific open data publication](https://www.seanoe.org/) | `bd1d748f-4f23-4fb2-9db7-9f0ba2a1e1db` | Natural sciences |
| 20 | [Volcano Space Observatory](https://vso.icare.univ-lille.fr/) | `bd3d9830-0688-4fe2-9581-61e885e82307` | Natural sciences |
| 21 | [VolcPlume Portal](https://volcplume.aeris-data.fr) | `e157f34b-bbf8-4780-adcd-f61ecb392035` | Natural sciences |

</details>

<details>
<summary>EUDAT · EUDAT Node Service Catalogue: 7 listed</summary>

| # | Service | Id | Scientific domains |
|---|---|---|---|
| 1 | [B2ACCESS](https://b2access.eudat.eu/) | `eudat-node:servicebundle:d0fabec6d4584f07b649eec9281510c9` | Generic |
| 2 | [B2DROP](https://b2drop.eudat.eu/) | `eudat-node:servicebundle:968d4bb002fb48579bbb6467b4fc9c41` | Generic |
| 3 | [B2FIND](https://b2find.eudat.eu/) | `eudat-node:servicebundle:57fc725ac1e74985a655172764edb39d` | Generic |
| 4 | [B2HANDLE](https://www.eudat.eu/service-catalogue/b2handle) | `eudat-node:servicebundle:9477e075eb1848eea6b070d6b36c87a7` | Generic |
| 5 | [B2SAFE](https://eudat.eu/service-catalogue/b2safe) | `eudat-node:servicebundle:bf22878f11b444efb9b30e64f18bccf1` | Generic |
| 6 | [B2SHARE](https://b2share.eudat.eu/) | `eudat-node:servicebundle:64a2e17802384b46857af14829a41f76` | Generic |
| 7 | [DataCite](https://eudat.eu/service-catalogue/datacite) | `eudat-node:servicebundle:12c9bfa73ef74b738b3bbe31260caf5d` | Generic |

</details>

<details>
<summary>GÉANT · GEANT Service Catalogue: 4 listed</summary>

| # | Service | Id | Scientific domains |
|---|---|---|---|
| 1 | [eduVPN](https://www.eduvpn.org/) | `geantnode:service:3` | Generic |
| 2 | [GÉANT Data Transfer Node (DTN) Testing Facility](https://network.geant.org/dtn/) | `geantnode:service:1` | Generic |
| 3 | [GÉANT security training](https://security.geant.org/training/) | `geantnode:service:4` | Generic |
| 4 | [perfSONAR](https://network.geant.org/perfsonar/) | `geantnode:service:2` | Generic |

</details>

<details>
<summary>EGI · EGI Service Catalogue: 16 listed</summary>

| # | Service | Id | Scientific domains |
|---|---|---|---|
| 1 | [Check-in](https://www.egi.eu/service/check-in/) | `egi-node:external:check-in` | Generic |
| 2 | [Cloud Compute](https://www.egi.eu/service/cloud-compute/) | `egi-node:external:cloud-compute` | Generic |
| 3 | [Cloud Container Compute](https://www.egi.eu/service/cloud-container-compute/) | `egi-node:external:cloud-container-compute` | Generic |
| 4 | [Data Transfer](https://www.egi.eu/service/data-transfer/) | `egi-node:external:data-transfer` | Generic |
| 5 | [DataHub](https://www.egi.eu/service/datahub/) | `egi-node:external:datahub` | Generic |
| 6 | [FitSM Training](https://www.egi.eu/service/fitsm-training/) | `egi-node:external:fitsm-training` | Generic |
| 7 | [High-Throughput Compute](https://www.egi.eu/service/high-throughput-compute/) | `egi-node:external:high-throughput-compute` | Generic |
| 8 | [Infrastructure Manager](https://www.egi.eu/service/infrastructure-manager/) | `egi-node:external:infrastructure-manager` | Generic |
| 9 | [ISO 27001 Training](https://www.egi.eu/service/iso-27001-training/) | `egi-node:external:iso-27001-training` | Generic |
| 10 | [Notebooks](https://www.egi.eu/service/notebooks/) | `egi-node:external:notebooks` | Generic |
| 11 | [Online Storage](https://www.egi.eu/service/online-storage/) | `egi-node:external:online-storage` | Generic |
| 12 | [Replay](https://www.egi.eu/service/replay) | `egi-node:external:replay` | Generic |
| 13 | [Secret Store](https://www.egi.eu/service/secrets-store/) | `egi-node:external:secret-store` | Generic |
| 14 | [Software Distribution](https://www.egi.eu/service/software-distribution/) | `egi-node:external:software-distribution` | Generic |
| 15 | [Training Infrastructure](https://www.egi.eu/service/training-infrastructure/) | `egi-node:external:training-infrastructure` | Generic |
| 16 | [Workload Manager](https://www.egi.eu/service/workload-manager/) | `egi-node:external:workload-manager` | Generic |

</details>

<details>
<summary>EOSC Node Italy · EOSC Node \| Italy Service Catalogue: 6 listed</summary>

| # | Service | Id | Scientific domains |
|---|---|---|---|
| 1 | [D4Science Cloud Computing Platform](https://eosc.it/web/eosc-it_lab/cloud-computing-platform) | `EOSC-IT_Node:cloud_computing_platform` | Natural sciences, Engineering and technology, Agricultural sciences, Generic |
| 2 | [D4Science JupyterLab](https://eosc.it/web/eosc-it_lab/jupyterlab) | `EOSC-IT_Node:d4science_jupyterlab` | Natural sciences, Engineering and technology, Agricultural sciences |
| 3 | [D4Science RStudio](https://eosc.it/web/eosc-it_lab/rstudio) | `EOSC-IT_Node:d4science_rstudio` | Engineering and technology, Agricultural sciences, Natural sciences |
| 4 | [D4Science Workspace](https://eosc.it/web/eosc-it_lab/workspace) | `EOSC-IT_Node:d4science_file_sync_share` | Generic |
| 5 | [IRIS AperTO](https://iris.unito.it/) | `EOSC-IT_Node:iris_aperto` | Generic |
| 6 | [IRIS CNR](https://iris.cnr.it/) | `EOSC-IT_Node:iris_cnr` | Generic |

</details>

<details>
<summary>PaNOSC · PaNOSC Service Catalogue: 19 listed</summary>

| # | Service | Id | Scientific domains |
|---|---|---|---|
| 1 | [ALBA synchrotron Data Portal](https://data.cells.es/) | `panosc-node:services:alba-synchrotron-data-portal` | Natural sciences |
| 2 | [DAPHNE Public Data Portal](https://public-data.desy.de/) | `panosc-node:services:daphne-public-data-portal` | Natural sciences |
| 3 | [DESY Public Data Repository](https://public-doi.desy.de/) | `panosc-node:services:desy-public-data-repository` | Natural sciences |
| 4 | [ESRF data repository](https://data.esrf.fr) | `panosc-node:services:esrf-data-repository` | Natural sciences |
| 5 | [ESRF VISA Service](https://visa.esrf.fr) | `panosc-node:services:esrf-visa-service` | Natural sciences |
| 6 | [Human Organ Atlas](https://human-organ-atlas.esrf.fr/) | `panosc-node:services:human-organ-atlas` | Natural sciences, Medical and health sciences |
| 7 | [HZDR Data Repository RODARE](https://rodare.hzdr.de) | `panosc-node:services:hzdr-data-repository-rodare` | Natural sciences |
| 8 | [HZDR Metadata Catalogue SciCat](https://scicat.hzdr.de) | `panosc-node:services:hzdr-metadata-catalogue-scicat` | Natural sciences |
| 9 | [Materials Cloud Archive](https://archive.materialscloud.org/) | `panosc-node:services:materials-cloud-archive` | Natural sciences |
| 10 | [MAX IV Metadata Catalogue SciCat](https://scicat.maxiv.lu.se) | `panosc-node:services:max-iv-metadata-catalogue-scicat` | Natural sciences |
| 11 | [MAX IV Open Data Repository](https://doi.maxiv.lu.se) | `panosc-node:services:max-iv-open-data-repository` | Natural sciences |
| 12 | [Paleontology data portal](https://paleo.esrf.fr) | `panosc-node:services:paleontology-data-portal` | Natural sciences, Medical and health sciences |
| 13 | [PaN-Finder](https://pan-finder.panosc.ess.eu) | `panosc-node:services:pan-finder` | Natural sciences |
| 14 | [PaN-Space](https://pan-space.hzdr.de) | `panosc-node:services:pan-space` | Natural sciences |
| 15 | [PaN-Training](https://pan-training.eu) | `panosc-node:services:pan-training` | Natural sciences |
| 16 | [PaNOSC Data Portal](https://data.panosc.eu) | `panosc-node:services:panosc-data-portal` | Natural sciences |
| 17 | [PETRA III Public Data Repository](https://doi.desy.de/) | `panosc-node:services:petra-iii-public-data-repository` | Natural sciences |
| 18 | [PSI Data Portal](https://doi.psi.ch) | `panosc-node:services:psi-data-portal` | Natural sciences |
| 19 | [TeSSHub4EOSC](https://tesshub4eosc.hzdr.de/) | `panosc-node:services:tesshub4eosc` | Natural sciences |

</details>

<details>
<summary>EOSC Node Scholarly Commons · EOSC Node \| Scholarly Commons Service Catalogue: 10 listed</summary>

| # | Service | Id | Scientific domains |
|---|---|---|---|
| 1 | [Argos](https://argos.openaire.eu/portal/) | `openaire.argos` | Generic |
| 2 | [GoTriple](https://www.gotriple.eu/) | `operas.gotriple` | Social sciences, Humanities |
| 3 | [Hypotheses](https://hypotheses.org/) | `operas.hypotheses` | Social sciences, Humanities |
| 4 | [OpenAIRE CONNECT](https://connect.openaire.eu/) | `openaire.connect` | Generic |
| 5 | [OpenAIRE Graph](https://graph.openaire.eu) | `openaire.graph` | Generic |
| 6 | [OpenAIRE MONITOR](https://monitor.openaire.eu/) | `openaire.monitor` | Generic |
| 7 | [OpenAIRE PROVIDE](https://provide.openaire.eu) | `openaire.provide` | Generic |
| 8 | [OpenAIRE ScholeXplorer](https://scholexplorer.openaire.eu) | `openaire.scholexplorer` | Generic |
| 9 | [OpenAIRE UsageCounts](https://usagecounts.openaire.eu/) | `openaire.usagecounts` | Generic |
| 10 | [OpenPlato](https://openplato.eu/) | `openaire.openplato` | Generic |

</details>

<details>
<summary>Life Sciences Connect · EOSC Node \| Life Sciences Connect Service Catalogue: 1 listed</summary>

| # | Service | Id | Scientific domains |
|---|---|---|---|
| 1 | [Galaxy Europe](https://catalogue.eosc-lifesciences-connect.eu/platform/galaxy-europe) | `eosc-life-sciences-connect:servicebundle:16412` | Generic |

</details>


## Research products: unique data providers

**110 unique data providers** from **10 contributing nodes** (13 Research Product Catalogues): the sources the
catalogues get their records from, a repository or, for an aggregator, a
harvesting source that may gather several repositories. A data provider
found by more than one catalogue is counted once (112 found in all).
They hold their records in **82 hosting repositories**, named by
the records' repository identifier and merged by identifier or homepage
across catalogues (72 with a registry identifier).

- B2FIND: 444,955 of 1,477,977 records (30%) name no repository identifier; their hosting repositories are not counted.

| Node | Research Product Catalogues | Unique data providers | Hosting repositories |
|---|---|---|---|
| EUDAT | B2FIND | 95 | 67 |
| Data Terra | Data Terra research products | 4 | 4 |
| EOSC Node Czechia | National Metadata Directory | 3 | 3 |
| EOSC Node Poland | Most Wiedzy Open Research Data Catalog, RepOD Repository for Open Data, ROHub | 3 | 3 |
| EOSC Node Italy | CNR IRIS, IRIS AperTO (Università di Torino) | 2 | 2 |
| BBMRI-ERIC | EOSC Node BBMRI-ERIC Data Set Catalogue | 1 | 1 |
| CERN | CERN Open Data Portal | 1 | 1 |
| EOSC DTO (D4Science) | EOSC Node \| EU DTO Zenodo Community | 1 | 1 |
| EOSC Node Latvia | DataverseLV Dataverse OAI Archive | 1 | 1 |
| PaNOSC | RODARE (Rossendorf Data Repository) | 1 | 1 |
| **All 10 nodes** | 13 | **110** | **82** |

## Data providers of each Research Product Catalogue

Found in this run by the method set in `catalogues.yaml` (`repositories`):
the catalogue itself, the OAI-PMH provenance or source label of its
records, or the aggregator's data providers. Sorted by number of records.
Records: read from the records (provenance), the aggregator's count (data
providers), or, for a catalogue that is one repository, the total its
ListIdentifiers answer reports (reported) or the identifiers listed (counted).

<details>
<summary>BBMRI-ERIC · EOSC Node BBMRI-ERIC Data Set Catalogue: 1 data provider, 1 hosting repository (self)</summary>

| # | Data provider | Homepage URL | OAI-PMH or source URL | Records | How found |
|---|---|---|---|---|---|
| 1 | BBMRI-ERIC EOSC Node Research Product Catalogue | <https://eosc-catalogue.bbmri-eric.eu/> | `https://eosc-catalogue.bbmri-eric.eu/oai` | 1 (counted) | the catalogue itself |

</details>

<details>
<summary>CERN · CERN Open Data Portal: 1 data provider, 1 hosting repository (self)</summary>

| # | Data provider | Homepage URL | OAI-PMH or source URL | Records | How found |
|---|---|---|---|---|---|
| 1 | CERN Open Data Portal | <https://opendata.cern/> | `https://opendata.cern/oai2d` | 74,646 (reported) | the catalogue itself |

</details>

<details>
<summary>EOSC Node Italy · CNR IRIS: 1 data provider, 1 hosting repository (self)</summary>

| # | Data provider | Homepage URL | OAI-PMH or source URL | Records | How found |
|---|---|---|---|---|---|
| 1 | IRIS - CNR - prod | <https://iris.cnr.it/> | `https://iris.cnr.it/oai/openaire4` | 463,006 (reported) | the catalogue itself |

</details>

<details>
<summary>EOSC Node Italy · IRIS AperTO (Università di Torino): 1 data provider, 1 hosting repository (self)</summary>

| # | Data provider | Homepage URL | OAI-PMH or source URL | Records | How found |
|---|---|---|---|---|---|
| 1 | IRIS - UNITO - prod | <https://iris.unito.it/> | `https://iris.unito.it/oai/openaire4` | 291,474 (reported) | the catalogue itself |

</details>

<details>
<summary>Data Terra · Data Terra research products: 4 data providers, 4 hosting repositories (provenance)</summary>

| # | Data provider | Homepage URL | OAI-PMH or source URL | Records | How found |
|---|---|---|---|---|---|
| 1 | MTEP | <https://terra-vocabulary.org/> | `https://terra-vocabulary.org/api/prez/sparql` | 146 | source label of the records, OAI-PMH provenance |
| 2 | NFDI4Earth | <https://onestop4all.nfdi4earth.de/> | `https://resources.earth-data.eu/oai` | 134 | source label of the records |
| 3 | HAL | <https://hal.science/> | `https://api.archives-ouvertes.fr/search/` | 86 | source label of the records, OAI-PMH provenance |
| 4 | Data Terra Service Database | <https://services.earth-data.eu/> | `https://resources.earth-data.eu/oai` | 21 | source label of the records |

Hosting repositories: 4, by the repository identifier of the records.

| # | Hosting repository | Repository URL | Registry identifier | Records | Data provider |
|---|---|---|---|---|---|
| 1 | MTEP | <https://terra-vocabulary.org/> |  | 146 |  |
| 2 | NFDI4Earth | <https://onestop4all.nfdi4earth.de/> |  | 134 |  |
| 3 | HAL | <https://hal.science/> |  | 86 |  |
| 4 | Data Terra Service Database | <https://services.earth-data.eu/> |  | 21 |  |

</details>

<details>
<summary>PaNOSC · RODARE (Rossendorf Data Repository): 1 data provider, 1 hosting repository (self)</summary>

| # | Data provider | Homepage URL | OAI-PMH or source URL | Records | How found |
|---|---|---|---|---|---|
| 1 | RODARE | <https://rodare.hzdr.de/> | `https://rodare.hzdr.de/oai2d` | 1,611 (reported) | the catalogue itself |

</details>

<details>
<summary>EUDAT · B2FIND: 95 data providers, 67 hosting repositories (ckan-organizations)</summary>

- 1 data provider(s) without records left out.

| # | Data provider | Homepage URL | OAI-PMH or source URL | Records | How found |
|---|---|---|---|---|---|
| 1 | PANGAEA | <https://www.pangaea.de/> |  | 448,166 | data provider |
| 2 | DANS Data Station Archaeology | <https://dans.knaw.nl/en/archaeology/> |  | 267,138 | data provider |
| 3 | Askeladden | <https://www.kulturminnesok.no/> |  | 234,955 | data provider |
| 4 | SLKS | <https://slks.dk/> |  | 127,409 | data provider |
| 5 | TextGrid | <https://textgrid.de/en/> |  | 110,481 | data provider |
| 6 | Blue-Cloud | <https://blue-cloud.org/data-infrastructures> |  | 47,536 | data provider |
| 7 | da\|ra | <https://www.da-ra.de/search> |  | 41,729 | data provider |
| 8 | CESSDA | <https://www.cessda.eu/> |  | 36,815 | data provider |
| 9 | IVOA | <https://ivoa.net/> |  | 32,040 | data provider |
| 10 | DANS Data Station Social Sciences and Humanities | <https://dans.knaw.nl/en/social-sciences-and-humanities/> |  | 15,494 | data provider |
| 11 | ISIS Neutron and Muon Source | <https://www.isis.stfc.ac.uk/Pages/home.aspx> |  | 11,416 | data provider |
| 12 | DataverseNL | <https://dataverse.nl/> |  | 10,109 | data provider |
| 13 | LIFE+Respira | <https://www.liferespira.eu/> |  | 9,130 | data provider |
| 14 | RADAR | <https://www.radar-service.eu/radar/de/home> |  | 8,342 | data provider |
| 15 | ESRF | <https://www.esrf.fr> |  | 7,755 | data provider |
| 16 | UHH-RDR | <https://b2find.eudat.eu/organization/uhh> |  | 5,705 | data provider (no link given; its page on the aggregator) |
| 17 | CLARIN | <https://www.clarin.eu/> |  | 5,332 | data provider |
| 18 | DARIAH-DE | <https://repository.de.dariah.eu/search/?lang=en> |  | 4,531 | data provider |
| 19 | CORA.RDR | <https://dataverse.csuc.cat/> |  | 4,330 | data provider |
| 20 | INRAE | <https://www.inrae.fr/en> |  | 4,221 | data provider |
| 21 | ILL | <https://www.ill.eu/> |  | 4,123 | data provider |
| 22 | DaRUS | <https://b2find.eudat.eu/organization/darus> |  | 4,028 | data provider (no link given; its page on the aggregator) |
| 23 | Sextant | <https://sextant.ifremer.fr/> |  | 3,488 | data provider |
| 24 | WDCC | <https://www.wdc-climate.de/ui/> |  | 2,222 | data provider |
| 25 | DataverseNO | <https://dataverse.no/> |  | 2,125 | data provider |
| 26 | EDMOND | <https://edmond.mpg.de/> |  | 2,110 | data provider |
| 27 | DANS Data Station Life Sciences | <https://dans.knaw.nl/en/life-sciences/> |  | 2,006 | data provider |
| 28 | SEANOE | <https://www.seanoe.org/> |  | 1,720 | data provider |
| 29 | DANS Data Station Physical and Technical Sciences | <https://dans.knaw.nl/en/physical-and-technical-sciences/> |  | 1,695 | data provider |
| 30 | SURF Data Repository | <https://repository.surfsara.nl/> |  | 1,544 | data provider |
| 31 | LTER | <https://b2find.eudat.eu/organization/lter> |  | 1,543 | data provider (no link given; its page on the aggregator) |
| 32 | Materials Cloud | <https://www.materialscloud.org/home> |  | 1,536 | data provider |
| 33 | RODARE | <https://rodare.hzdr.de/> |  | 1,523 | data provider |
| 34 | UCL | <https://www.ucl.ac.uk/> |  | 1,479 | data provider |
| 35 | heiDATA | <https://heidata.uni-heidelberg.de/> |  | 1,409 | data provider |
| 36 | DEIMS | <https://deims.org/> |  | 1,378 | data provider |
| 37 | EUDAT | <https://www.eudat.eu/eudat-cdi> |  | 1,363 | data provider |
| 38 | TUdatalib | <https://tudatalib.ulb.tu-darmstadt.de/> |  | 1,332 | data provider |
| 39 | ICOS | <https://www.icos-cp.eu/> |  | 952 | data provider |
| 40 | EnviDat | <https://www.envidat.ch> |  | 885 | data provider |
| 41 | TU Wien | <https://researchdata.tuwien.ac.at/> |  | 854 | data provider |
| 42 | GFZ Data Services | <https://bib.telegrafenberg.de/dataservices> |  | 744 | data provider |
| 43 | NIRD | <https://archive.norstore.no/> |  | 677 | data provider |
| 44 | ESS | <https://europeanspallationsource.se/about/> |  | 457 | data provider |
| 45 | DataDOI | <https://datadoi.ee/> |  | 440 | data provider |
| 46 | LAGO | <http://lagoproject.net/> |  | 428 | data provider |
| 47 | SDDB - Scientific Drilling Database | <http://www.scientificdrilling.org> |  | 356 | data provider |
| 48 | FMI | <https://en.ilmatieteenlaitos.fi/> |  | 208 | data provider |
| 49 | IST | <https://ist.ac.at/home> |  | 205 | data provider |
| 50 | PSI | <https://www.psi.ch/en> |  | 200 | data provider |
| 51 | HZB | <https://www.helmholtz-berlin.de/index_en.html> |  | 181 | data provider |
| 52 | FID GEO | <https://www.fidgeo.de/en/> |  | 175 | data provider |
| 53 | GEOFON | <https://geofon.gfz-potsdam.de/> |  | 154 | data provider |
| 54 | TERENO | <http://teodoor.icg.kfa-juelich.de/> |  | 135 | data provider |
| 55 | Acta Chimica Slovenica | <https://acta.chem-soc.si/> |  | 132 | data provider |
| 56 | MIDAS | <https://midas.lt/public-app.html#/midas?lang=en> |  | 127 | data provider |
| 57 | InGRID | <https://www.ingridportal.eu/en> |  | 126 | data provider |
| 58 | Université de Lille | <https://b2find.eudat.eu/organization/ulille> |  | 113 | data provider (no link given; its page on the aggregator) |
| 59 | DATICE | <https://ssri.is/> |  | 90 | data provider |
| 60 | ISG - International Service for the Geoid | <http://www.isgeoid.polimi.it/> |  | 88 | data provider |
| 61 | CRC 1211 Database | <https://www.crc1211db.uni-koeln.de/> |  | 84 | data provider |
| 62 | PIK - Potsdam Institute for Climate Impact Research | <https://www.pik-potsdam.de/en> |  | 71 | data provider |
| 63 | OpenEBench | <https://openebench.bsc.es> |  | 62 | data provider |
| 64 | HPC-Europa3 | <http://www.hpc-europa.eu/> |  | 55 | data provider |
| 65 | Data Repository Grenoble Alpes | <https://entrepot.recherche.data.gouv.fr/dataverse/univ-grenoble-alpes> |  | 54 | data provider |
| 66 | AquaINFRA | <https://aquainfra.eu/> |  | 51 | data provider |
| 67 | ICGEM - International Centre for Global Earth Models | <http://icgem.gfz-potsdam.de/home> |  | 47 | data provider |
| 68 | Data Univ. Gustave Eiffel | <https://entrepot.recherche.data.gouv.fr/dataverse/univ-gustave-eiffel> |  | 44 | data provider |
| 69 | GIPP - Geophysical Instrument Pool Potsdam  | <https://www.gfz-potsdam.de/en/section/geophysical-imaging/infrastructure/geophysical-instrument-pool-potsdam-gipp> |  | 41 | data provider |
| 70 | RDA | <https://www.rd-alliance.org/> |  | 39 | data provider |
| 71 | Université de Strasbourg | <https://b2find.eudat.eu/organization/unistra> |  | 35 | data provider (no link given; its page on the aggregator) |
| 72 | Inria | <https://entrepot.recherche.data.gouv.fr/dataverse/inria> |  | 33 | data provider |
| 73 | TOAR | <http://www.igacproject.org/activities/TOAR> |  | 33 | data provider |
| 74 | WSM - World Stress Map | <http://www.world-stress-map.org/> |  | 30 | data provider |
| 75 | Université de Lorraine | <https://dorel.univ-lorraine.fr/dataverse/univ-lorraine> |  | 28 | data provider |
| 76 | FID move | <https://data.fid-move.de/en/> |  | 27 | data provider |
| 77 | Sorbonne Université | <https://entrepot.recherche.data.gouv.fr/dataverse/sorbonne-univ> |  | 27 | data provider |
| 78 | IGETS - International Geodynamics and Earth Tide Service | <http://isdc.gfz-potsdam.de/igets-data-base/> |  | 26 | data provider |
| 79 | KiCoS | <https://b2find.eudat.eu/organization/kicos> |  | 25 | data provider (no link given; its page on the aggregator) |
| 80 | EnMAP | <http://www.enmap.org/> |  | 24 | data provider |
| 81 | BBMRI | <https://www.bbmri-eric.eu/> |  | 21 | data provider |
| 82 | Helmholtz | <https://b2find.eudat.eu/organization/helmholtz> |  | 19 | data provider (no link given; its page on the aggregator) |
| 83 | École des Ponts ParisTech | <https://b2find.eudat.eu/organization/edpp> |  | 19 | data provider (no link given; its page on the aggregator) |
| 84 | Data_UMontpellier | <https://entrepot.recherche.data.gouv.fr/dataverse/umontpellier> |  | 14 | data provider |
| 85 | EUON | <https://eudat.eu/about-euon> |  | 14 | data provider |
| 86 | Arts et Métiers Institute of Technology | <https://entrepot.recherche.data.gouv.fr/dataverse/artsetmetiers> |  | 13 | data provider |
| 87 | CompBioMed | <https://www.compbiomed.eu/> |  | 11 | data provider |
| 88 | INTERMAGNET | <https://intermagnet.github.io/> |  | 9 | data provider |
| 89 | Institut Pasteur | <https://entrepot.recherche.data.gouv.fr/dataverse/pasteur> |  | 8 | data provider |
| 90 | CERIC | <https://www.ceric-eric.eu/> |  | 7 | data provider |
| 91 | EGI DataHub | <https://b2find.eudat.eu/organization/egidatahub> |  | 7 | data provider (no link given; its page on the aggregator) |
| 92 | DRIHM | <http://www.drihm.eu/> |  | 6 | data provider |
| 93 | EURO-CORDEX | <https://www.euro-cordex.net/> |  | 4 | data provider |
| 94 | Naturhistoriska Riksmuseet | <https://herbarium.nrm.se/> |  | 2 | data provider |
| 95 | STARS4ALL | <https://stars4all.eu/> |  | 2 | data provider |

Hosting repositories: 67, by the repository identifier of the records.

- 444,955 of 1,477,977 records (30%) name no repository identifier; their hosting repositories are not counted.

| # | Hosting repository | Repository URL | Registry identifier | Records | Data provider |
|---|---|---|---|---|---|
| 1 | PANGAEA | <https://www.pangaea.de/> | [re3data:r3d100010134](https://www.re3data.org/repository/r3d100010134) | 448,166 | PANGAEA |
| 2 | DANS: Data Station Archaeology | <https://dans.knaw.nl/en/archaeology/> | [re3data:r3d100014005](https://www.re3data.org/repository/r3d100014005) | 267,138 | DANS Data Station Archaeology |
| 3 | TextGrid | <https://textgrid.de/en/> | [re3data:r3d100011365](https://www.re3data.org/repository/r3d100011365) | 110,481 | TextGrid |
| 4 | DA\|RA | <https://www.da-ra.de/search> | [fairsharing:10.25504/FAIRsharing.58wjha](https://doi.org/10.25504/FAIRsharing.58wjha) | 41,729 | da\|ra |
| 5 | CESSDA | <https://www.cessda.eu/> | [re3data:r3d100010202](https://www.re3data.org/repository/r3d100010202) | 36,815 | CESSDA |
| 6 | DANS Data Station Social Sciences and Humanities | <https://dans.knaw.nl/en/social-sciences-and-humanities/> | [re3data:r3d100014195](https://www.re3data.org/repository/r3d100014195) | 15,494 | DANS Data Station Social Sciences and Humanities |
| 7 | B2SHARE |  | [re3data:r3d100011394](https://www.re3data.org/repository/r3d100011394) | 12,300 | LTER, LIFE+Respira, InGRID, EUDAT, Acta Chimica Slovenica |
| 8 | ISIS DataGateway | <https://www.isis.stfc.ac.uk/Pages/home.aspx> | [re3data:r3d100014115](https://www.re3data.org/repository/r3d100014115) | 11,416 | ISIS Neutron and Muon Source |
| 9 | DataverseNL | <https://dataverse.nl/> | [re3data:r3d100011201](https://www.re3data.org/repository/r3d100011201) | 10,109 | DataverseNL |
| 10 | RADAR | <https://www.radar-service.eu/radar/de/home> | [re3data:r3d100012330](https://www.re3data.org/repository/r3d100012330) | 8,342 | RADAR |
| 11 | European Synchrotron Radiation Facility | <https://www.esrf.fr> | [https://ror.org/02550n020](https://ror.org/02550n020) | 7,755 | ESRF |
| 12 | ZFDM repository |  | [re3data:r3d100013053](https://www.re3data.org/repository/r3d100013053) | 5,705 | UHH-RDR |
| 13 | DARIAH-DE | <https://repository.de.dariah.eu/search/?lang=en> | [re3data:r3d100011345](https://www.re3data.org/repository/r3d100011345) | 4,531 | DARIAH-DE |
| 14 | CORA. Repositori de Dades de Recerca | <https://dataverse.csuc.cat/> | [re3data:r3d100013559](https://www.re3data.org/repository/r3d100013559) | 4,330 | CORA.RDR |
| 15 | Data INRAE | <https://www.inrae.fr/en> | [re3data:r3d100012673](https://www.re3data.org/repository/r3d100012673) | 4,221 | INRAE |
| 16 | Institut Laue-Langevin | <https://www.ill.eu/> | [https://ror.org/01xtjs520](https://ror.org/01xtjs520) | 4,123 | ILL |
| 17 | DaRUS |  | [re3data:r3d100013171](https://www.re3data.org/repository/r3d100013171) | 4,028 | DaRUS |
| 18 | Sextant | <https://sextant.ifremer.fr/> | [re3data:r3d100013962](https://www.re3data.org/repository/r3d100013962) | 3,488 | Sextant |
| 19 | World Data Center for Climate | <https://www.wdc-climate.de/ui/> | [re3data:r3d100010299](https://www.re3data.org/repository/r3d100010299) | 2,222 | WDCC |
| 20 | DataverseNO | <https://dataverse.no/> | [re3data:r3d100012538](https://www.re3data.org/repository/r3d100012538) | 2,125 | DataverseNO |
| 21 | EDMOND | <https://edmond.mpg.de/> | [re3data:r3d100011387](https://www.re3data.org/repository/r3d100011387) | 2,110 | EDMOND |
| 22 | DANS Data Station Life Sciences | <https://dans.knaw.nl/en/life-sciences/> | [re3data:r3d100014304](https://www.re3data.org/repository/r3d100014304) | 2,006 | DANS Data Station Life Sciences |
| 23 | SEANOE | <https://www.seanoe.org/> | [re3data:r3d100011867](https://www.re3data.org/repository/r3d100011867) | 1,720 | SEANOE |
| 24 | SURF Data Repository | <https://repository.surfsara.nl/> | [re3data:r3d100013084](https://www.re3data.org/repository/r3d100013084) | 1,544 | SURF Data Repository |
| 25 | Materials Cloud | <https://www.materialscloud.org/home> | [re3data:r3d100012611](https://www.re3data.org/repository/r3d100012611) | 1,536 | Materials Cloud |
| 26 | RODARE | <https://rodare.hzdr.de/> | [re3data:r3d100012757](https://www.re3data.org/repository/r3d100012757) | 1,523 | RODARE |
| 27 | UCL | <https://www.ucl.ac.uk/> | [re3data:r3d100013090](https://www.re3data.org/repository/r3d100013090) | 1,479 | UCL |
| 28 | LINDAT/CLARIAH-CZ repository |  | [re3data:r3d100010386](https://www.re3data.org/repository/r3d100010386) | 1,442 | CLARIN |
| 29 | heiDATA | <https://heidata.uni-heidelberg.de/> | [re3data:r3d100011108](https://www.re3data.org/repository/r3d100011108) | 1,409 | heiDATA |
| 30 | DEIMS | <https://deims.org/> | [re3data:r3d100012910](https://www.re3data.org/repository/r3d100012910) | 1,378 | DEIMS |
| 31 | TUdatalib | <https://tudatalib.ulb.tu-darmstadt.de/> | [re3data:r3d100013029](https://www.re3data.org/repository/r3d100013029) | 1,332 | TUdatalib |
| 32 | CLARIN.SI repository |  | [re3data:r3d100011922](https://www.re3data.org/repository/r3d100011922) | 1,190 | CLARIN |
| 33 | GFZ Data Services |  | [re3data:r3d100012335](https://www.re3data.org/repository/r3d100012335) | 1,190 | TERENO, PIK - Potsdam Institute for Climate Impact Research, GIPP - Geophysical Instrument Pool Potsdam , GFZ Data Services, FID GEO |
| 34 | ICOS Carbon Portal | <https://www.icos-cp.eu/> | [re3data:r3d100012203](https://www.re3data.org/repository/r3d100012203) | 952 | ICOS |
| 35 | ILC-CNR for CLARIN-IT repository |  | [re3data:r3d100012262](https://www.re3data.org/repository/r3d100012262) | 951 | CLARIN |
| 36 | Språkbanken Text |  | [re3data:r3d100011013](https://www.re3data.org/repository/r3d100011013) | 909 | CLARIN |
| 37 | EnviDat | <https://www.envidat.ch> | [re3data:r3d100012587](https://www.re3data.org/repository/r3d100012587) | 885 | EnviDat |
| 38 | TU Wien Research Data | <https://researchdata.tuwien.ac.at/> | [re3data:r3d100013557](https://www.re3data.org/repository/r3d100013557) | 854 | TU Wien |
| 39 | CLARIN-PL |  | [re3data:r3d100011802](https://www.re3data.org/repository/r3d100011802) | 515 | CLARIN |
| 40 | DataDOI | <https://datadoi.ee/> | [re3data:r3d100012333](https://www.re3data.org/repository/r3d100012333) | 440 | DataDOI |
| 41 | B2SHARE Server Forschungszentrum Jülich |  | [re3data:r3d100013118](https://www.re3data.org/repository/r3d100013118) | 382 | TOAR, LTER, Helmholtz, EURO-CORDEX, EUDAT |
| 42 | Recherche Data Gouv France |  | [re3data:r3d100013931](https://www.re3data.org/repository/r3d100013931) | 360 | Université de Strasbourg, Université de Lille, Inria, Data Univ. Gustave Eiffel, Data Repository Grenoble Alpes |
| 43 | Scientific Drilling Database | <http://www.scientificdrilling.org> | [re3data:r3d100010659](https://www.re3data.org/repository/r3d100010659) | 356 | SDDB - Scientific Drilling Database |
| 44 | NIRD | <https://archive.norstore.no/> | [re3data:r3d100011678](https://www.re3data.org/repository/r3d100011678) | 252 | NIRD |
| 45 | FMI - The Finnish Meteorological Institute | <https://en.ilmatieteenlaitos.fi/> | [re3data:r3d100013582](https://www.re3data.org/repository/r3d100013582) | 208 | FMI |
| 46 | ISTA Research Explorer | <https://ist.ac.at/home> | [re3data:r3d100012394](https://www.re3data.org/repository/r3d100012394) | 205 | IST |
| 47 | PSI - Paul Scherrer Institute | <https://www.psi.ch/en> | [re3data:r3d100013504](https://www.re3data.org/repository/r3d100013504) | 200 | PSI |
| 48 | Helmholtz-Zentrum Berlin für Materialien und Energie | <https://www.helmholtz-berlin.de/index_en.html> | [opendoar:3680](https://v2.sherpa.ac.uk/id/repository/3680) | 181 | HZB |
| 49 | GEOFON Seismic Networks | <https://geofon.gfz-potsdam.de/> | [re3data:r3d100011326](https://www.re3data.org/repository/r3d100011326) | 154 | GEOFON |
| 50 | MIDAS - National Open Access Research Data Archive | <https://midas.lt/public-app.html#/midas?lang=en> | [re3data:r3d100012447](https://www.re3data.org/repository/r3d100012447) | 127 | MIDAS |
| 51 | DATICE | <https://ssri.is/> | [re3data:r3d100013494](https://www.re3data.org/repository/r3d100013494) | 90 | DATICE |
| 52 | ISG | <http://www.isgeoid.polimi.it/> | [re3data:r3d100011289](https://www.re3data.org/repository/r3d100011289) | 88 | ISG - International Service for the Geoid |
| 53 | CRC 1211 Database | <https://www.crc1211db.uni-koeln.de/> | [re3data:r3d100013111](https://www.re3data.org/repository/r3d100013111) | 84 | CRC 1211 Database |
| 54 | CLARINO Bergen Center repository |  | [re3data:r3d100012020](https://www.re3data.org/repository/r3d100012020) | 68 | CLARIN |
| 55 | CLARIN-LT |  | [re3data:r3d100012254](https://www.re3data.org/repository/r3d100012254) | 67 | CLARIN |
| 56 | Center of Estonian Language Resources |  | [re3data:r3d100011941](https://www.re3data.org/repository/r3d100011941) | 51 | CLARIN |
| 57 | ICGEM | <http://icgem.gfz-potsdam.de/home> | [re3data:r3d100011116](https://www.re3data.org/repository/r3d100011116) | 47 | ICGEM - International Centre for Global Earth Models |
| 58 | CLARIN-DK-UCPH Repository |  | [re3data:r3d100010387](https://www.re3data.org/repository/r3d100010387) | 43 | CLARIN |
| 59 | Eurac Research CLARIN Centre |  | [re3data:r3d100012860](https://www.re3data.org/repository/r3d100012860) | 43 | CLARIN |
| 60 | WSM - World Stress Map | <http://www.world-stress-map.org/> | [re3data:r3d100010664](https://www.re3data.org/repository/r3d100010664) | 30 | WSM - World Stress Map |
| 61 | DOREL - Université de Lorraine institutional data repository | <https://dorel.univ-lorraine.fr/dataverse/univ-lorraine> | [re3data:r3d100013688](https://www.re3data.org/repository/r3d100013688) | 28 | Université de Lorraine |
| 62 | FID move | <https://data.fid-move.de/en/> | [re3data:r3d100014142](https://www.re3data.org/repository/r3d100014142) | 27 | FID move |
| 63 | IGETS - International Geodynamics and Earth Tide Service | <http://isdc.gfz-potsdam.de/igets-data-base/> | [re3data:r3d100010300](https://www.re3data.org/repository/r3d100010300) | 26 | IGETS - International Geodynamics and Earth Tide Service |
| 64 | INTERMAGNET | <https://intermagnet.github.io/> | [re3data:r3d100011070](https://www.re3data.org/repository/r3d100011070) | 9 | INTERMAGNET |
| 65 | CERIC | <https://www.ceric-eric.eu/> | [re3data:r3d100013179](https://www.re3data.org/repository/r3d100013179) | 7 | CERIC |
| 66 | UdS Fedora Commons Repository |  | [re3data:r3d100010384](https://www.re3data.org/repository/r3d100010384) | 4 | CLARIN |
| 67 | PORTULAN CLARIN repository |  | [re3data:r3d100013046](https://www.re3data.org/repository/r3d100013046) | 2 | CLARIN |

</details>

<details>
<summary>EOSC DTO (D4Science) · EOSC Node \| EU DTO Zenodo Community: 1 data provider, 1 hosting repository (self)</summary>

| # | Data provider | Homepage URL | OAI-PMH or source URL | Records | How found |
|---|---|---|---|---|---|
| 1 | Zenodo | <https://zenodo.org/> | `https://zenodo.org/oai2d` | 9,371,765 (reported) | the catalogue itself |

</details>

<details>
<summary>EOSC Node Czechia · National Metadata Directory: 3 data providers, 3 hosting repositories (provenance)</summary>

| # | Data provider | Homepage URL | OAI-PMH or source URL | Records | How found |
|---|---|---|---|---|---|
| 1 | LINDAT/CLARIAH-CZ digital library at the Institute of Formal and Applied Linguistics (ÚFAL) | <https://lindat.mff.cuni.cz/> | `https://lindat.mff.cuni.cz/repository/server/oai/request` | 1,174 | OAI-PMH provenance |
| 2 | National Metadata Directory | <https://nma.du.cesnet.cz/> | `https://nma.du.cesnet.cz/oai2d` | 21 | the catalogue itself |
| 3 | zenodo.org | <https://zenodo.org/> | `https://zenodo.org` | 10 | OAI-PMH provenance, named by its host |

Hosting repositories: 3, by the repository identifier of the records.

| # | Hosting repository | Repository URL | Registry identifier | Records | Data provider |
|---|---|---|---|---|---|
| 1 | LINDAT/CLARIAH-CZ digital library at the Institute of Formal and Applied Linguistics (ÚFAL) | <https://lindat.mff.cuni.cz/> |  | 1,174 |  |
| 2 | National Metadata Directory | <https://nma.du.cesnet.cz/> |  | 21 |  |
| 3 | zenodo.org | <https://zenodo.org/> |  | 10 |  |

</details>

<details>
<summary>EOSC Node Poland · Most Wiedzy Open Research Data Catalog: 1 data provider, 1 hosting repository (self)</summary>

| # | Data provider | Homepage URL | OAI-PMH or source URL | Records | How found |
|---|---|---|---|---|---|
| 1 | MOST Wiedzy | <https://mostwiedzy.pl/> | `https://mostwiedzy.pl/en/oai-pmh` | 24,000 (reported) | the catalogue itself |

</details>

<details>
<summary>EOSC Node Poland · RepOD Repository for Open Data: 1 data provider, 1 hosting repository (self)</summary>

| # | Data provider | Homepage URL | OAI-PMH or source URL | Records | How found |
|---|---|---|---|---|---|
| 1 | RepOD Dataverse OAI Archive | <https://repod.icm.edu.pl/> | `https://repod.icm.edu.pl/oai` | 4,676 (counted) | the catalogue itself |

</details>

<details>
<summary>EOSC Node Poland · ROHub: 1 data provider, 1 hosting repository (self)</summary>

| # | Data provider | Homepage URL | OAI-PMH or source URL | Records | How found |
|---|---|---|---|---|---|
| 1 | rohub2020 repository | <https://reliance.rohub.org/> | `https://api.rohub.org/api/oai2d/` | 3,703 (reported) | the catalogue itself |

</details>

<details>
<summary>EOSC Node Latvia · DataverseLV Dataverse OAI Archive: 1 data provider, 1 hosting repository (self)</summary>

| # | Data provider | Homepage URL | OAI-PMH or source URL | Records | How found |
|---|---|---|---|---|---|
| 1 | DataverseLV Dataverse OAI Archive | <https://dv.dataverse.lv/> | `https://dv.dataverse.lv/oai` | 94 (counted) | the catalogue itself |

</details>


A green probe only means the endpoint is up and speaks the expected format;
none of this is a compliance verdict.
