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

  // Photo upload drop-zone & preview + live Flask CV analysis
  const input = document.querySelector('#photo-input');
  const dropZone = document.querySelector('#drop-zone');
  const title = document.querySelector('#upload-title');
  const copy = document.querySelector('#upload-copy');
  const icon = document.querySelector('#upload-icon');
  const analyseBtn = document.querySelector('#analyse-submit-btn');
  const uploadForm = document.querySelector('#analyze-upload-form');
  const statusEl = document.querySelector('#upload-status');
  let activePreviewUrl = null;
  let selectedFile = null;

  function showPhoto(file) {
    if (!file || !file.type.startsWith('image/') || !dropZone) return;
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
    if (title) title.textContent = 'Photo ready for analysis';
    if (copy) copy.textContent = 'Click "Analyse my skin tone" below to run facial colour detection.';
    title?.parentElement?.classList.add('preview-content');
    if (analyseBtn) analyseBtn.style.display = 'inline-flex';
  }

  if (input && dropZone) {
    input.addEventListener('change', () => {
      if (input.files && input.files[0]) showPhoto(input.files[0]);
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
        const dt = new DataTransfer();
        dt.items.add(event.dataTransfer.files[0]);
        input.files = dt.files;
        showPhoto(event.dataTransfer.files[0]);
      }
    });
  }

  if (uploadForm) {
    uploadForm.addEventListener('submit', async (event) => {
      event.preventDefault();
      const fileToSend = selectedFile || (input?.files ? input.files[0] : null);
      if (!fileToSend) {
        if (statusEl) statusEl.textContent = 'Please select a photo first.';
        return;
      }

      if (analyseBtn) {
        analyseBtn.disabled = true;
        analyseBtn.textContent = 'Analysing facial zones…';
      }
      if (statusEl) statusEl.textContent = 'Detecting face regions & extracting dominant skin tone…';

      const formData = new FormData();
      formData.append('photo', fileToSend);

      try {
        const resp = await fetch('/api/analyze', { method: 'POST', body: formData });
        const data = await resp.json();
        if (!resp.ok || !data.ok) {
          if (statusEl) statusEl.textContent = data.error || 'Could not analyse this photo.';
          if (analyseBtn) {
            analyseBtn.disabled = false;
            analyseBtn.textContent = 'Analyse my skin tone →';
          }
          return;
        }
        window.location.href = data.redirect_url;
      } catch (err) {
        if (statusEl) statusEl.textContent = 'Network error while analysing photo. Please try again.';
        if (analyseBtn) {
          analyseBtn.disabled = false;
          analyseBtn.textContent = 'Analyse my skin tone →';
        }
      }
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
