const picker = document.querySelector('#guide-picker');
picker.hidden = false;
picker.addEventListener('submit', event => {
  event.preventDefault();
  const choices = new FormData(picker);
  const route = [picker.dataset.origin, choices.get('house'), choices.get('status'), document.documentElement.lang];
  location.assign(route.join('-') + '.html');
});
