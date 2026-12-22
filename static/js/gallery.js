document.getElementById('year').textContent = new Date().getFullYear();

const lightbox = document.getElementById('lightbox');
const lightboxImg = lightbox.querySelector('.lightbox-img');
const closeBtn = lightbox.querySelector('.lightbox-close');
const images = Array.from(document.querySelectorAll('.gallery-item img'));
let current = -1;

function show(index) {
  current = (index + images.length) % images.length;
  const full = images[current].dataset.full;

  lightbox.classList.add('active', 'loading');
  lightbox.setAttribute('aria-hidden', 'false');
  document.body.style.overflow = 'hidden';

  // miniature tout de suite, puis l'original quand il est chargé
  lightboxImg.src = images[current].src;
  const big = new Image();
  big.onload = () => {
    if (images[current].dataset.full === full) {
      lightboxImg.src = full;
      lightbox.classList.remove('loading');
    }
  };
  big.onerror = () => lightbox.classList.remove('loading');
  big.src = full;
}

function close() {
  lightbox.classList.remove('active', 'loading');
  lightbox.setAttribute('aria-hidden', 'true');
  document.body.style.overflow = '';
  lightboxImg.src = '';
}

images.forEach((img, i) => img.addEventListener('click', () => show(i)));
closeBtn.addEventListener('click', close);
lightbox.addEventListener('click', (e) => { if (e.target === lightbox) close(); });

document.addEventListener('keydown', (e) => {
  if (!lightbox.classList.contains('active')) return;
  if (e.key === 'Escape') close();
  if (e.key === 'ArrowRight') show(current + 1);
  if (e.key === 'ArrowLeft') show(current - 1);
});
