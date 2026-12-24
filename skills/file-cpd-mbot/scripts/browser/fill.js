// Run on /member/cpd/add or /member/cpd/edit/<id>. Fills the form. Never saves.
await (async () => {
  const wanted = P.id ? `/member/cpd/edit/${P.id}` : '/member/cpd/add';
  if (location.pathname !== wanted) return `ERROR: ${P.folder} needs ${wanted}, this is ${location.pathname}`;
  const anchor = document.querySelector('[name="programme_name"]');
  if (!anchor) return 'ERROR: not on the CPD form';
  const form = anchor.form;
  const notListed = form.querySelector('[name="other"]');
  if (notListed && !notListed.checked) notListed.click();
  const all = (name) => [...form.querySelectorAll(`[name="${name}"]`)];
  const editable = (name) => all(name).find((e) => !e.disabled && e.tagName !== 'SELECT');
  const change = (element) => { if (window.$) window.$(element).trigger('change'); };
  const missing = [];
  const set = (name, value) => {
    const element = editable(name) || all(name).find((e) => !e.disabled);
    if (!element) { missing.push(name); return; }
    element.value = String(value);
    change(element);
    if (element.value !== String(value)) missing.push(name);
  };
  set('programme_name', P.name);
  set('organisation', P.organiser);
  set('start_date', P.start);
  set('end_date', P.end);
  set('number_days', P.days);
  set('requested_hours', P.hours);
  set('cpd_format_id', P.format);
  set('desc', P.description);
  const field = form.querySelector('[name="fieldstudy_id[]"]');
  if (!field) missing.push('fieldstudy_id[]');
  else {
    if (![...field.options].some((o) => o.value === P.field)) field.append(new Option('', P.field));
    [...field.options].forEach((o) => { o.selected = o.value === P.field; });
    change(field);
  }
  form.querySelectorAll('[name="support_docs[]"]').forEach((box) => { box.checked = P.docs.includes(box.value); });
  return JSON.stringify({ filled: missing.length === 0, missing });
})();
