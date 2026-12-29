document.addEventListener('DOMContentLoaded', () => {
  const dropZone = document.getElementById('dropZone');
  const fileInput = document.getElementById('csvFileInput');
  const fileMeta = document.getElementById('fileMeta');
  const form = document.getElementById('datasetUploadForm');
  const submitBtn = document.getElementById('uploadDatasetBtn');

  const updateMeta = (file) => {
    if (!file || !fileMeta) return;
    const kb = (file.size / 1024).toFixed(1);
    fileMeta.textContent = `${file.name} (${kb} KB)`;
    fileMeta.classList.remove('text-muted');
    fileMeta.classList.add('text-dark', 'fw-semibold');
  };

  if (fileInput) {
    fileInput.addEventListener('change', () => {
      if (fileInput.files && fileInput.files[0]) {
        updateMeta(fileInput.files[0]);
      }
    });
  }

  if (dropZone && fileInput) {
    ['dragenter', 'dragover'].forEach((evt) => {
      dropZone.addEventListener(evt, (e) => {
        e.preventDefault();
        dropZone.classList.add('dragover');
      });
    });

    ['dragleave', 'drop'].forEach((evt) => {
      dropZone.addEventListener(evt, (e) => {
        e.preventDefault();
        dropZone.classList.remove('dragover');
      });
    });

    dropZone.addEventListener('drop', (e) => {
      const files = e.dataTransfer?.files;
      if (files && files[0]) {
        fileInput.files = files;
        updateMeta(files[0]);
      }
    });
  }

  if (form && submitBtn) {
    form.addEventListener('submit', (e) => {
      if (!fileInput || !fileInput.files || !fileInput.files.length) {
        e.preventDefault();
        if (fileMeta) {
          fileMeta.textContent = 'Please select a .csv file first.';
          fileMeta.classList.add('text-danger');
        }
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
