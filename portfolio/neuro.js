(() => {
  const gallery = document.querySelector('.neuro-gallery');
  const dialog = document.querySelector('#neuro-dialog');
  if (!gallery || !dialog || typeof dialog.showModal !== 'function') return;
  let trigger;
  gallery.addEventListener('click', event => {
    const link = event.target.closest('a[data-neuro-photo]');
    if (!link || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    trigger = link;
    const photo = link.querySelector('img');
    const image = dialog.querySelector('img');
    image.src = link.href;
    image.alt = photo.alt;
    dialog.querySelector('p').textContent = link.closest('figure').querySelector('figcaption').textContent;
    dialog.showModal();
  });
  dialog.addEventListener('click', event => {
    if (event.target !== dialog) return;
    const box = dialog.getBoundingClientRect();
    if (event.clientX < box.left || event.clientX > box.right || event.clientY < box.top || event.clientY > box.bottom) dialog.close();
  });
  dialog.addEventListener('close', () => trigger?.focus({preventScroll: true}));
})();
