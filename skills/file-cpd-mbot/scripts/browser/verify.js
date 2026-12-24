// Run on any logged-in portal page. Compares portal entries and attachment hashes with the manifests.
await (async () => {
  const fail = (error) => JSON.stringify({ ok: false, error });
  const load = async (path) => {
    const response = await fetch(path);
    if (!response.ok || new URL(response.url).pathname !== path) throw new Error(`cannot read ${path}. Log in.`);
    return new DOMParser().parseFromString(await response.text(), 'text/html');
  };
  const rows = [];
  try {
    const list = await load('/member/cpd');
    for (const row of list.querySelectorAll('tbody tr')) {
      const link = row.querySelector('a[href*="/member/cpd/view/"]');
      if (!link) continue;
      const id = Number(link.getAttribute('href').split('?')[0].split('/').pop());
      const status = [...row.cells].map((c) => c.textContent.trim().toLowerCase())
        .find((t) => /^(saved|submitted|pending|approved|rejected)/.test(t)) || 'unknown';
      rows.push({ id, status });
    }
    if (!rows.length) return fail('the portal list shows no entries. Check the login and the page.');
    for (const row of rows) {
      const page = await load(`/member/cpd/view/${row.id}`);
      const text = page.body.textContent.replace(/\s+/g, ' ');
      const between = (from, to) => (text.split(from)[1] || '').split(to)[0].trim();
      // The view page shows the seven supporting-document boxes in form value order, 8 to 14.
      const boxes = [...page.querySelectorAll('input[type="checkbox"]')];
      Object.assign(row, {
        page,
        name: between('Name of Programme/Training', 'Name Of Organiser'),
        organiser: between('Name Of Organiser', 'Start Date'),
        start: between('Start Date', 'End Date'),
        end: between('End Date', 'Number of Days'),
        days: Number(between('Number of Days', 'Total CPD Hours Requested')),
        hours: Number(between('Total CPD Hours Requested', 'MBOT Related')),
        field: between('Field Of Technology', 'Type of CPD Activity'),
        category: between('Type of CPD Activity', 'Details of').slice(0, 2),
        description: between('Details of Programme/Training', 'Supporting Documentation'),
        docs: boxes.length === 7 ? boxes.map((b, i) => (b.checked ? String(i + 8) : null)).filter(Boolean) : null,
      });
    }
  } catch (error) {
    return fail(error.message);
  }
  const squash = (s) => String(s).replace(/\s+/g, ' ').trim();
  const problems = [];
  const newIds = [];
  const nowSubmitted = [];
  const matched = new Set();
  for (const entry of P.entries) {
    const found = rows.filter((r) => (entry.id ? r.id === entry.id
      : squash(r.name) === squash(entry.name) && r.start === entry.start));
    if (!found.length) { problems.push(`${entry.folder}: not in portal`); continue; }
    if (found.length > 1) problems.push(`${entry.folder}: ${found.length} portal entries match`);
    const row = found[0];
    found.forEach((r) => matched.add(r.id));
    if (!entry.id) newIds.push(`${entry.folder}=${row.id}`);
    const wrong = [];
    if (squash(row.name) !== squash(entry.name)) wrong.push('name');
    if (squash(row.organiser) !== squash(entry.organiser)) wrong.push('organiser');
    if (row.start !== entry.start || row.end !== entry.end) wrong.push('dates');
    if (row.days !== Number(entry.days)) wrong.push('days');
    if (row.hours !== Number(entry.hours)) wrong.push('hours');
    if (squash(row.field) !== squash(entry.fieldName)) wrong.push('field of technology');
    if (row.category !== entry.category) wrong.push('category');
    if (squash(row.description) !== squash(entry.description)) wrong.push('description');
    if (!row.docs || row.docs.sort().join() !== [...entry.docs].sort().join()) wrong.push('supporting documents');
    if (entry.status === 'saved' && row.status === 'submitted') nowSubmitted.push(row.id);
    else if (entry.status !== 'not_entered' && row.status !== entry.status) wrong.push(`status is ${row.status}`);
    const remote = {};
    try {
      for (const link of row.page.querySelectorAll('a')) {
        const name = link.textContent.trim();
        if (!/\.(pdf|jpe?g|png)$/i.test(name)) continue;
        const response = await fetch(link.getAttribute('href'));
        if (!response.ok) throw new Error('download failed');
        const digest = await crypto.subtle.digest('SHA-256', await response.arrayBuffer());
        remote[name] = [...new Uint8Array(digest)].slice(0, 8).map((b) => b.toString(16).padStart(2, '0')).join('');
      }
    } catch (error) {
      wrong.push('attachments could not be read');
    }
    for (const [name, hash] of Object.entries(entry.files)) {
      if (!remote[name]) wrong.push(`${name} missing`);
      else if (remote[name] !== hash) wrong.push(`${name} differs`);
    }
    for (const name of Object.keys(remote)) if (!entry.files[name]) wrong.push(`${name} is extra`);
    if (wrong.length) problems.push(`${entry.folder}: ${wrong.join(', ')}`);
  }
  const unmanaged = P.partial ? [] : rows.filter((r) => !matched.has(r.id)).map((r) => r.id);
  const ok = !problems.length && !newIds.length && !nowSubmitted.length;
  // javascript_tool cuts long strings, so report a few lines and a count.
  return JSON.stringify({
    ok, token: ok ? P.token : null, at: Date.now(), portal_entries: rows.length,
    new_ids: newIds.slice(0, 8), more_new_ids: Math.max(0, newIds.length - 8),
    now_submitted: nowSubmitted.slice(0, 40),
    problems: problems.slice(0, 4).map((p) => p.slice(0, 110)), more_problems: Math.max(0, problems.length - 4),
    unmanaged: unmanaged.slice(0, 8),
  });
})();
