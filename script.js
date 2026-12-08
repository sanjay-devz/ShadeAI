const input = document.querySelector('#photo-input');
const dropZone = document.querySelector('#drop-zone');
const title = document.querySelector('#upload-title');
const copy = document.querySelector('#upload-copy');
const icon = document.querySelector('#upload-icon');
let activePreview;

function showPhoto(file) {
  if (!file || !file.type.startsWith('image/')) return;
  if (activePreview) URL.revokeObjectURL(activePreview);
  activePreview = URL.createObjectURL(file);
  dropZone.classList.add('has-preview');
  dropZone.querySelector('.preview-image')?.remove();
  const image = document.createElement('img');
  image.className = 'preview-image';
  image.src = activePreview;
  image.alt = 'Preview of the selected photo';
  dropZone.prepend(image);
  icon.textContent = '✓';
  title.textContent = 'Your photo is ready';
  copy.textContent = 'Looking good. This is a local preview only.';
  title.parentElement.classList.add('preview-content');
}

input.addEventListener('change', () => showPhoto(input.files[0]));
dropZone.addEventListener('dragover', event => { event.preventDefault(); dropZone.classList.add('dragging'); });
dropZone.addEventListener('dragleave', () => dropZone.classList.remove('dragging'));
dropZone.addEventListener('drop', event => {
  event.preventDefault();
  dropZone.classList.remove('dragging');
  showPhoto(event.dataTransfer.files[0]);
});

const toggle = document.querySelector('.menu-toggle');
const nav = document.createElement('nav');
nav.className = 'mobile-nav';
nav.setAttribute('aria-label', 'Mobile navigation');
nav.innerHTML = '<a href="#how-it-works">How it works</a><a href="#your-palette">Your palette</a><a href="#about">Our approach</a><a href="#try-it">Try the colour finder ↗</a>';
document.querySelector('.site-header').append(nav);
toggle.addEventListener('click', () => {
  const open = nav.classList.toggle('open');
  toggle.setAttribute('aria-expanded', String(open));
  toggle.setAttribute('aria-label', open ? 'Close navigation' : 'Open navigation');
});
nav.addEventListener('click', event => {
  if (event.target.closest('a')) {
    nav.classList.remove('open');
    toggle.setAttribute('aria-expanded', 'false');
    toggle.setAttribute('aria-label', 'Open navigation');
  }
});
