/* Transfers belong to the local companion; this view only observes and starts them. */
(function () {
  'use strict';
  const endpoint = 'http://127.0.0.1:63174/v1';
  const paths = {
    upload: '<path d="M12 16V4m0 0L8 8m4-4 4 4M4.5 15.5v3.3c0 .9.7 1.7 1.7 1.7h11.6c1 0 1.7-.8 1.7-1.7v-3.3"/>',
    download: '<path d="M12 4v12m0 0-4-4m4 4 4-4M4.5 15.5v3.3c0 .9.7 1.7 1.7 1.7h11.6c1 0 1.7-.8 1.7-1.7v-3.3"/>',
    both: '<path d="M8 18V5m0 0L5 8m3-3 3 3M16 6v13m0 0-3-3m3 3 3-3"/>',
    finished: '<circle cx="12" cy="12" r="8.3"/><path d="M12 7v5l3.2 2"/>',
    cloudCheck: '<path d="M7 18.5H5.8A4.3 4.3 0 0 1 5.5 10a6.6 6.6 0 0 1 12.7-1.4A4.6 4.6 0 0 1 18 18.5h-1m-9.2-3 2.4 2.4 4.3-4.5"/>',
    cloudOff: '<path d="M3 3l18 18M7 18.5H5.8A4.3 4.3 0 0 1 5.5 10a6.6 6.6 0 0 1 12.7-1.4 4.6 4.6 0 0 1 1.1 7.3"/>',
    cloudUp: '<path d="M7 18.5H5.8A4.3 4.3 0 0 1 5.5 10a6.6 6.6 0 0 1 12.7-1.4A4.6 4.6 0 0 1 18 18.5h-1M12 20v-8m0 0-3.1 3.1M12 12l3.1 3.1"/>',
    localCheck: '<rect x="3" y="4" width="18" height="14" rx="2"/><path d="M8 21h8m-4-3v3m-3.2-10 2.2 2.2 4.2-4.2"/>',
    localMissing: '<rect x="3" y="4" width="18" height="14" rx="2"/><path d="M8 21h8m-4-3v3M9.5 9.5l5 5m0-5-5 5"/>'
  };
  /* Brand marks for link services (Simple Icons paths, CC0), filled in brand colour
     instead of the shared stroke style the direction arrows use. */
  const brandGlyphs = {
    youtube: { color: '#FF0000', d: 'M23.498 6.186a3.016 3.016 0 0 0-2.122-2.136C19.505 3.545 12 3.545 12 3.545s-7.505 0-9.377.505A3.017 3.017 0 0 0 .502 6.186C0 8.07 0 12 0 12s0 3.93.502 5.814a3.016 3.016 0 0 0 2.122 2.136c1.871.505 9.376.505 9.376.505s7.505 0 9.377-.505a3.015 3.015 0 0 0 2.122-2.136C24 15.93 24 12 24 12s0-3.93-.502-5.814zM9.545 15.568V8.432L15.818 12l-6.273 3.568z' },
    drive: { color: '#34A853', d: 'M12.01 1.485c-2.082 0-3.754.02-3.743.047.01.02 1.708 3.001 3.774 6.62l3.76 6.574h3.76c2.081 0 3.753-.02 3.742-.047-.005-.02-1.708-3.001-3.775-6.62l-3.76-6.574zm-4.76 1.73a789.828 789.861 0 0 0-3.63 6.319L0 15.868l1.89 3.298 1.885 3.297 3.62-6.335 3.618-6.33-1.88-3.287C8.1 4.704 7.255 3.22 7.25 3.214zm2.259 12.653-.203.348c-.114.198-.96 1.672-1.88 3.287a423.93 423.948 0 0 1-1.698 2.97c-.01.026 3.24.042 7.222.042h7.244l1.796-3.157c.992-1.734 1.85-3.23 1.906-3.323l.104-.167h-7.249z' }
  };
  const glyph = name => brandGlyphs[name]
    ? '<svg viewBox="0 0 24 24" fill="' + brandGlyphs[name].color + '" aria-hidden="true"><path d="' + brandGlyphs[name].d + '"/></svg>'
    : '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + paths[name] + '</svg>';
  async function copyLinkText(text) {
    try { await navigator.clipboard.writeText(text); return true; } catch (error) {
      try {
        const area = document.createElement('textarea');
        area.value = text;
        area.style.position = 'fixed';
        area.style.opacity = '0';
        document.body.appendChild(area);
        area.select();
        const ok = document.execCommand('copy');
        area.remove();
        return ok;
      } catch (ignored) { return false; }
    }
  }
  let token = '', connected = false, transfers = [], retrying = [], files = [], online = {}, session = null, source = 'library', lastCloudAt = 0;
  const $ = id => document.getElementById(id);
  /* A refusal from below the view (CSRF, a proxy, a 500) arrives as HTML; naming the
     HTTP status beats surfacing the JSON parser's complaint about `<!DOCTYPE`. */
  const json = (url, options) => fetch(url, Object.assign({ cache: 'no-store' }, options || {})).then(async response => {
    const text = await response.text();
    let data = null;
    try { data = text ? JSON.parse(text) : null; } catch (_) { data = null; }
    if (!response.ok) throw Error((data && data.error) || ('Transfer unavailable (HTTP ' + response.status + ')'));
    if (!data) throw Error('Transfer unavailable');
    return data;
  });
  const local = (path, options) => json(endpoint + path, Object.assign({ mode: 'cors' }, options || {}));
  const write = (path, method, body) => local(path, { method, headers: { 'Content-Type': 'application/json', 'X-GKPS-Media-Token': token }, body: body === undefined ? undefined : JSON.stringify(body) });
  const csrf = () => (document.cookie.match(/(?:^|; )csrftoken=([^;]*)/) || [])[1] || '';
  const post = (url, body) => json(url, {
    method: 'POST', credentials: 'same-origin', body: body === undefined ? undefined : JSON.stringify(body),
    headers: Object.assign({ 'X-CSRFToken': decodeURIComponent(csrf()) }, body === undefined ? {} : { 'Content-Type': 'application/json' })
  });
  function close(dialog) {
    if (!dialog.open) return;
    if (matchMedia('(prefers-reduced-motion: reduce)').matches) return dialog.close();
    dialog.classList.add('closing');
    setTimeout(() => { dialog.close(); dialog.classList.remove('closing'); }, 150);
  }
  /* The ladder's order first, then active-first and newest finished: the companion's own order lifts every
     active row above every finished one, so an upload started days ago would print LAST 7 DAYS above
     LAST 24 HOURS (spec 146, D4). */
  function byAge(rows) {
    const buckets = window.gkpsAgeBuckets, ladder = buckets.TRANSFER_BUCKETS.map(bucket => bucket.key);
    return rows.slice().sort((a, b) => {
      const ra = ladder.indexOf(buckets.transferKey(a)), rb = ladder.indexOf(buckets.transferKey(b));
      if (ra !== rb) return ra - rb;
      const activeA = a.status === 'active' ? 0 : 1, activeB = b.status === 'active' ? 0 : 1;
      if (activeA !== activeB) return activeA - activeB;
      const endedA = Date.parse(a.ended_at || a.started_at) || 0, endedB = Date.parse(b.ended_at || b.started_at) || 0;
      if (endedA !== endedB) return endedB - endedA;
      return (b.id || 0) - (a.id || 0);
    });
  }
  function renderTransfers() {
    const button = $('mediaTransferRail'), host = $('mediaTransfersList');
    if (!button || !host) return;
    const active = transfers.filter(t => t.status === 'active');
    if (active.length && !session) session = { started: Date.now(), seen: new Set(), viewed: false };
    if (session) transfers.filter(t => t.status !== 'active' && Date.parse(t.ended_at) >= session.started).forEach(t => session.seen.add(t.id));
    const visible = active.length || session && !session.viewed;
    button.hidden = !visible || !connected;
    if (visible) {
      const kind = active.length ? (active.every(t => t.direction === 'upload') ? 'upload' : active.every(t => t.direction === 'download') ? 'download' : 'both') : 'finished';
      $('mediaTransferRailIcon').innerHTML = glyph(kind);
      $('mediaTransferRailDot').dataset.state = active.length ? 'active' : transfers.some(t => session.seen.has(t.id) && t.status !== 'completed') ? 'failed' : 'completed';
      button.title = active.length ? 'Transfer progress' : 'Recent transfers';
    }
    const shown = source === 'rail' && active.length ? active : transfers;
    host.replaceChildren();
    if (!connected) { const p = document.createElement('p'); p.className = 'media-transfers__empty'; p.textContent = 'Local library unavailable on this computer.'; host.append(p); return; }
    if (!shown.length) { const p = document.createElement('p'); p.className = 'media-transfers__empty'; p.textContent = 'No transfers yet.'; host.append(p); return; }
    let separated = false;
    const draw = t => {
      if (source === 'rail' && !active.length && session && !session.seen.has(t.id) && !separated) {
        const divider = document.createElement('hr'); divider.className = 'media-transfers__divider'; host.append(divider); separated = true;
      }
      const row = document.createElement('div'); row.className = 'media-transfers__row';
      row.title = t.error || '';
      const mark = document.createElement('span'); mark.className = 'media-transfers__mark';
      mark.innerHTML = glyph(t.service === 'YouTube' ? 'youtube' : t.service === 'Google Drive' ? 'drive' : t.direction);
      const main = document.createElement('div'); main.className = 'media-transfers__main';
      const name = document.createElement('strong'); name.textContent = t.name; main.append(name);
      const state = document.createElement('span');
      state.textContent = t.status === 'active'
        ? (t.size > 0 ? Math.min(100, Math.round(100 * t.bytes_done / t.size)) + '%' : (window.gkpsFormatSize ? window.gkpsFormatSize(t.bytes_done || 0) : (t.bytes_done || 0) + ' B'))
        : t.status === 'completed' ? 'Completed' : t.status === 'cancelled' ? 'Cancelled' : (t.error ? 'Failed — ' + t.error : 'Failed');
      main.append(state);
      if (t.source_url) {
        const source = document.createElement('button');
        source.type = 'button';
        source.className = 'media-transfers__source media-transfers__source-button';
        const labelText = (t.service ? t.service + ' · ' : '') + t.source_url;
        source.textContent = labelText;
        source.title = t.source_url;
        source.setAttribute('aria-label', 'Copy link: ' + t.source_url);
        source.addEventListener('click', async function () {
          const ok = await copyLinkText(t.source_url);
          source.disabled = true;
          source.textContent = ok ? 'Copied to clipboard' : 'Copy failed — the link is in the tooltip';
          clearTimeout(source._copyTimer);
          source._copyTimer = setTimeout(function () {
            source.textContent = labelText;
            source.disabled = false;
          }, 1600);
        });
        main.append(source);
      }
      row.append(mark, main);
      if (t.status === 'active' && !t.automatic) {
        const stop = document.createElement('button');
        stop.type = 'button';
        stop.className = 'media-transfers__stop';
        stop.textContent = '×';
        stop.title = t.direction === 'upload' ? 'Stop upload' : 'Stop download';
        stop.setAttribute('aria-label', stop.title + ' of ' + t.name);
        stop.addEventListener('click', function () {
          stop.disabled = true;
          write('/transfers/' + t.id, 'DELETE').then(poll).catch(function () { stop.disabled = false; });
        });
        row.append(stop);
      }
      host.append(row);
    };
    /* The rail is a progress popover, not the history: it keeps its active rows and its seen divider and
       draws no age heading (spec 146, FR-014). */
    if (source === 'rail') { shown.forEach(draw); return; }
    window.gkpsAgeBuckets.group(byAge(shown), t => window.gkpsAgeBuckets.transferKey(t), window.gkpsAgeBuckets.TRANSFER_BUCKETS).forEach(bucket => {
      const head = document.createElement('h3'); head.className = 'media-transfers__group'; head.dataset.bucket = bucket.key; head.textContent = bucket.label; host.append(head);
      bucket.rows.forEach(draw);
    });
  }
  function renderService() {
    const dialog = $('serviceMediaDialog'); if (!dialog) return;
    dialog.querySelectorAll('[data-media-sha]').forEach(row => {
      if (window.gkpsMediaIcon) row.querySelector('.service-media__icon').innerHTML = window.gkpsMediaIcon(row.dataset.mediaFamily);
      const sha = row.dataset.mediaSha;
      const file = files.find(f => f.sha256 === sha), job = transfers.find(t => t.sha256 === sha && t.direction === 'download' && t.status === 'active');
      const onlineAt = online[sha], localState = row.querySelector('[data-local-state]'), cloudState = row.querySelector('[data-online-state]'), action = row.querySelector('[data-download-action]');
      localState.innerHTML = connected ? glyph(file ? 'localCheck' : 'localMissing') : '−'; localState.title = !connected ? 'Local library unavailable' : file ? 'On this computer' : 'Missing on this computer';
      localState.setAttribute('role', 'img'); localState.setAttribute('aria-label', localState.title);
      cloudState.innerHTML = glyph(onlineAt ? 'cloudCheck' : 'cloudOff'); cloudState.title = onlineAt ? 'Available online' : 'Unavailable online';
      cloudState.setAttribute('role', 'img'); cloudState.setAttribute('aria-label', cloudState.title);
      localState.classList.toggle('is-missing', connected && !file);
      localState.classList.toggle('is-unavailable', !connected);
      cloudState.classList.toggle('is-offline', !onlineAt);
      action.replaceChildren();
      if (job) {
        const progress = document.createElement(job.automatic ? 'span' : 'button'); progress.className = 'media-handoff__ring'; progress.style.setProperty('--progress', (100 * job.bytes_done / Math.max(1, job.size)) + '%'); progress.textContent = job.automatic ? '↓' : '×'; progress.title = job.automatic ? 'Automatic download' : 'Cancel download';
        if (job.automatic) { progress.setAttribute('role', 'progressbar'); progress.setAttribute('aria-label', 'Download progress'); progress.setAttribute('aria-valuemin', '0'); progress.setAttribute('aria-valuemax', '100'); progress.setAttribute('aria-valuenow', String(Math.round(100 * job.bytes_done / Math.max(1, job.size)))); }
        else { progress.type = 'button'; progress.setAttribute('aria-label', 'Cancel download, ' + Math.round(100 * job.bytes_done / Math.max(1, job.size)) + '% complete'); }
        if (!job.automatic) progress.addEventListener('click', () => write('/transfers/' + job.id, 'DELETE').then(poll));
        action.append(progress);
      } else if (retrying.some(task => task.sha256 === sha)) {
        const retry = document.createElement('span'); retry.className = 'media-handoff__retry'; retry.textContent = '↻'; retry.title = 'Retrying automatic download'; retry.setAttribute('aria-label', 'Retrying automatic download'); action.append(retry);
      } else if (connected && !file && onlineAt && row.dataset.mediaPast === 'true') {
        const button = document.createElement('button'); button.type = 'button'; button.className = 'media-handoff__action'; button.innerHTML = glyph('download'); button.title = 'Download'; button.setAttribute('aria-label', 'Download file');
        button.addEventListener('click', () => download(sha, false)); action.append(button);
      }
    });
  }
  function render() { renderTransfers(); renderService(); document.dispatchEvent(new CustomEvent('media:status', { detail: { transfers, online, files } })); }
  async function poll() {
    let uploadJustFinished = false;
    try {
      const status = await local('/status'); token = status.write_token;
      const [jobs, inventory] = await Promise.all([local('/transfers'), local('/files')]);
      const hadActiveUpload = transfers.some(t => t.direction === 'upload' && t.status === 'active');
      connected = true; transfers = jobs.transfers || []; retrying = jobs.retrying || []; files = inventory.files || [];
      uploadJustFinished = hadActiveUpload && !transfers.some(t => t.direction === 'upload' && t.status === 'active');
    } catch (_) { connected = false; token = ''; files = []; }
    if (uploadJustFinished || Date.now() - lastCloudAt > 60000) {
      try { online = (await json('/media-library/cloud/status/')).online || {}; lastCloudAt = Date.now(); } catch (_) { /* Keep the last known status until the next check. */ }
    }
    render();
  }
  async function download(sha, automatic, eligibleUntil) {
    if (!token) await poll();
    const permission = await json('/media-library/cloud/' + sha + '/download/');
    await write('/transfers', 'POST', Object.assign({ direction: 'download', automatic, eligible_until: eligibleUntil }, permission));
    poll();
  }
  async function reconcile() {
    try {
      await poll(); if (!token) return;
      const manifest = await json('/media-library/cloud/manifest/');
      await write('/auto-downloads/sync', 'POST', { hashes: (manifest.files || []).map(file => file.sha256) });
      for (const file of manifest.files || []) {
        if (!files.some(localFile => localFile.sha256 === file.sha256) && !retrying.some(task => task.sha256 === file.sha256)) await download(file.sha256, true, file.eligible_until);
      }
    } catch (_) { /* Retry on the next poll/reconnect. */ }
  }
  async function share(sha, file) {
    if (!token) await poll();
    /* The file's own metadata lets the server register a local file it has never
       seen (spec 285); a registered identity simply agrees with it. */
    const permission = await post('/media-library/cloud/' + sha + '/begin/',
      file ? { sha256: sha, size: file.size, family: file.family, name: file.name } : undefined);
    /* spec 321: answer what the share started — {online: true} when the file is
       already online, else the transfer's job id — so the row can show its ring
       until the transfer appears. */
    if (permission.online) { lastCloudAt = 0; poll(); return { online: true }; }
    const started = await write('/transfers', 'POST', Object.assign({ direction: 'upload' }, permission));
    lastCloudAt = 0;
    poll();
    return { jobId: started && started.job_id };
  }
  function open(sourceName) {
    source = sourceName; const dialog = $('mediaTransfersDialog'); if (!dialog) return;
    renderTransfers(); dialog.showModal();
    if (sourceName === 'rail' && session && !transfers.some(t => t.status === 'active')) {
      session.viewed = true;
      dialog.addEventListener('close', () => { session = null; renderTransfers(); }, { once: true });
    }
  }
  document.addEventListener('click', event => {
    if (event.target.closest('#mediaTransferRail')) open('rail');
    if (event.target.closest('#mediaTransfersButton')) open('library');
    if (event.target.closest('#serviceMediaButton')) { renderService(); $('serviceMediaDialog').showModal(); }
    if (event.target.closest('[data-transfer-close]')) close(event.target.closest('dialog'));
  });
  document.addEventListener('click', event => {
    if (event.target.matches('#mediaTransfersDialog, #serviceMediaDialog')) close(event.target);
  });
  document.addEventListener('cancel', event => {
    if (event.target.matches('#mediaTransfersDialog, #serviceMediaDialog')) { event.preventDefault(); close(event.target); }
  }, true);
  window.gkpsMediaHandoff = { share, download, poll, open, glyph, getState: () => ({ transfers, online, files }) };
  document.addEventListener('shell:page', () => { setTimeout(() => { renderService(); reconcile(); }, 0); });
  reconcile(); setInterval(poll, 2000); setInterval(reconcile, 60000);
})();
