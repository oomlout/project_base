const cards = Array.from(document.querySelectorAll('article'));
const buttons = document.querySelectorAll('[data-mode]');
let mode = "Helpers";
function filter(){
  const terms = document.querySelector('#find').value.toLowerCase().trim().split(/\s+/);
  const category = document.querySelector('#category').value;
  let count = 0;
  for(const card of cards){
    card.hidden = (category && card.dataset.category !== category) ||
                  !terms.every(w => card.dataset.text.includes(w));
    if(!card.hidden) count++;
    for(const pane of card.querySelectorAll('[data-pane]')){
      pane.hidden = !pane.dataset.pane.split(' ').includes(mode);
    }
  }
  document.querySelector('#count').textContent = count + " of " + cards.length;
}
if(document.querySelector('#find')){
  for(const button of buttons) button.onclick = () => {
    mode = button.dataset.mode;
    for(const other of buttons){
      other.classList.toggle('active', other === button);
      other.setAttribute('aria-pressed', String(other === button));
    }
    filter();
  };
  document.querySelector('#find').oninput = filter;
  document.querySelector('#category').onchange = filter;
  filter();
}
for(const button of document.querySelectorAll('[data-copy]')){
  button.onclick = async () => {
    const source = button.nextElementSibling;
    try {
      await navigator.clipboard.writeText(source.textContent);
      button.textContent = 'Copied';
    } catch {
      source.hidden = false;
      const range = document.createRange();
      range.selectNodeContents(source);
      window.getSelection().removeAllRanges();
      window.getSelection().addRange(range);
      button.textContent = 'Selected · press Ctrl+C';
    }
  };
}
