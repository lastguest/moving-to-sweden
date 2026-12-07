const form = document.querySelector('#filters');
const {country, house, status, lang} = form.elements;
const languages = {en:'English', it:'Italiano', es:'Español', fr:'Français', de:'Deutsch'};
country.addEventListener('change', () => {
  const local = country.value === 'gb' ? 'en' : country.value;
  const next = lang.value === 'en' ? 'en' : local;
  lang.replaceChildren(...Array.from(new Set([local,'en']), code => new Option(languages[code], code)));
  lang.value = next;
});
form.addEventListener('submit', event => {
  event.preventDefault();
  location.assign([country.value, house.value, status.value, lang.value].join('-') + '.html#guide');
});

const contents = document.querySelector('.toc');
if (matchMedia('(max-width: 700px)').matches) contents.open = false;
