// Run after fill.js and file_upload. Clicks SAVE only when the form matches the manifest.
await (async () => {
  const wanted = P.id ? `/member/cpd/edit/${P.id}` : '/member/cpd/add';
  if (location.pathname !== wanted) return `ERROR: ${P.folder} needs ${wanted}, this is ${location.pathname}`;
  const anchor = document.querySelector('[name="programme_name"]');
  if (!anchor) return 'ERROR: not on the CPD form';
  const form = anchor.form;
  const values = (name) => [...form.querySelectorAll(`[name="${name}"]`)].filter((e) => !e.disabled).map((e) => e.value);
  const wrong = [];
  const expect = {
    programme_name: P.name, organisation: P.organiser, start_date: P.start, end_date: P.end,
    number_days: P.days, requested_hours: P.hours, cpd_format_id: P.format, desc: P.description,
  };
  for (const [name, value] of Object.entries(expect)) {
    const found = values(name).some((v) => v === String(value) || (v !== '' && Number(v) === Number(value)));
    if (!found) wrong.push(name);
  }
  const input = form.querySelector('input[type="file"]');
  const chosen = input ? [...input.files].map((f) => f.name).sort() : [];
  if (chosen.join('/') !== [...P.upload].sort().join('/')) wrong.push(`file input holds [${chosen}]`);
  const existing = [...form.querySelectorAll('[name="existing_file[]"]')].map((box) => ({
    box, label: (box.closest('label') || box.parentElement).textContent.trim(),
  }));
  const kept = existing.filter((e) => !P.upload.includes(e.label)).map((e) => e.label);
  for (const name of Object.keys(P.files)) {
    if (!P.upload.includes(name) && !kept.includes(name)) wrong.push(`${name} is neither attached nor uploaded`);
  }
  const button = [...form.querySelectorAll('[type="submit"]')]
    .find((b) => b.textContent.trim() === 'SAVE' && b.value === '0');
  if (!button) wrong.push('SAVE button not found');
  if (!P.id) {
    const response = await fetch('/member/cpd');
    if (!response.ok || new URL(response.url).pathname !== '/member/cpd') return 'ERROR: cannot read the portal list';
    const list = new DOMParser().parseFromString(await response.text(), 'text/html');
    const plain = (s) => s.replace(/\s+/g, ' ').toLowerCase();
    const repeat = [...list.querySelectorAll('tbody tr')]
      .some((r) => plain(r.textContent).includes(plain(P.name)) && r.textContent.includes(P.start));
    if (repeat) wrong.push('the portal already holds this name and start date');
  }
  if (wrong.length) return JSON.stringify({ saving: false, wrong }).slice(0, 990);
  // A ticked existing file stays. Untick only a file that this upload replaces.
  existing.forEach((e) => { e.box.checked = !P.upload.includes(e.label); });
  setTimeout(() => button.click(), 100);
  return JSON.stringify({ saving: true, activity: P.folder });
})();
