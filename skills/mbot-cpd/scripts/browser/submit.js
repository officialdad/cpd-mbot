// PERMANENT. Run on /member/cpd. Submits one allowlisted entry, then the page reloads. Repeat until done.
await (async () => {
  if (location.pathname !== '/member/cpd') return 'ERROR: open /member/cpd first';
  const wait = (ms) => new Promise((resolve) => setTimeout(resolve, ms));
  const find = () => [...document.querySelectorAll('tbody tr button')]
    .find((b) => b.textContent.trim() === 'Submit' && P.ids.includes(Number(b.value)));
  let button = find();
  if (!button) {
    // The table pages its rows. Show the longest page and look again.
    const length = document.querySelector('select[name$="_length"]');
    if (length) {
      const sizes = [...length.options].map((o) => Number(o.value));
      length.value = String(sizes.includes(-1) ? -1 : Math.max(...sizes));
      length.dispatchEvent(new Event('change', { bubbles: true }));
      await wait(800);
      button = find();
    }
  }
  if (!button) {
    return JSON.stringify({ submitting: null, note: 'stop. No allowlisted Submit button. Run js verify.' });
  }
  button.click();
  await wait(1200);
  const confirm = [...document.querySelectorAll('button')].find((b) => b.textContent.trim() === 'Yes, submit it!');
  if (!confirm) return 'ERROR: confirm dialog not found. Take a screenshot before any other click.';
  setTimeout(() => confirm.click(), 100);
  return JSON.stringify({ submitting: Number(button.value) });
})();
