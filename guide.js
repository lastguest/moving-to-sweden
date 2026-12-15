// Store check marks on this device. Keep the route and search context in this tab.
(() => {
  const one = selector => document.querySelector(selector);
  const namespace = 'moving-to-sweden:';
  function load(key, persistent = false) {
    try {
      const storage = persistent ? localStorage : sessionStorage;
      return JSON.parse(storage.getItem(namespace + key));
    } catch { return null; }
  }
  function save(key, value, persistent = false) {
    try {
      const storage = persistent ? localStorage : sessionStorage;
      if (value === null) storage.removeItem(namespace + key);
      else storage.setItem(namespace + key, JSON.stringify(value));
      return true;
    } catch { return false; }
  }

  const file = location.pathname.split('/').pop() || 'index.html';
  const route = /^it-(solo|couple|family)-(choose|eu|nordic|ch|other|uk|wa)-it\.html$/;
  const myList = one('.my-list');
  const tasks = [...document.querySelectorAll('input[data-task]')];
  const saved = one('#saved');
  const reset = one('#reset');
  function restoreProfile() {
    if (tasks.length) save('route', file);
    const profile = load('route');
    if (!tasks.length && route.test(profile)) myList.href = profile + '#tasks';
    const resume = one('.topics .resume');
    if (resume) resume.href = myList.href;
  }

  function progress() {
    for (const stage of document.querySelectorAll('.stage')) {
      const count = stage.querySelectorAll('input:checked').length;
      stage.querySelector('.progress').textContent = count + ' / ' + stage.querySelectorAll('input').length;
    }
  }
  function restoreTasks() {
    if (!tasks.length) return;
    const marks = load('tasks', true);
    if (Array.isArray(marks)) {
      for (const task of tasks) task.checked = marks.includes(task.dataset.task);
    }
    progress();
  }
  if (tasks.length) {
    reset.hidden = false;
    for (const task of tasks) task.addEventListener('change', () => {
      const stored = load('tasks', true);
      const marks = new Set(Array.isArray(stored) ? stored : []);
      if (task.checked) marks.add(task.dataset.task);
      else marks.delete(task.dataset.task);
      saved.textContent = save('tasks', [...marks], true)
        ? 'Spunte salvate su questo dispositivo.' : 'Spunte valide solo su questa pagina.';
      progress();
    });
    reset.addEventListener('click', () => {
      if (!confirm('Azzerare le spunte di tutti i percorsi su questo dispositivo?')) return;
      for (const task of tasks) task.checked = false;
      saved.textContent = save('tasks', [], true) ? 'Spunte azzerate.' : 'Spunte azzerate solo su questa pagina.';
      progress();
    });
  }
  restoreProfile();
  restoreTasks();
  window.addEventListener('pageshow', () => { restoreProfile(); restoreTasks(); });
  window.addEventListener('storage', restoreTasks);

  const share = one('.share');
  if (share) {
    const original = share.href;
    const update = () => {
      const target = location.hash.slice(1);
      share.href = original + (target && document.getElementById(target) ? encodeURIComponent('#' + target) : '');
    };
    update();
    window.addEventListener('hashchange', update);
  }

  const directory = one('.directory');
  if (directory && matchMedia('(min-width: 861px)').matches) directory.open = true;
  const dialog = one('dialog');
  const groups = [...document.querySelectorAll('.groups details')];
  const input = one('#lookup');
  const lookup = one('.lookup');
  const results = one('.results');
  const clear = lookup.querySelector('button');
  const status = lookup.querySelector('[role=status]');
  const topics = one('.front .topics');
  const open = one('.open-search');
  if (typeof guideIndex === 'undefined' || typeof createSearch !== 'function') return;
  const search = createSearch(guideIndex);

  function render() {
    const query = input.value.trim();
    if (topics) topics.hidden = !!query;
    clear.hidden = !input.value;
    results.hidden = !query;
    results.replaceChildren();
    status.textContent = '';
    if (!query) return;
    const matches = search(query);
    if (!matches.length) {
      status.textContent = searchMessage(query);
      const button = document.createElement('button');
      button.type = 'button';
      button.className = 'show-topics';
      button.textContent = dialog ? 'Prova un’altra ricerca' : 'Mostra tutti gli argomenti';
      button.addEventListener('click', clearSearch);
      results.append(button);
      return;
    }
    status.textContent = matches.length === 1 ? '1 risultato' : matches.length + ' risultati';
    for (const entry of matches) {
      const row = document.createElement('a');
      row.href = entry.id === 'checklist' ? myList.href : entry.href;
      row.textContent = entry.title;
      const group = document.createElement('small');
      group.textContent = entry.group;
      row.append(group);
      results.append(row);
    }
  }

  function clearSearch() {
    input.value = '';
    render();
    input.focus();
  }
  function openSearch() {
    if (dialog) dialog.showModal();
    else one('#argomenti').scrollIntoView();
    input.focus({preventScroll: true});
  }
  lookup.hidden = false;
  open.hidden = false;
  open.addEventListener('click', openSearch);
  one('.mast a[href="#argomenti"]')?.addEventListener('click', () => {
    input.value = '';
    render();
  });
  one('.choices a[href="#argomenti"]')?.addEventListener('click', e => {
    e.preventDefault();
    openSearch();
  });
  clear.addEventListener('click', clearSearch);
  input.addEventListener('input', render);
  document.addEventListener('keydown', event => {
    if (event.isComposing || !(lookup.contains(event.target) || results.contains(event.target))) return;
    if (event.key === 'Escape' && input.value) {
      event.preventDefault();
      clearSearch();
    } else if (event.key === 'Enter' && event.target === input) {
      event.preventDefault();
      results.querySelector('a, button')?.focus();
    }
  });

  // Save only the departing view. Native Back and explicit return links use it.
  function snapshot() {
    return {file, hash: location.hash, query: dialog && !dialog.open ? '' : input.value, modal: !!dialog?.open,
      groups: groups.map(group => group.open), menu: !!directory?.open,
      top: scrollY, offset: dialog?.scrollTop || 0};
  }
  function restore(state) {
    if (!state || state.file !== file) return;
    if (directory) directory.open = state.menu;
    groups.forEach((group, i) => { group.open = !!state.groups[i]; });
    input.value = state.query;
    render();
    if (state.modal && dialog && !dialog.open) dialog.showModal();
    requestAnimationFrame(() => {
      scrollTo(0, state.top);
      if (dialog) dialog.scrollTop = state.offset;
    });
  }

  const pending = load('next');
  save('next', null);
  const incoming = pending?.to === file ? pending : null;
  const back = one('.return-link');
  const origin = incoming?.from || history.state?.origin;
  if (incoming?.from) {
    history.replaceState({...history.state, origin, list: incoming.list}, '');
  }
  if (back && origin && /^[a-z0-9-]+\.html$/.test(origin.file)) {
    back.href = origin.file + origin.hash;
    back.textContent = origin.query ? '← Torna ai risultati'
      : history.state?.list ? '← Torna alla checklist' : '← Torna all’indice';
    back.hidden = false;
  }
  document.addEventListener('click', event => {
    const a = event.target.closest('a');
    if (!a || event.defaultPrevented || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    if (a.origin !== location.origin) return;
    if (dialog?.open && a.pathname === location.pathname) dialog.close();
    if (a.pathname === location.pathname) return;
    const state = snapshot();
    history.replaceState({...history.state, guide: state}, '');
    const to = a.pathname.split('/').pop();
    if (a === back) save('next', {to, restore: origin});
    else if (a.closest('.step, .topics, .results')) {
      save('next', {to, from: state, list: !!a.closest('.step')});
    }
  });
  if (incoming?.restore) restore(incoming.restore);
  else if (performance.getEntriesByType('navigation')[0]?.type === 'back_forward') restore(history.state?.guide);
  window.addEventListener('pageshow', event => {
    if (event.persisted) restore(history.state?.guide);
  });
})();
