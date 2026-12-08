// shadeAI interactive client helpers

document.addEventListener('DOMContentLoaded', () => {
  // Mobile nav toggle
  const toggle = document.querySelector('.menu-toggle');
  const mobileNav = document.querySelector('.mobile-nav');
  if (toggle && mobileNav) {
    toggle.addEventListener('click', () => {
      const open = mobileNav.classList.toggle('open');
      toggle.setAttribute('aria-expanded', String(open));
      toggle.setAttribute('aria-label', open ? 'Close navigation' : 'Open navigation');
    });
    mobileNav.addEventListener('click', (event) => {
      if (event.target.closest('a')) {
        mobileNav.classList.remove('open');
        toggle.setAttribute('aria-expanded', 'false');
      }
    });
  }

  // Dismiss flash messages
  document.querySelectorAll('.flash-close').forEach((btn) => {
    btn.addEventListener('click', () => btn.closest('.flash')?.remove());
  });

  // Photo upload drop-zone & preview + automatic Flask CV analysis
  const input = document.querySelector('#photo-input');
  const dropZone = document.querySelector('#drop-zone');
  const uploadContent = document.querySelector('.upload-content');
  const title = document.querySelector('#upload-title');
  const copy = document.querySelector('#upload-copy');
  const icon = document.querySelector('#upload-icon');
  const analyseBtn = document.querySelector('#analyse-submit-btn');
  const uploadForm = document.querySelector('#analyze-upload-form');
  const statusEl = document.querySelector('#upload-status');
  let activePreviewUrl = null;
  let selectedFile = null;
  let isAnalysing = false;

  function isImageFile(file) {
    if (!file) return false;
    if (file.type && file.type.startsWith('image/')) return true;
    return /\.(jpe?g|png|webp|bmp|gif)$/i.test(file.name || '');
  }

  async function runAnalysis(fileToSend) {
    if (!fileToSend || isAnalysing) return;
    isAnalysing = true;

    if (analyseBtn) {
      analyseBtn.style.display = 'inline-flex';
      analyseBtn.disabled = true;
      analyseBtn.textContent = 'Checking skin tone…';
    }
    if (title) title.textContent = 'Checking your skin tone…';
    if (copy) copy.textContent = 'Locating facial regions & estimating your undertone.';
    if (statusEl) statusEl.textContent = 'Detecting face regions & extracting dominant skin tone…';

    const formData = new FormData();
    formData.append('photo', fileToSend);

    try {
      const resp = await fetch('/api/analyze', { method: 'POST', body: formData });
      const contentType = resp.headers.get('content-type') || '';
      const data = contentType.includes('application/json')
        ? await resp.json()
        : { ok: false, error: `Server returned status ${resp.status}. Please try another photo.` };
      if (!resp.ok || !data.ok) {
        isAnalysing = false;
        if (title) title.textContent = 'Could not analyse photo';
        if (copy) copy.textContent = data.error || 'Please try another front-facing photo.';
        if (statusEl) statusEl.textContent = data.error || 'Could not analyse this photo.';
        if (analyseBtn) {
          analyseBtn.disabled = false;
          analyseBtn.textContent = 'Retry analysis →';
        }
        return;
      }
      if (statusEl) statusEl.textContent = 'Analysis complete! Opening your personalised results…';
      window.location.href = data.redirect_url;
    } catch (err) {
      isAnalysing = false;
      if (statusEl) statusEl.textContent = 'Network error while analysing photo. Please click "Analyse my skin tone" to retry.';
      if (analyseBtn) {
        analyseBtn.disabled = false;
        analyseBtn.textContent = 'Analyse my skin tone →';
      }
    }
  }

  function showPhoto(file, autoSubmit = true) {
    if (!dropZone) return;
    if (!isImageFile(file)) {
      if (statusEl) statusEl.textContent = 'Please choose a JPG, PNG, or WEBP image file.';
      return;
    }
    selectedFile = file;
    if (activePreviewUrl) URL.revokeObjectURL(activePreviewUrl);
    activePreviewUrl = URL.createObjectURL(file);

    dropZone.classList.add('has-preview');
    dropZone.querySelector('.preview-image')?.remove();
    const image = document.createElement('img');
    image.className = 'preview-image';
    image.src = activePreviewUrl;
    image.alt = 'Preview of the selected photo';
    dropZone.prepend(image);

    if (icon) icon.textContent = '✓';
    if (uploadContent) uploadContent.classList.add('preview-content');
    if (analyseBtn) analyseBtn.style.display = 'inline-flex';

    if (autoSubmit) {
      runAnalysis(file);
    } else {
      if (title) title.textContent = 'Photo ready for analysis';
      if (copy) copy.textContent = 'Click "Analyse my skin tone" below to run facial colour detection.';
    }
  }

  if (input && dropZone) {
    input.addEventListener('change', () => {
      if (input.files && input.files[0]) showPhoto(input.files[0], true);
    });
    dropZone.addEventListener('dragover', (event) => {
      event.preventDefault();
      dropZone.classList.add('dragging');
    });
    dropZone.addEventListener('dragleave', () => dropZone.classList.remove('dragging'));
    dropZone.addEventListener('drop', (event) => {
      event.preventDefault();
      dropZone.classList.remove('dragging');
      if (event.dataTransfer?.files?.[0]) {
        const dropped = event.dataTransfer.files[0];
        try {
          const dt = new DataTransfer();
          dt.items.add(dropped);
          input.files = dt.files;
        } catch {
          // Some browsers restrict programmatic input.files assignment; selectedFile handles it
        }
        showPhoto(dropped, true);
      }
    });
  }

  if (uploadForm) {
    uploadForm.addEventListener('submit', (event) => {
      event.preventDefault();
      const fileToSend = selectedFile || (input?.files ? input.files[0] : null);
      if (!fileToSend) {
        if (statusEl) statusEl.textContent = 'Please select a photo first.';
        return;
      }
      runAnalysis(fileToSend);
    });
  }

  // Copy HEX button
  document.querySelectorAll('.js-copy-hex').forEach((btn) => {
    btn.addEventListener('click', async () => {
      const hex = btn.dataset.hex;
      if (!hex) return;
      try {
        await navigator.clipboard.writeText(hex);
        const orig = btn.textContent;
        btn.textContent = 'Copied!';
        setTimeout(() => { btn.textContent = orig; }, 1200);
      } catch {
        // Clipboard fallback ignored
      }
    });
  });

  // Save Colour buttons
  document.querySelectorAll('.js-save-colour').forEach((btn) => {
    btn.addEventListener('click', async () => {
      const payload = {
        name: btn.dataset.name,
        hex: btn.dataset.hex,
        category: btn.dataset.category || 'Core',
        undertone: btn.dataset.undertone || 'Neutral',
        note: btn.dataset.note || '',
      };
      const colSelect = document.querySelector('#active-collection-select');
      if (colSelect && colSelect.value) {
        payload.collection_id = colSelect.value;
      }
      const resp = await fetch('/api/save-colour', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      });
      const data = await resp.json();
      if (resp.status === 401 && data.login_url) {
        window.location.href = data.login_url;
        return;
      }
      if (data.ok) {
        btn.textContent = 'Saved ✓';
        btn.classList.add('button-dark');
        btn.classList.remove('button-outline');
      }
    });
  });

  // Save Outfit buttons
  document.querySelectorAll('.js-save-outfit').forEach((btn) => {
    btn.addEventListener('click', async () => {
      const payload = { outfit_id: btn.dataset.outfitId };
      const colSelect = document.querySelector('#active-collection-select');
      if (colSelect && colSelect.value) {
        payload.collection_id = colSelect.value;
      }
      const resp = await fetch('/api/save-outfit', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      });
      const data = await resp.json();
      if (resp.status === 401 && data.login_url) {
        window.location.href = data.login_url;
        return;
      }
      if (data.ok) {
        btn.textContent = 'Saved ✓';
        btn.classList.add('button-dark');
        btn.classList.remove('button-outline');
      }
    });
  });

  // Remove saved colour / outfit in collections
  document.querySelectorAll('.js-remove-colour').forEach((btn) => {
    btn.addEventListener('click', async () => {
      const id = btn.dataset.id;
      const resp = await fetch(`/api/remove-colour/${id}`, { method: 'POST' });
      const data = await resp.json();
      if (data.ok) btn.closest('.colour-card')?.remove();
    });
  });

  document.querySelectorAll('.js-remove-outfit').forEach((btn) => {
    btn.addEventListener('click', async () => {
      const id = btn.dataset.id;
      const resp = await fetch(`/api/remove-outfit/${id}`, { method: 'POST' });
      const data = await resp.json();
      if (data.ok) btn.closest('.outfit-card')?.remove();
    });
  });

  // Interactive Pairing Preview on /palettes
  const pairingSlots = document.querySelector('#pairing-slots');
  const clearPairingBtn = document.querySelector('#clear-pairing-btn');
  const paired = [];

  function renderPairing() {
    if (!pairingSlots) return;
    if (paired.length === 0) {
      pairingSlots.innerHTML = '<span style="font-size:12px;color:var(--muted);">Click "Pair" on up to 3 shades below to preview how they look side-by-side.</span>';
      return;
    }
    pairingSlots.innerHTML = paired
      .map((item) => `<span class="pairing-chip"><i style="background:${item.hex}"></i><strong>${item.name}</strong><small>${item.hex}</small></span>`)
      .join('');
  }

  document.querySelectorAll('.js-pair-colour').forEach((btn) => {
    btn.addEventListener('click', () => {
      const item = { name: btn.dataset.name, hex: btn.dataset.hex };
      if (paired.some((p) => p.hex === item.hex)) return;
      if (paired.length >= 3) paired.shift();
      paired.push(item);
      renderPairing();
    });
  });

  if (clearPairingBtn) {
    clearPairingBtn.addEventListener('click', () => {
      paired.length = 0;
      renderPairing();
    });
  }
});
