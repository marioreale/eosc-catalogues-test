// Renders results.json, written by `catalogue-check report` in the CI run.
(function () {
  // Palette: lively green for Service Catalogues, mild pink for Research Product
  // Catalogues, white for neutral elements. Nodes are told apart by their logos.
  const TYPE_COLORS = { 'service-catalogue': '#008691', 'research-product-catalogue': '#ff5b7f' };
  const BAR_COLORS = ['#008691', '#ff5b7f', '#ffffff'];
  // Node logos from https://eosc.eu/building-the-eosc-federation (EOSC Nodes tab).
  // A self-contained copy of the page (results/index.html) embeds the logos as data URIs.
  const logoSrc = (node) => (window.EMBEDDED_LOGOS || {})[node] || `logos/${node}.png`;
  const LOGOS = new Set(['bbmri-eric', 'cern', 'eosc-cz', 'eosc-dto', 'data-terra', 'eosc-fi', 'panosc',
    'eudat', 'egi', 'geant', 'eosc-pl', 'eosc-it', 'eosc-sk', 'eosc-lv', 'scholarly-commons',
    'life-sciences-connect']);
  // Each logo links to the node's page, as linked from the node cards on
  // https://eosc.eu/building-the-eosc-federation (EOSC Nodes tab); it opens in a new tab.
  const NODE_PAGE = 'https://eosc.eu/building-the-eosc-federation/eosc-node-';
  const NODE_PAGES = {
    'bbmri-eric': 'bbmri-eric', cern: 'cern', 'data-terra': 'data-terra', egi: 'egi',
    'eosc-cz': 'czechia', 'eosc-dto': 'digital-twin-of-the-ocean', 'eosc-fi': 'finland',
    'eosc-it': 'italy', 'eosc-lv': 'latvia', 'eosc-pl': 'poland', 'eosc-sk': 'slovakia', eudat: 'eudat',
    geant: 'geant', 'life-sciences-connect': 'life-sciences-connect', panosc: 'panosc',
    'scholarly-commons': 'scholarly-commons',
  };
  const nodePage = (node) => (NODE_PAGES[node] ? NODE_PAGE + NODE_PAGES[node] : '');
  const $ = (s) => document.querySelector(s);
  const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const initials = (name) => name.replace(/^EOSC (Node )?/, '').replace(/[()]/g, '').split(/[\s-]+/).filter(Boolean).slice(0, 2).map((w) => w[0]).join('').toUpperCase();

  const OUTCOME = { passed: 'Passed', failed: 'Failed', skipped: 'Skipped' };
  const SOURCE_LABEL = { production: 'Production sheet', 'resource-hub': 'Resource Hub', maintainer: 'Maintainer' };

  function verdict(row) {
    const cfgOk = row.checks.every((c) => c.passed);
    const p = row.probe;
    if (!cfgOk) return { cls: 'v-fail', text: 'Config fails' };
    if (!p) return { cls: 'v-none', text: 'Not probed' };
    if (p.outcome === 'pass') return (p.observations || []).length ? { cls: 'v-warn', text: 'Up · note' } : { cls: 'v-pass', text: 'Up' };
    if (p.outcome === 'timeout') return { cls: 'v-warn', text: 'Timeout' };
    return { cls: 'v-fail', text: 'Down' };
  }

  // A probe made twice (the first attempt failed).
  const again = (p) => (p.first_attempt
    ? ` <span class="t">· 2nd attempt, the 1st: ${esc(p.first_attempt.summary)}</span>` : '');
  // Rome time, CET or CEST in summer; results.json keeps UTC.
  const romeTime = (utc) => new Date(utc).toLocaleString('en-GB', { dateStyle: 'medium', timeStyle: 'short', timeZone: 'Europe/Rome' }) +
    (new Date(utc).toLocaleString('en', { timeZone: 'Europe/Rome', timeZoneName: 'longOffset' }).includes('+02') ? ' CEST' : ' CET');
  // Tested again after the full run, with a different answer.
  const retested = (r) => (r.retest
    ? ` <span class="t">· tested again ${esc(romeTime(r.retest.at))}, in the full run: ${esc(r.retest.full_run.summary)}</span>` : '');

  function card(row) {
    const v = verdict(row);
    const p = row.probe;
    const checks = row.checks.map((c, i) =>
      `<button type="button" class="ck ${c.passed ? 'ok' : 'ko'}" data-id="${esc(row.id)}" data-k="${i}" aria-haspopup="dialog" title="${esc(c.label)} — select for details" aria-label="${esc(c.label)}: ${c.passed ? 'pass' : 'fail'}. Show details">${c.passed ? '✓' : '✕'}</button>`).join('');
    const passed = row.checks.filter((c) => c.passed).length;

    let probe = '<span class="probe-line">Not probed in this run</span>';
    if (p) {
      const facts = Object.entries(p.facts || {}).filter(([k]) => k !== 'baseURL')
        .map(([k, val]) => `<span class="fact">${esc(k)} <b>${esc(val)}</b></span>`).join('');
      probe = `<div><span class="probe-line">${esc(p.summary)}</span> <span class="t">· ${p.http_status ? 'HTTP ' + p.http_status + ' · ' : ''}${p.seconds}s</span>${again(p)}${retested(row)}
        ${facts ? `<div class="facts">${facts}</div>` : ''}</div>`;
    }

    const quoted = [];
    String(row.source).split(',').map((s) => s.trim()).forEach((s) =>
      quoted.push(`<span class="q ${s === 'resource-hub' ? 'hub' : ''}">${esc(SOURCE_LABEL[s] || s)}</span>`));
    // The sheet's comments (row.listed) stay in results.json but are not shown on the cards.

    return `<article class="card" data-node="${esc(row.node)}" style="--node:${TYPE_COLORS[row.type] || '#ffffff'}">
      <div class="card-top">
        <div>
          ${LOGOS.has(row.node) && nodePage(row.node)
            ? `<a class="node-logo" href="${esc(nodePage(row.node))}" target="_blank" rel="noopener" title="${esc(row.node_name)} on eosc.eu (opens in a new tab)"><img src="${esc(logoSrc(row.node))}" alt="${esc(row.node_name)}" loading="lazy" onerror="this.outerHTML='<span class=&quot;node-badge&quot;>${esc(row.node_name)}</span>'"></a>`
            : LOGOS.has(row.node)
              ? `<div class="node-logo"><img src="${esc(logoSrc(row.node))}" alt="${esc(row.node_name)}" loading="lazy" onerror="this.parentNode.outerHTML='<div class=&quot;node-badge&quot;>${esc(row.node_name)}</div>'"></div>`
              : `<div class="node-badge"><span class="sw" aria-hidden="true">${esc(initials(row.node_name))}</span>${esc(row.node_name)}</div>`}
          <h3>${esc(row.name)}</h3>
        </div>
        ${p && (p.observations || []).length
          ? `<button type="button" class="verdict verdict-btn ${v.cls}" data-note="${esc(row.id)}" aria-haspopup="dialog" title="Select to read the note">${v.text}</button>`
          : `<span class="verdict ${v.cls}">${v.text}</span>`}
      </div>
      <div class="endpoint">${row.display_endpoint
        ? esc(row.display_endpoint)
        : esc(row.endpoint)}</div>
      <div class="row"><span>Config ${passed}/${row.checks.length}</span><div class="checks">${checks}</div></div>
      <div class="row"><span>Probe</span>${probe}</div>
      ${row.type === 'service-catalogue' ? `<div class="row"><span>Services</span>${servicesRow(row)}</div>` : ''}
      ${row.type === 'research-product-catalogue' ? `<div class="row"><span>Data providers</span>${reposRow(row)}</div>
      <div class="row"><span>Hosting repositories</span>${hostingRow(row)}</div>` : ''}
      <div class="row"><span>Source</span><div class="quote">${quoted.join('')}</div></div>
      ${row.note ? `<details class="note"><summary>Note</summary><p>${esc(row.note)}</p></details>` : ''}
    </article>`;
  }

  // Service inventory: the number of services a Service Catalogue lists, and a
  // button that opens #svc-dialog with all of them.
  const plural = (n, word) => `${n} ${word}${n === 1 ? '' : 's'}`;
  function servicesRow(row) {
    const inv = row.inventory;
    if (!inv) return `<span class="probe-line">${row.probe ? 'Not listed: the probe did not answer' : 'Not listed in this run'}</span>`;
    const count = inv.complete || inv.total_declared == null
      ? `<b class="svc-n">${inv.listed}</b> ${inv.listed === 1 ? 'service' : 'services'} listed`
      : `<b class="svc-n">${inv.listed}</b> of ${inv.total_declared} services listed`;
    const domains = {};
    inv.services.forEach((s) => s.domains.forEach((d) => { domains[d] = (domains[d] || 0) + 1; }));
    const top = Object.entries(domains).sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0])).slice(0, 3);
    return `<div class="svc-sum">
        <span class="probe-line">${count}</span>
        ${inv.listed ? `<button type="button" class="svc-open" data-svc="${esc(row.id)}" aria-haspopup="dialog" title="List all the services of this catalogue">List all ›</button>` : ''}
        <div class="t">${inv.total_declared != null ? `total declared ${inv.total_declared} · ` : ''}${plural(inv.requests, 'request')} · ${inv.seconds}s${inv.notes.length ? ` · ${plural(inv.notes.length, 'note')}` : ''}</div>
        ${top.length ? `<div class="facts">${top.map(([d, n]) => `<span class="fact">${esc(d)} <b>${n}</b></span>`).join('')}</div>` : ''}
      </div>`;
  }

  function svcRows(list) {
    return list.map((s, i) => `<tr data-q="${esc([s.name, s.abbreviation, s.id, s.summary, s.domains.join(' ')].join(' ').toLowerCase())}">
      <td class="kd-i">${i + 1}</td>
      <td><b>${esc(s.name)}</b>${s.abbreviation && s.abbreviation !== s.name ? ` <span class="svc-abbr">${esc(s.abbreviation)}</span>` : ''}
        ${s.summary ? `<div class="kd-sub">${esc(s.summary)}</div>` : ''}
        <div class="kd-url"><code>${esc(s.id)}</code></div></td>
      <td>${s.domains.length ? s.domains.map((d) => `<span class="svc-dom">${esc(d)}</span>`).join(' ') : '<span class="kd-sub">–</span>'}</td>
      <td>${/^https?:\/\//.test(s.webpage) ? `<a class="svc-web" href="${esc(s.webpage)}" target="_blank" rel="noopener" title="${esc(s.webpage)}">Webpage ↗</a>` : '<span class="kd-sub">–</span>'}</td>
    </tr>`).join('');
  }

  function openServices(row, opener) {
    const inv = row.inventory;
    $('#sv-n').textContent = `${row.node_name} · Service Catalogue`;
    $('#sv-title').textContent = `${plural(inv.listed, 'service')} · ${row.name}`;
    $('#sv-endpoint').textContent = row.endpoint;
    $('#sv-meta').textContent = (inv.total_declared != null ? `The catalogue declares a total of ${inv.total_declared}; ` : 'No total declared; ')
      + `${inv.listed} distinct services were read in ${plural(inv.requests, 'request')} (${inv.seconds}s), sorted by name.`;
    $('#sv-notes').innerHTML = inv.notes.map((n) => `<li>${esc(n)}</li>`).join('');
    $('#sv-notes').hidden = !inv.notes.length;
    $('#sv-tbody').innerHTML = svcRows(inv.services);
    const q = $('#sv-filter');
    q.value = '';
    $('#sv-count').textContent = '';
    const dlg = $('#svc-dialog');
    dlg.returnFocusTo = opener;
    dlg.showModal();
    $('#sv-body').scrollTop = 0;
  }
  // Data providers: the distinct sources a Research Product Catalogue gets
  // its records from (for an aggregator, its harvesting sources), and a
  // button that opens #repo-dialog with all of them. Hosting repositories:
  // the repositories that hold the records, named by a registry identifier
  // (re3data, FAIRsharing, OpenDOAR) where the records give one.
  const REPO_METHOD = {
    self: 'the catalogue is one repository',
    provenance: 'grouped by the records\' OAI-PMH provenance',
    'ckan-organizations': 'the aggregator\'s data providers (CKAN organizations)',
  };
  // A self catalogue counted on one OAI-PMH set only (a Zenodo community) says which.
  const repoMethod = (r) => {
    const from = (r.method === 'self' && r.repositories?.[0]?.source) || '';
    return from.startsWith('OAI-PMH set') ? `only the ${from}` : REPO_METHOD[r.method] || r.method;
  };
  // Where the number of records of a repository comes from.
  const RECORDS_HOW = {
    reported: 'reported by the catalogue',
    counted: 'counted from its identifiers',
    read: 'records read',
    provider: 'aggregator\'s count',
  };
  function reposRow(row) {
    const r = row.repositories;
    if (!r) return `<span class="probe-line">${row.probe ? 'Not listed: the probe did not answer' : 'Not listed in this run'}</span>`;
    const what = r.count === 1 ? 'unique data provider' : 'unique data providers';
    const partial = !r.complete && r.records_declared != null ? ` · from ${r.records_read} of ${r.records_declared} records` : '';
    const own = r.method === 'self' && r.repositories[0] ? r.repositories[0] : null;
    const read = r.method === 'self'
      ? (own && own.records != null ? `${own.records.toLocaleString('en')} records ${own.records_how === 'reported' ? 'reported' : 'counted'} · ${plural(r.requests, 'request')} · ${r.seconds}s` : `records not counted · ${plural(r.requests, 'request')}`)
      : `${r.records_read != null ? `${r.records_read.toLocaleString('en')} records · ` : ''}${plural(r.requests, 'request')} · ${r.seconds}s`;
    return `<div class="svc-sum">
        <span class="probe-line"><b class="svc-n">${r.count}</b> ${what}${partial}</span>
        ${r.count ? `<button type="button" class="svc-open repo-open" data-repo="${esc(row.id)}" aria-haspopup="dialog" title="List the data providers of this catalogue">List all ›</button>` : ''}
        <div class="t">${esc(repoMethod(r))} · ${read}${r.notes.length ? ` · ${plural(r.notes.length, 'note')}` : ''}</div>
      </div>`;
  }

  function hostingRow(row) {
    const r = row.repositories && row.repositories.hosting;
    if (!r) return `<span class="probe-line">${row.probe ? 'Not listed: the probe did not answer' : 'Not listed in this run'}</span>`;
    const what = r.count === 1 ? 'hosting repository' : 'hosting repositories';
    const ids = r.repositories.filter((x) => x.id).length;
    const cover = r.records_total ? ` · ${r.records_with_id.toLocaleString('en')} of ${r.records_total.toLocaleString('en')} records name one` : '';
    return `<div class="svc-sum">
        <span class="probe-line"><b class="svc-n">${r.count}</b> ${what}</span>
        ${r.count ? `<button type="button" class="svc-open repo-open" data-repo="${esc(row.id)}" data-kind="hosting" aria-haspopup="dialog" title="List the hosting repositories of this catalogue">List all ›</button>` : ''}
        <div class="t">${ids} with a registry identifier${cover}${r.notes.length ? ` · ${plural(r.notes.length, 'note')}` : ''}</div>
      </div>`;
  }

  const link = (u, text) => (/^https?:\/\//.test(u || '')
    ? `<a class="svc-web" href="${esc(u)}" target="_blank" rel="noopener" title="${esc(u)}">${esc(text || u)} ↗</a>`
    : '<span class="kd-sub">–</span>');
  // The nodes whose catalogues found a repository (the all-nodes view).
  const repoNodes = (x) => [...new Set((x.found_by || []).map((f) => f.node_name).filter(Boolean))];
  function repoRows(list, withNode, hosting) {
    return list.map((x, i) => `<tr data-q="${esc([x.name, x.url, x.base_url, x.id, x.source, withNode ? repoNodes(x).join(' ') : ''].join(' ').toLowerCase())}">
      <td class="kd-i">${i + 1}</td>
      <td data-label="${hosting ? 'Hosting repository' : 'Data provider'}"><b>${esc(x.name)}</b></td>
      <td class="rp-url rp-home" data-label="Repository URL">${link(x.url)}</td>${withNode ? `
      <td class="rp-node" data-label="Contributing node">${repoNodes(x).map(esc).join('<br>') || '<span class="kd-sub">–</span>'}</td>` : ''}
      ${hosting
    ? `<td class="rp-url rp-base" data-label="Registry identifier">${x.id ? link(x.id_url || x.id, x.id) : '<span class="kd-sub">–</span>'}</td>`
    : `<td class="rp-url rp-base" data-label="OAI-PMH or source URL">${x.base_url ? `<div class="kd-url"><code>${esc(x.base_url)}</code></div>` : '<span class="kd-sub">–</span>'}</td>`}
      <td class="kd-nw" data-label="Records">${x.records != null ? `${x.records.toLocaleString('en')}${RECORDS_HOW[x.records_how] ? `<div class="kd-sub">${RECORDS_HOW[x.records_how]}${x.records_from && x.found_by && x.found_by.length > 1 ? ` · ${esc(x.records_from)}` : ''}</div>` : ''}` : '<span class="kd-sub">–</span>'}</td>
      <td data-label="How found"><span class="kd-sub">${esc(x.source)}${hosting && x.providers && x.providers.length ? `<br>Data provider: ${x.providers.map(esc).join(', ')}` : ''}</span></td>
    </tr>`).join('');
  }

  function fillRepoDialog(v, opener) {
    $('#rp-n').textContent = v.n;
    $('#rp-title').textContent = v.title;
    $('#rp-endpoint').textContent = v.endpoint;
    $('#rp-meta').textContent = v.meta;
    $('#rp-notes').innerHTML = v.notes.map((x) => `<li>${esc(x)}</li>`).join('');
    $('#rp-notes').hidden = !v.notes.length;
    $('#rp-thead').innerHTML = `<tr><th>#</th><th>${v.hosting ? 'Hosting repository' : 'Data provider'}</th><th>${v.hosting ? 'Repository URL' : 'Homepage URL'}</th>${v.withNode ? '<th>Contributing node</th>' : ''}<th>${v.hosting ? 'Registry identifier' : 'OAI-PMH or source URL'}</th><th>Records</th><th>How found</th></tr>`;
    $('#rp-tbody').innerHTML = repoRows(v.rows, v.withNode, v.hosting);
    $('#rp-filter').value = '';
    $('#rp-filter').placeholder = `Filter by name, URL${v.hosting ? ', identifier' : ''}${v.withNode ? ' or node' : ''}`;
    $('#rp-count').textContent = '';
    const dlg = $('#repo-dialog');
    dlg.returnFocusTo = opener;
    dlg.showModal();
    $('#rp-body').scrollTop = 0;
  }
  function openHosting(row, opener) {
    const r = row.repositories.hosting;
    const meta = r.method === 'repository-id'
      ? `How found: the repository identifier (repositoryID) that the records declare, one hosting repository per identifier, its records the aggregator's count of records naming it; ${r.records_with_id.toLocaleString('en')} of ${r.records_total.toLocaleString('en')} records name one. Sorted by number of records.`
      : 'How found: the catalogue holds its own records, so it is its own hosting repository; its registry identifier, where shown, is set in catalogues.yaml.';
    fillRepoDialog({
      n: `${row.node_name} · Research Product Catalogue`,
      title: `${r.count} ${r.count === 1 ? 'hosting repository' : 'hosting repositories'} · ${row.name}`,
      endpoint: row.display_endpoint || row.endpoint,
      meta, notes: r.notes, rows: r.repositories, hosting: true,
    }, opener);
  }
  function openRepos(row, opener) {
    const r = row.repositories;
    let meta = `How found: ${repoMethod(r)}. `;
    if (r.method === 'self') meta += `Named by the catalogue's Identify answer (repositoryName). Records: the total its ListIdentifiers answer reports (completeListSize), else the identifiers listed page by page, deleted ones left out; ${plural(r.requests, 'request')} (${r.seconds}s).`;
    else meta += `${r.records_read != null ? `${r.records_read.toLocaleString('en')} records read` : ''}${r.records_declared != null ? ` of ${r.records_declared.toLocaleString('en')} declared` : ''} in ${plural(r.requests, 'request')} (${r.seconds}s)${r.complete ? '' : ', partial'}. Sorted by number of records.`;
    fillRepoDialog({
      n: `${row.node_name} · Research Product Catalogue`,
      title: `${r.count} ${r.count === 1 ? 'unique data provider' : 'unique data providers'} · ${row.name}`,
      endpoint: row.display_endpoint || row.endpoint,
      meta, notes: r.notes, rows: r.repositories,
    }, opener);
  }
  document.addEventListener('click', (ev) => {
    const b = ev.target.closest('button.repo-open');
    if (!b) return;
    const row = rowsById.get(b.dataset.repo);
    if (!row || !row.repositories) return;
    if (b.dataset.kind === 'hosting') { if (row.repositories.hosting) openHosting(row, b); } else openRepos(row, b);
  });

  // Summary table at the end of the Research Product Catalogues section
  // (#rp-summary): unique data providers and hosting repositories per node
  // and in all, from results.json repository_summary and hosting_summary.
  // Each count opens #repo-dialog.
  let repoSummary = null;
  let hostSummary = null;
  function renderRepoSummary(data) {
    const box = $('#rp-summary');
    repoSummary = data.repository_summary;
    hostSummary = data.hosting_summary || null;
    if (!repoSummary || !repoSummary.total.count) { box.hidden = true; return; }
    const t = repoSummary.total;
    const h = hostSummary && hostSummary.total;
    const hostOf = (node) => (hostSummary ? hostSummary.nodes.find((x) => x.node === node) : null);
    const btn = (key, n, kind) => (n
      ? `<button type="button" class="svc-open svc-open-sm repo-sum-open" data-sum="${esc(key)}" data-kind="${kind}" aria-haspopup="dialog" title="List these ${n} ${kind === 'hosting' ? 'hosting repositories' : 'data providers'}">${n} ›</button>`
      : '<span class="kd-sub">–</span>');
    const hostCell = (key, x) => (hostSummary ? `<td class="kd-nw dom-n">${btn(key, x ? x.count : 0, 'hosting')}</td>` : '');
    const hostIntro = h && h.count
      ? ` They hold their records in <b>${h.count} ${h.count === 1 ? 'hosting repository' : 'hosting repositories'}</b>: the repositories named by the records' repository identifier (re3data, FAIRsharing, OpenDOAR), merged by identifier or homepage across catalogues, ${h.identified} of them with a registry identifier.${h.notes.length ? ` ${h.notes.map(esc).join(' ')}` : ''}`
      : '';
    box.innerHTML = `<h3 id="rps-h">Research products: unique data providers</h3>
      <p class="dom-intro"><b>${plural(t.count, 'unique data provider')}</b> from <b>${plural(t.nodes, 'contributing node')}</b>, through ${t.catalogues} Research Product Catalogues: the sources the catalogues get their records from, a repository or, for an aggregator, a harvesting source that may itself gather several repositories. A data provider found by more than one catalogue is counted once (${t.listed} found in all).${hostIntro} The table covers all nodes, whatever the node filter.</p>
      <div class="dom-wrap"><table class="kd-table dom-table rps-table"><thead><tr><th>Node</th><th>Research Product Catalogues</th><th>Unique data providers</th>${hostSummary ? '<th>Hosting repositories</th>' : ''}</tr></thead><tbody>${
        repoSummary.nodes.map((n) => `<tr><td><b>${esc(n.node_name)}</b></td><td class="dom-sum">${n.catalogues.map(esc).join(', ')}</td><td class="kd-nw dom-n">${btn(n.node, n.count, 'providers')}</td>${hostCell(n.node, hostOf(n.node))}</tr>`).join('')
      }<tr class="rps-total"><td><b>All ${plural(t.nodes, 'node')}</b></td><td class="dom-sum">${t.catalogues} catalogues</td><td class="kd-nw dom-n">${btn('*', t.count, 'providers')}</td>${hostSummary ? hostCell('*', h) : ''}</tr></tbody></table></div>`;
  }
  function openHostSummary(key, opener) {
    const t = hostSummary.total;
    const n = key === '*' ? null : hostSummary.nodes.find((x) => x.node === key);
    if (key !== '*' && !n) return;
    const list = n ? n.repositories : t.repositories;
    const rows = list.map((m) => ({ ...m, providers: [...new Set(m.found_by.flatMap((f) => f.providers || []))], source: m.found_by.map((f) => `${f.catalogue}${n ? '' : ` (${f.node_name})`}: ${f.source}`).join('; ') }));
    fillRepoDialog({
      n: 'Research products · hosting repositories',
      title: n ? `${n.count} ${n.count === 1 ? 'hosting repository' : 'hosting repositories'} · ${n.node_name}` : `${t.count} hosting repositories · all ${t.nodes} nodes`,
      endpoint: n ? n.catalogues.join(' · ') : `${t.catalogues} Research Product Catalogues`,
      meta: 'Merged across catalogues: a hosting repository with the same registry identifier or the same homepage is listed once, with the largest record count found (the counts are not added up), and under it the catalogue that gave it. Sorted by number of records.',
      notes: t.notes, rows, withNode: !n, hosting: true,
    }, opener);
  }
  function openRepoSummary(key, opener) {
    const t = repoSummary.total;
    const n = key === '*' ? null : repoSummary.nodes.find((x) => x.node === key);
    if (key !== '*' && !n) return;
    const list = n ? n.repositories : t.repositories;
    const rows = list.map((m) => ({ ...m, source: m.found_by.map((f) => `${f.catalogue}${n ? '' : ` (${f.node_name})`}: ${f.source}`).join('; ') }));
    fillRepoDialog({
      n: 'Research products · unique data providers',
      title: n ? `${n.count} unique ${n.count === 1 ? 'data provider' : 'data providers'} · ${n.node_name}` : `${t.count} unique data providers · all ${t.nodes} nodes`,
      endpoint: n ? n.catalogues.join(' · ') : `${t.catalogues} Research Product Catalogues`,
      meta: 'Merged across catalogues: a data provider with the same homepage is listed once, with the largest record count found (the catalogues see the same records, so the counts are not added up), and under it the catalogue that gave it. Sorted by number of records.',
      notes: [], rows, withNode: !n,
    }, opener);
  }
  document.addEventListener('click', (ev) => {
    const b = ev.target.closest('button.repo-sum-open');
    if (!b) return;
    if (b.dataset.kind === 'hosting') { if (hostSummary) openHostSummary(b.dataset.sum, b); } else openRepoSummary(b.dataset.sum, b);
  });

  // The filter boxes of #svc-dialog and #dom-dialog and #repo-dialog.
  [['#sv-filter', '#sv-tbody', '#sv-count'], ['#dm-filter', '#dm-tbody', '#dm-count'], ['#rp-filter', '#rp-tbody', '#rp-count']].forEach(([input, body, count]) => {
    $(input).addEventListener('input', (ev) => {
      const q = ev.target.value.trim().toLowerCase();
      let shown = 0;
      const trs = document.querySelectorAll(`${body} tr`);
      trs.forEach((tr) => { tr.hidden = !!q && !tr.dataset.q.includes(q); if (!tr.hidden) shown += 1; });
      $(count).textContent = q ? `${shown} of ${trs.length} shown` : '';
    });
  });

  // Services by scientific domain: the table at the end of the Service
  // Catalogues section (#svc-domains), and the pop-up of each row (#dom-dialog).
  // A service with several domains is counted under each of them.
  let domainIndex = new Map();
  const topCounts = (values, n) => {
    const c = {};
    values.forEach((v) => { c[v] = (c[v] || 0) + 1; });
    return Object.entries(c).sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0])).slice(0, n);
  };
  function buildDomains(svcRows) {
    const index = new Map();
    svcRows.filter((r) => r.inventory).forEach((r) => r.inventory.services.forEach((s) => {
      (s.domains.length ? s.domains : ['No domain given']).forEach((d) => {
        if (!index.has(d)) index.set(d, []);
        index.get(d).push({ ...s, node: r.node, node_name: r.node_name, catalogue: r.name, node_helpdesk: r.node_helpdesk || null });
      });
    }));
    index.forEach((list) => list.sort((a, b) => a.name.localeCompare(b.name) || a.node_name.localeCompare(b.node_name)));
    return index;
  }
  function domainSummary(list) {
    const nodes = topCounts(list.map((s) => s.node_name), 99);
    const cats = topCounts(list.flatMap((s) => s.categories || []), 3);
    const examples = [];
    const seenNode = new Set();
    list.forEach((s) => { if (examples.length < 3 && !seenNode.has(s.node)) { seenNode.add(s.node); examples.push(s.name); } });
    list.forEach((s) => { if (examples.length < 3 && !examples.includes(s.name)) examples.push(s.name); });
    let txt = `${plural(list.length, 'service')} from ${plural(nodes.length, 'node')}`;
    if (nodes.length > 1) txt += `, most from ${nodes[0][0]} (${nodes[0][1]})`;
    txt += '.';
    if (cats.length) txt += ` Main categories: ${cats.map(([c, n]) => `${c} (${n})`).join(', ')}.`;
    if (examples.length) txt += ` For example: ${examples.join(', ')}.`;
    return { nodes, txt };
  }
  function renderDomains(svcRows) {
    domainIndex = buildDomains(svcRows);
    const box = $('#svc-domains');
    if (!domainIndex.size) { box.hidden = true; return; }
    const listed = svcRows.reduce((n, r) => n + (r.inventory ? r.inventory.listed : 0), 0);
    const read = svcRows.filter((r) => r.inventory).length;
    const order = [...domainIndex.entries()].sort((a, b) =>
      (a[0] === 'Other') - (b[0] === 'Other') || b[1].length - a[1].length || a[0].localeCompare(b[0]));
    box.innerHTML = `<h3 id="dom-h">Services by scientific domain</h3>
      <p class="dom-intro">The ${listed} services listed in this run by ${read} Service Catalogues, grouped by the scientific domains their records declare. A service with several domains is counted under each of them, so the counts add up to more than ${listed}. Select a row's button to list its services, with the providing node, the service endpoint URL and the helpdesk contact. The table covers all nodes, whatever the node filter.</p>
      <div class="dom-wrap"><table class="kd-table dom-table"><thead><tr><th>Domain</th><th>Services</th><th>Providing nodes</th><th>Summary</th><th><span class="sr-only">List</span></th></tr></thead><tbody>${
        order.map(([d, list]) => {
          const { nodes, txt } = domainSummary(list);
          return `<tr><td><b>${esc(d)}</b></td><td class="dom-n">${list.length}</td>
            <td>${nodes.map(([n, c]) => `<span class="svc-dom">${esc(n)} <b>${c}</b></span>`).join(' ')}</td>
            <td class="dom-sum">${esc(txt)}</td>
            <td class="kd-nw"><button type="button" class="svc-open dom-open" data-dom="${esc(d)}" aria-haspopup="dialog" title="List the services of this domain">List ${list.length} ›</button></td></tr>`;
        }).join('')
      }</tbody></table></div>`;
  }
  const isWeb = (u) => /^https?:\/\//.test(u || '');
  const linkTo = (url) => {
    const mail = url.startsWith('mailto:');
    return `<a class="svc-web dom-contact" href="${esc(url)}"${mail ? '' : ' target="_blank" rel="noopener"'}>${esc(mail ? url.slice(7) : url)}</a>`;
  };
  // Service endpoint URL: the webpage of the record.
  function serviceUrlCell(s) {
    return isWeb(s.webpage) ? linkTo(s.webpage) : '<span class="kd-sub">No URL in the record</span>';
  }
  // The record's contact, else the node helpdesk from the node landing page (NLP).
  function helpdeskOf(s) {
    const c = s.contact;
    if (c && /^(https?:|mailto:)/.test(c.url)) return { ...c, source: 'record' };
    const n = s.node_helpdesk;
    if (n && /^(https?:|mailto:)/.test(n.url || '')) return { url: n.url, kind: n.kind || 'helpdesk page', source: 'nlp' };
    return null;
  }
  function helpdeskCell(s) {
    const h = helpdeskOf(s);
    if (!h) {
      const n = s.node_helpdesk;
      const why = n ? `the node landing page check gave ${n.verdict}` : 'no node landing page check';
      return `<span class="kd-sub">None found: none in the record, ${esc(why)}</span>`;
    }
    const sub = h.source === 'record' ? `${h.kind}, from the record` : `node ${h.kind}, from the node landing page (NLP)`;
    return `${linkTo(h.url)}<div class="kd-sub">${esc(sub)}</div>`;
  }
  function openDomain(d, opener) {
    const list = domainIndex.get(d) || [];
    const { nodes } = domainSummary(list);
    const withContact = list.filter((s) => s.contact).length;
    const fromNlp = list.filter((s) => !s.contact && helpdeskOf(s)).length;
    const none = list.length - withContact - fromNlp;
    $('#dm-title').textContent = `${d} · ${plural(list.length, 'service')}`;
    $('#dm-meta').textContent = `From ${plural(nodes.length, 'node')}: ${nodes.map(([n, c]) => `${n} (${c})`).join(', ')}. The service endpoint URL is the webpage of the record. Helpdesk contact: ${withContact} of ${list.length} records give one (their helpdesk page, else helpdesk email, else first public contact); ${fromNlp} more show the node helpdesk found on the node landing page (NLP)${none ? `; ${none} have none` : ''}.`;
    $('#dm-tbody').innerHTML = list.map((s, i) => `<tr data-q="${esc([s.name, s.abbreviation, s.summary, s.node_name, s.catalogue, s.webpage || '', (helpdeskOf(s) || {}).url || ''].join(' ').toLowerCase())}">
      <td class="kd-i">${i + 1}</td>
      <td><b>${esc(s.name)}</b>${s.abbreviation && s.abbreviation !== s.name ? ` <span class="svc-abbr">${esc(s.abbreviation)}</span>` : ''}
        ${s.summary ? `<div class="kd-sub">${esc(s.summary)}</div>` : ''}</td>
      <td data-label="Providing node"><b>${esc(s.node_name)}</b><div class="kd-sub">${esc(s.catalogue)}</div></td>
      <td class="dm-url" data-label="Service endpoint URL">${serviceUrlCell(s)}</td>
      <td class="dm-hd" data-label="Helpdesk contact">${helpdeskCell(s)}</td></tr>`).join('');
    $('#dm-filter').value = '';
    $('#dm-count').textContent = '';
    const dlg = $('#dom-dialog');
    dlg.returnFocusTo = opener;
    dlg.showModal();
    $('#dm-body').scrollTop = 0;
  }
  document.addEventListener('click', (ev) => {
    const b = ev.target.closest('button.dom-open');
    if (b) openDomain(b.dataset.dom, b);
  });
  document.addEventListener('click', (ev) => {
    const b = ev.target.closest('button.svc-open');
    if (!b) return;
    const row = rowsById.get(b.dataset.svc);
    if (row && row.inventory) openServices(row, b);
  });

  // Each summary box is a button: it opens #kpi-dialog with the items it counts.
  function kpi(cls, value, label, bar, key) {
    if (!key) return `<div class="kpi ${cls}"><div class="v">${value}</div><div class="l">${label}</div>${bar || ''}</div>`;
    return `<button type="button" class="kpi kpi-btn ${cls}" data-kpi="${key}" aria-haspopup="dialog" title="Select to list the items">
      <div class="v">${value}</div><div class="l">${label}</div>${bar || ''}<span class="kpi-more" aria-hidden="true">List ›</span></button>`;
  }

  const endpointOf = (r) => r.display_endpoint || (r.probe ? r.probe.url : r.endpoint);
  // Endpoint URLs are shown as plain text, never as links.
  const plain = (url, text) => esc(text || url);
  const typeTag = (r) => r.type === 'service-catalogue'
    ? '<span class="kd-type svc">Service</span>' : '<span class="kd-type rp">Research Product</span>';

  function catalogueTable(list, withServices, withRepos) {
    const repoCell = (r) => (r.repositories
      ? `<td class="kd-nw"><button type="button" class="svc-open svc-open-sm repo-open" data-repo="${esc(r.id)}" aria-haspopup="dialog" title="List the data providers of this catalogue">${r.repositories.count} ›</button></td>`
      : '<td class="kd-sub">–</td>');
    const svcCell = (r) => (r.inventory
      ? `<td class="kd-nw"><button type="button" class="svc-open svc-open-sm" data-svc="${esc(r.id)}" aria-haspopup="dialog" title="List all the services of this catalogue">${r.inventory.listed} ›</button></td>`
      : '<td class="kd-sub">–</td>');
    return `<table class="kd-table"><thead><tr><th>#</th><th>Catalogue and endpoint</th><th>Contributing node</th>${withServices ? '<th>Services</th>' : ''}${withRepos ? '<th>Data providers</th>' : ''}</tr></thead><tbody>${
      list.map((r, i) => `<tr><td class="kd-i">${i + 1}</td><td><b>${esc(r.name)}</b><div class="kd-url">${plain(endpointOf(r), r.display_endpoint || r.endpoint)}</div></td><td>${esc(r.node_name)}</td>${withServices ? svcCell(r) : ''}${withRepos ? repoCell(r) : ''}</tr>`).join('')
    }</tbody></table>`;
  }

  // The unique-data-providers box is a link to the summary table at the end of
  // the Research Product Catalogues section (#rp-summary), not a pop-up.
  function repoKpi(sum) {
    const t = sum && sum.total;
    if (!t || !t.count) return kpi('k-rp', '–', 'unique data providers');
    return `<a class="kpi kpi-btn k-rp" href="#rp-summary" title="Go to the table Research products: unique data providers">
      <div class="v">${t.count}</div><div class="l">unique data providers · ${plural(t.nodes, 'node')}</div><span class="kpi-more" aria-hidden="true">Table ›</span></a>`;
  }

  function kpiContent(key, data) {
    const rows = data.catalogues;
    const svc = rows.filter((r) => r.type === 'service-catalogue');
    const rp = rows.filter((r) => r.type === 'research-product-catalogue');
    if (key === 'svc') {
      const listed = svc.reduce((n, r) => n + (r.inventory ? r.inventory.listed : 0), 0);
      const read = svc.filter((r) => r.inventory).length;
      return {
        title: `${svc.length} Service Catalogues`,
        sub: `Queried through the EOSC EU Node services API (GET /services). ${listed} services listed in this run, from ${read} of ${svc.length} catalogues; select a number to list them.`,
        body: catalogueTable(svc, true),
      };
    }
    if (key === 'rp') {
      const repos = rp.reduce((n, r) => n + (r.repositories ? r.repositories.count : 0), 0);
      const read = rp.filter((r) => r.repositories).length;
      return {
        title: `${rp.length} Research Product Catalogues`,
        sub: `Queried through OAI-PMH (?verb=Identify) on the base URL. ${repos} data providers found in this run, from ${read} of ${rp.length} catalogues; select a number to list them.`,
        body: catalogueTable(rp, false, true),
      };
    }
    if (key === 'nodes') {
      const nodes = [...new Map(rows.map((r) => [r.node, r.node_name])).entries()].sort((a, b) => a[1].localeCompare(b[1]));
      return {
        title: `${nodes.length} contributing nodes`,
        sub: 'Each node with the catalogues it contributes.',
        body: `<table class="kd-table"><thead><tr><th>#</th><th>Node</th><th>Catalogues</th></tr></thead><tbody>${
          nodes.map(([id, name], i) => {
            const own = rows.filter((r) => r.node === id);
            return `<tr><td class="kd-i">${i + 1}</td><td><b>${esc(name)}</b><div class="kd-sub">${own.length} catalogue${own.length === 1 ? '' : 's'}</div></td><td><ul class="kd-list">${
              own.map((r) => `<li>${typeTag(r)} ${plain(endpointOf(r), r.name)}</li>`).join('')}</ul></td></tr>`;
          }).join('')
        }</tbody></table>`,
      };
    }
    if (key === 'probe') {
      const probed = rows.filter((r) => r.probe);
      const up = probed.filter((r) => r.probe.outcome === 'pass').length;
      const order = (r) => (r.probe.outcome === 'pass' ? 1 : 0); // anything not answering first
      const list = [...probed].sort((a, b) => order(a) - order(b));
      return {
        title: `${up}/${probed.length} endpoints answered the probe`,
        sub: 'One request per endpoint in this run, once more after 30 s if the first failed. Endpoints that did not answer are listed first.',
        body: `<table class="kd-table"><thead><tr><th>#</th><th>Endpoint queried</th><th>Node</th><th>Probe</th></tr></thead><tbody>${
          list.map((r, i) => {
            const p = r.probe;
            const v = verdict(r);
            return `<tr><td class="kd-i">${i + 1}</td><td>${typeTag(r)} <b>${esc(r.name)}</b><div class="kd-url">${plain(p.url)}</div></td><td>${esc(r.node_name)}</td><td><span class="verdict ${v.cls}">${esc(v.text)}</span><div class="kd-sub">${esc(p.summary)}${p.http_status ? ' · HTTP ' + p.http_status : ''} · ${p.seconds}s${again(p)}${retested(r)}</div></td></tr>`;
          }).join('')
        }</tbody></table>`,
      };
    }
    if (key === 'tests') {
      const t = data.tests;
      const order = { failed: 0, skipped: 1, passed: 2 };
      const list = [...t.cases].sort((a, b) => (order[a.outcome] ?? 0) - (order[b.outcome] ?? 0));
      return {
        title: `${t.passed}/${t.total} tests passed`,
        sub: `pytest, same run: ${t.passed} passed, ${t.failed} failed, ${t.skipped} skipped. Failed tests are listed first.`,
        body: `<table class="kd-table"><thead><tr><th>#</th><th>Test</th><th>File</th><th>Outcome</th></tr></thead><tbody>${
          list.map((c, i) => `<tr><td class="kd-i">${i + 1}</td><td><code>${esc(c.name)}</code></td><td class="kd-nw"><code>${esc(c.file.replace(/^tests\./, ''))}.py</code></td><td><span class="td-outcome ${esc(c.outcome)}">${esc(OUTCOME[c.outcome] || c.outcome)}</span></td></tr>`).join('')
        }</tbody></table><p class="td-src">What each test checks: see the <a href="#suite-h">Test suite</a> section below, or the <a href="https://github.com/marioreale/eosc-catalogues-test/blob/main/docs/README.md#the-36-tests" target="_blank" rel="noopener">documentation</a>.</p>`,
      };
    }
    return null;
  }

  function openKpi(key, data, opener) {
    const c = kpiContent(key, data);
    if (!c) return;
    $('#kd-title').textContent = c.title;
    $('#kd-sub').textContent = c.sub;
    $('#kd-body').innerHTML = c.body;
    const dlg = $('#kpi-dialog');
    dlg.returnFocusTo = opener;
    dlg.showModal();
    $('#kd-body').scrollTop = 0;
  }

  function render(data) {
    const rows = data.catalogues;
    const svc = rows.filter((r) => r.type === 'service-catalogue');
    const rp = rows.filter((r) => r.type === 'research-product-catalogue');
    const nodes = [...new Map(rows.map((r) => [r.node, r.node_name])).entries()].sort((a, b) => a[1].localeCompare(b[1]));
    const up = rows.filter((r) => r.probe && r.probe.outcome === 'pass').length;
    const probed = rows.filter((r) => r.probe).length;
    const cfgFail = rows.filter((r) => !r.checks.every((c) => c.passed)).length;
    const t = data.tests;

    const when = new Date(data.generated);
    // Shown in Rome time, CET or CEST in summer; results.json keeps UTC.
    const romeHour = Number(when.toLocaleString('en-GB', { hour: '2-digit', hourCycle: 'h23', timeZone: 'Europe/Rome' }));
    const whenTxt = isNaN(when) ? data.generated : when.toLocaleString('en-GB', { dateStyle: 'long', timeStyle: 'short', timeZone: 'Europe/Rome' }).replace(' at ', ', ') +
      ((romeHour - when.getUTCHours() + 24) % 24 === 2 ? ' CEST' : ' CET');
    const run = data.run_url ? ` · <a href="${esc(data.run_url)}">CI run</a>` : '';
    const commit = data.commit ? ` · commit <a href="https://github.com/marioreale/eosc-catalogues-test/commit/${esc(data.commit)}"><code>${esc(data.commit.slice(0, 7))}</code></a>` : '';
    $('#meta').innerHTML = `Generated ${esc(whenTxt)}`;
    $('#foot-run').innerHTML = `generated ${esc(whenTxt)}${commit}${run}`;

    const nodeBar = '<div class="bar-mini">' + nodes.map(([id], i) => `<i style="background:${BAR_COLORS[i % 3]};width:${100 * rows.filter((r) => r.node === id).length / rows.length}%"></i>`).join('') + '</div>';
    $('#kpis').innerHTML = [
      kpi('k-svc', svc.length, 'Service Catalogues' + (svc.some((r) => r.inventory)
        ? ` · ${svc.reduce((n, r) => n + (r.inventory ? r.inventory.listed : 0), 0)} services` : ''), '', 'svc'),
      kpi('k-rp', rp.length, 'Research Product Catalogues', '', 'rp'),
      repoKpi(data.repository_summary),
      kpi('', nodes.length, 'contributing nodes', nodeBar, 'nodes'),
      kpi(probed && up === probed ? 'k-pass' : 'k-fail', probed ? `${up}/${probed}` : '–', 'endpoints answered the probe', '', probed ? 'probe' : ''),
      t ? kpi(t.failed ? 'k-fail' : 'k-pass', `${t.passed}/${t.total}`, 'tests passed' + (cfgFail ? ` · ${cfgFail} config failures` : ''), '', 'tests')
        : kpi('', '–', 'test suite not included'),
    ].join('');
    $('#kpis').addEventListener('click', (ev) => {
      const b = ev.target.closest('button.kpi-btn');
      if (b) openKpi(b.dataset.kpi, data, b);
    });
    $('#n-svc').textContent = svc.length;
    $('#n-rp').textContent = rp.length;

    rowsById = new Map(rows.map((r) => [r.id, r]));
    $('#cards-svc').innerHTML = svc.map(card).join('') || '<p class="empty">No Service Catalogues configured.</p>';
    renderDomains(svc);
    $('#cards-rp').innerHTML = rp.map(card).join('') || '<p class="empty">No Research Product Catalogues configured.</p>';
    renderRepoSummary(data);

    // node filter
    const filter = $('#node-filter');
    filter.innerHTML = `<button class="chip all" aria-pressed="true" data-node="*">All nodes</button>` +
      nodes.map(([id, name]) => `<button class="chip" aria-pressed="true" data-node="${esc(id)}" style="--node:#ffffff">${esc(name)}</button>`).join('');
    let active = null;
    filter.addEventListener('click', (e) => {
      const b = e.target.closest('button');
      if (!b) return;
      active = b.dataset.node === '*' || active === b.dataset.node ? null : b.dataset.node;
      filter.querySelectorAll('button').forEach((x) => x.setAttribute('aria-pressed', String(!active || x.dataset.node === active || (x.dataset.node === '*' && !active))));
      document.querySelectorAll('.card').forEach((c) => { c.hidden = !!active && c.dataset.node !== active; });
      $('#n-svc').textContent = svc.filter((r) => !active || r.node === active).length;
      $('#n-rp').textContent = rp.filter((r) => !active || r.node === active).length;
    });

    // suite
    if (t) {
      $('#suite-sum').textContent = `${t.passed} passed, ${t.failed} failed, ${t.skipped} skipped, out of ${t.total} tests (pytest, same run).`;
      $('#suite-list').innerHTML = t.cases.map((c, i) => `<li class="${c.outcome}"><button type="button" class="test-btn" data-i="${i}" aria-haspopup="dialog" title="What this test checks"><i aria-hidden="true"></i><span>${esc(c.file.replace(/^tests\./, ''))} · ${esc(c.name)}</span><b class="info" aria-hidden="true">i</b></button></li>`).join('');
      loadDescriptions().then((d) => {
        $('#suite-list').addEventListener('click', (ev) => {
          const b = ev.target.closest('.test-btn');
          if (b) openTest(t.cases[Number(b.dataset.i)], d, b);
        });
      });
    } else {
      $('#suite-sum').textContent = 'The test suite results were not included in this run.';
    }
  }

  // Probe notes: opened from the "Up · note" badge, not shown on the card.
  function openNote(row, opener) {
    const p = row.probe || {};
    $('#nd-n').textContent = row.name;
    $('#nd-endpoint').textContent = row.endpoint;
    $('#nd-list').innerHTML = (p.observations || []).map((o) => `<li>${esc(o)}</li>`).join('');
    const declared = (p.facts || {}).baseURL;
    $('#nd-why-row').hidden = !declared;
    const dlg = $('#note-dialog');
    dlg.returnFocusTo = opener;
    dlg.showModal();
  }
  document.addEventListener('click', (ev) => {
    const b = ev.target.closest('button.verdict-btn');
    if (!b) return;
    const row = rowsById.get(b.dataset.note);
    if (row) openNote(row, b);
  });

  // Configuration-check descriptions (the ticks on each card).
  let rowsById = new Map();
  let checkInfo = null;
  function loadCheckInfo() {
    if (!checkInfo) {
      checkInfo = fetch('check-descriptions.json', { cache: 'no-store' })
        .then((r) => (r.ok ? r.json() : { checks: {} }))
        .catch(() => ({ checks: {} }));
    }
    return checkInfo;
  }
  function openCheck(row, k, d, opener) {
    const c = row.checks[k];
    const key = c.key === 'source' ? 'source:' + row.source : c.key;
    const info = (d.checks || {})[key];
    const dlg = $('#check-dialog');
    $('#cd-n').textContent = `Check ${k + 1} of ${row.checks.length} · ${row.name}`;
    $('#cd-name').textContent = c.label;
    const o = $('#cd-outcome');
    o.textContent = c.passed ? 'Passed' : 'Failed';
    o.className = 'td-outcome ' + (c.passed ? 'passed' : 'failed');
    $('#cd-value-row').hidden = !c.detail;
    $('#cd-value').textContent = c.detail || '';
    $('#cd-passes').textContent = info ? info.passes : 'No description available for this check yet.';
    $('#cd-why-row').hidden = !info;
    $('#cd-why').textContent = info ? info.why : '';
    $('#cd-caveat').hidden = !(info && info.caveat);
    $('#cd-caveat').textContent = (info && info.caveat) || '';
    const tests = (info && info.tests) || [];
    $('#cd-tests-row').hidden = !tests.length;
    $('#cd-tests').innerHTML = tests.map((n) => `<li><code>${esc(n)}</code></li>`).join('');
    dlg.returnFocusTo = opener;
    dlg.showModal();
  }
  document.addEventListener('click', (ev) => {
    const b = ev.target.closest('button.ck');
    if (!b) return;
    const row = rowsById.get(b.dataset.id);
    if (row) loadCheckInfo().then((d) => openCheck(row, Number(b.dataset.k), d, b));
  });

  // Test descriptions, the same as docs/README.md "The 36 tests".
  let descriptions = null;
  function loadDescriptions() {
    if (!descriptions) {
      descriptions = fetch('test-descriptions.json', { cache: 'no-store' })
        .then((r) => (r.ok ? r.json() : { tests: {} }))
        .catch(() => ({ tests: {} }));
    }
    return descriptions;
  }
  function describe(name, d) {
    const all = d.tests || {};
    if (all[name]) return all[name];
    const m = /^([^[]+)\[(.*)\]$/.exec(name); // parametrized: match the case by its message
    if (m) {
      const key = Object.keys(all).find((k) => k.startsWith(m[1] + '[') && m[2].endsWith(k.slice(m[1].length + 1, -1)));
      if (key) return all[key];
    }
    return null;
  }
  function openTest(c, d, opener) {
    const dlg = $('#test-dialog');
    const info = describe(c.name, d);
    $('#td-n').textContent = info ? `Test ${info.n} of ${Object.keys(d.tests || {}).length} · ${info.file}` : c.file.replace(/^tests\./, '') + '.py';
    $('#td-name').textContent = c.name;
    const o = $('#td-outcome');
    o.textContent = OUTCOME[c.outcome] || c.outcome;
    o.className = 'td-outcome ' + c.outcome;
    $('#td-asserts').textContent = info ? info.asserts : 'No description available for this test yet.';
    $('#td-why').textContent = info ? info.why : '';
    $('#td-why-row').hidden = !info;
    $('#td-param').hidden = !(info && /\[/.test(c.name));
    $('#td-param').textContent = d.note || '';
    dlg.returnFocusTo = opener;
    dlg.showModal();
  }
  // "Further details ... here" in the intro opens the static scope pop-up.
  $('#scope-open').addEventListener('click', (ev) => {
    ev.preventDefault();
    const dlg = $('#scope-dialog');
    dlg.returnFocusTo = ev.currentTarget;
    dlg.showModal();
    dlg.querySelector('.sd-body').scrollTop = 0;
  });

  ['test-dialog', 'check-dialog', 'note-dialog', 'kpi-dialog', 'scope-dialog', 'svc-dialog', 'dom-dialog', 'repo-dialog'].forEach((id) => {
    const dlg = document.getElementById(id);
    if (!dlg) return;
    dlg.addEventListener('click', (ev) => { if (ev.target === dlg) dlg.close(); });
    dlg.addEventListener('close', () => { if (dlg.returnFocusTo) dlg.returnFocusTo.focus(); });
  });

  fetch('results.json', { cache: 'no-store' })
    .then((r) => { if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); })
    .then(render)
    .catch((e) => {
      $('#meta').textContent = 'Could not load results.json (' + e.message + ').';
      $('#cards-svc').innerHTML = $('#cards-rp').innerHTML = '<p class="empty">No results available.</p>';
    });
})();
