document.addEventListener('DOMContentLoaded', () => {
  const searchInput = document.getElementById('userSearch');
  const countLabel = document.getElementById('userCountLabel');
  const noMatch = document.getElementById('noUserMatch');
  const tableRows = document.querySelectorAll('.user-row');
  const mobileCards = document.querySelectorAll('.user-card-item');
  const total = tableRows.length || mobileCards.length;

  if (!searchInput || !total) return;

  searchInput.addEventListener('input', () => {
    const q = searchInput.value.trim().toLowerCase();
    let visible = 0;

    tableRows.forEach((row) => {
      const match = !q || (row.getAttribute('data-search') || '').includes(q);
      row.classList.toggle('d-none', !match);
      if (match) visible += 1;
    });

    mobileCards.forEach((card) => {
      const match = !q || (card.getAttribute('data-search') || '').includes(q);
      card.classList.toggle('d-none', !match);
    });

    if (countLabel) {
      countLabel.textContent = `Showing ${visible} of ${total} ${total === 1 ? 'user' : 'users'}`;
    }
    if (noMatch) {
      noMatch.classList.toggle('d-none', visible > 0);
    }
  });
});
