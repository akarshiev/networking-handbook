// Explicit edition links always win. At the site root restore the last choice.
const edition = document.documentElement.lang;
try {
  if (location.pathname.endsWith('/') && localStorage.getItem('handbook-language') === 'en') {
    location.replace('en.html' + location.search + location.hash);
  } else {
    localStorage.setItem('handbook-language', edition);
  }
} catch { /* The edition links also work when storage is unavailable. */ }

const chapters = [...document.querySelectorAll('main h2[id]')];
for (const link of document.querySelectorAll('.languages a')) {
  link.addEventListener('click', () => {
    const chapter = chapters.filter(h => h.getBoundingClientRect().top <= 110).at(-1);
    link.hash = chapter ? chapter.id : '';
  });
}
