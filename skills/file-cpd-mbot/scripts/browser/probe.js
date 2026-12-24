// Run on any logged-in portal page. Reads form option values and entry counts.
await (async () => {
  const load = async (path) => new DOMParser().parseFromString(await (await fetch(path)).text(), 'text/html');
  const form = await load('/member/cpd/add');
  const options = (name) => [...form.querySelectorAll(`select[name="${name}"] option`)]
    .filter((o) => o.value).map((o) => `${o.value}=${o.textContent.trim().slice(0, 30)}`);
  const list = await load('/member/cpd');
  const rows = [...list.querySelectorAll('tbody tr')].filter((r) => r.querySelector('a[href*="/member/cpd/view/"]'));
  return JSON.stringify({ entries: rows.length, formats: options('cpd_format_id') }).slice(0, 990);
})();
