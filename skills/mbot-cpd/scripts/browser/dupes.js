// Run before the first fill. Lists portal entries that share a name or start date with a new manifest.
await (async () => {
  const response = await fetch('/member/cpd');
  if (!response.ok || new URL(response.url).pathname !== '/member/cpd') return 'ERROR: not logged in';
  const list = new DOMParser().parseFromString(await response.text(), 'text/html');
  const rows = [...list.querySelectorAll('tbody tr')].filter((r) => r.querySelector('a[href*="/member/cpd/view/"]'));
  const plain = (s) => s.replace(/\s+/g, ' ').toLowerCase();
  const sameName = [];
  const sameDate = [];
  for (const entry of P.entries) {
    for (const row of rows) {
      const id = row.querySelector('a[href*="/member/cpd/view/"]').getAttribute('href').split('?')[0].split('/').pop();
      if (plain(row.textContent).includes(plain(entry.name))) sameName.push(`${entry.folder}=${id}`);
      else if (row.textContent.includes(entry.start)) sameDate.push(`${entry.folder}=${id}`);
    }
  }
  return JSON.stringify({
    portal_entries: rows.length,
    same_name: sameName.slice(0, 8), more_same_name: Math.max(0, sameName.length - 8),
    same_date: sameDate.slice(0, 8), more_same_date: Math.max(0, sameDate.length - 8),
  });
})();
