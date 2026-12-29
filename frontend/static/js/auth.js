document.addEventListener('DOMContentLoaded', () => {
  const toggleBtn = document.getElementById('togglePassword');
  const pwdInput = document.getElementById('password');
  if (toggleBtn && pwdInput) {
    toggleBtn.addEventListener('click', () => {
      const isHidden = pwdInput.type === 'password';
      pwdInput.type = isHidden ? 'text' : 'password';
      toggleBtn.setAttribute('aria-pressed', String(isHidden));
    });
  }

  const form = document.querySelector('.auth-form') || document.getElementById('loginForm');
  const submitBtn = document.querySelector('.auth-submit-btn') || document.getElementById('loginSubmitBtn');
  if (form && submitBtn) {
    form.addEventListener('submit', (e) => {
      if (!form.checkValidity()) {
        e.preventDefault();
        form.reportValidity();
        return;
      }
      submitBtn.disabled = true;
      const label = submitBtn.querySelector('.btn-label');
      const spinner = submitBtn.querySelector('.btn-spinner');
      if (label) label.classList.add('d-none');
      if (spinner) spinner.classList.remove('d-none');
    });
  }
});
