document.addEventListener('DOMContentLoaded', () => {
  const searchInput = document.getElementById('historySearch');
  const riskFilter = document.getElementById('riskFilter');
  const modeFilter = document.getElementById('modeFilter');
  const resetBtn = document.getElementById('resetHistoryFilters');
  const countLabel = document.getElementById('historyCountLabel');
  const noMatch = document.getElementById('noHistoryMatch');
  const tableRows = document.querySelectorAll('.history-row');
  const mobileCards = document.querySelectorAll('.history-card-item');
  const total = tableRows.length || mobileCards.length;

  if (!searchInput || !total) return;

  const applyFilters = () => {
    const q = searchInput.value.trim().toLowerCase();
    const risk = riskFilter ? riskFilter.value : '';
    const mode = modeFilter ? modeFilter.value : '';
    let visible = 0;

    const matches = (el) => {
      const s = el.getAttribute('data-search') || '';
      const r = el.getAttribute('data-risk') || '';
      const m = el.getAttribute('data-mode') || '';
      return (!q || s.includes(q)) && (!risk || r === risk) && (!mode || m === mode);
    };

    tableRows.forEach((row) => {
      const ok = matches(row);
      row.classList.toggle('d-none', !ok);
      if (ok) visible += 1;
    });

    mobileCards.forEach((card) => {
      card.classList.toggle('d-none', !matches(card));
    });

    if (countLabel) {
      countLabel.textContent = `Showing ${visible} of ${total} ${total === 1 ? 'record' : 'records'}`;
    }
    if (noMatch) {
      noMatch.classList.toggle('d-none', visible > 0);
    }
    if (resetBtn) {
      resetBtn.classList.toggle('d-none', !(q || risk || mode));
    }
  };

  searchInput.addEventListener('input', applyFilters);
  if (riskFilter) riskFilter.addEventListener('change', applyFilters);
  if (modeFilter) modeFilter.addEventListener('change', applyFilters);
  if (resetBtn) {
    resetBtn.addEventListener('click', () => {
      searchInput.value = '';
      if (riskFilter) riskFilter.value = '';
      if (modeFilter) modeFilter.value = '';
      applyFilters();
    });
  }
});
