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

// Each still marks the same instant in the animated sequence. No automatic playback.
const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)');
for (const player of document.querySelectorAll('.merge-player')) {
  const states = player.dataset.states.split(';').map(row => row.split(',').map(Number));
  const button = player.querySelector('button');
  const firstLabel = button.textContent;
  const cars = ['A','B'].map(id => player.querySelector('.car-' + id));
  const duration = 7200;
  let elapsed = 0;
  let frame = 0;
  let last = 0;
  function draw() {
    const progress = Math.min(2, 2 * elapsed / duration);
    const segment = Math.min(1, Math.floor(progress));
    const fraction = progress - segment;
    const [x,y,b] = states[segment].map((value,index) => {
      // The entering car waits for the gap before moving laterally.
      const ratio = index === 1 ? Math.max(0,(fraction-.32)/.68) : fraction;
      return value + (states[segment+1][index]-value)*ratio;
    });
    cars[0].setAttribute('transform', 'translate(' + x + ' ' + y + ')');
    cars[1].setAttribute('transform', 'translate(' + b + ' 44)');
    player.querySelector('output').value = (Math.floor(progress)+1) + ' / 3';
  }
  function tick(time) {
    elapsed = Math.min(duration, elapsed + time - last);
    last = time;
    draw();
    if (elapsed < duration) frame = requestAnimationFrame(tick);
    else { frame = 0; button.textContent = player.dataset.replay; }
  }
  button.addEventListener('click', () => {
    if (frame) {
      cancelAnimationFrame(frame); frame = 0; button.textContent = player.dataset.resume;
    } else {
      if (elapsed >= duration) elapsed = 0;
      last = performance.now(); button.textContent = player.dataset.pause;
      frame = requestAnimationFrame(tick);
    }
  });
  function resetMotion() {
    cancelAnimationFrame(frame); frame = 0; elapsed = 0; draw();
    player.hidden = reducedMotion.matches; button.textContent = firstLabel;
  }
  reducedMotion.addEventListener('change',resetMotion);
  resetMotion();
}
