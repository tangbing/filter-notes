// Both tools enhance static guides; no analytics, storage or remote requests.
const brewer = document.querySelector('#brewer');
if (brewer) {
  const result = document.querySelector('#size-result');
  const note = document.querySelector('#fit-note');
  const more = document.querySelector('#fit-link');
  const initial = [result.textContent, note.textContent, more.textContent, more.getAttribute('href')];
  function showSize() {
    const option = brewer.selectedOptions[0];
    if (!option.value) {
      [result.textContent, note.textContent, more.textContent, more.href] = initial;
      return;
    }
    const xl = option.value === 'xl';
    result.textContent = option.textContent + ' takes ' + (xl ? 'XL' : 'Standard');
    note.textContent = xl ? 'Choose XL paper or steel. Standard discs are too small.' :
      'The same Standard discs fit the Original, Go and Go Plus.';
    more.textContent = xl ? 'Check XL filter fit' : 'Check Standard filter fit';
    more.href = 'fit.html#' + option.value;
  }
  showSize();
  brewer.addEventListener('change', showSize);
  document.querySelector('#finder').hidden = false;
}

const cost = document.querySelector('#cost');
if (cost) {
  const summary = document.querySelector('#break-even');
  const timing = document.querySelector('#timing');
  const cash = document.querySelector('#cash');
  const format = n => n.toLocaleString('en-US');
  const unit = (n, word) => format(n) + ' ' + word + (n === 1 ? '' : 's');
  function recalculate() {
    const invalid = cost.querySelector('input:invalid');
    if (invalid) {
      summary.textContent = 'Check ' + invalid.labels[0].textContent.toLowerCase() + '.';
      const bounds = invalid.min + ' to ' + Number(invalid.max).toLocaleString('en-US');
      timing.textContent = invalid.step === '.01' ?
        'Enter a price from $0.01 to $9,999 with up to two decimal places.' :
        'Enter a whole number from ' + bounds + '.';
      cash.textContent = '';
      return;
    }
    const value = key => cost.elements.namedItem(key).valueAsNumber;
    const paper = Math.round(value('paper') * 100);
    const metal = Math.round(value('metal') * 100);
    const sheets = value('sheets'), weekly = value('weekly'), stock = value('stock');
    const brews = Math.ceil(metal * sheets / paper);
    const weeks = Math.ceil((stock + brews) / weekly);
    // The first pack that takes total cash spent strictly above the metal price.
    const over = stock + Math.floor(metal / paper) * sheets + 1;
    summary.textContent = unit(brews, 'brew') + ' to cover the disc price';
    const cents = (paper / sheets).toLocaleString('en-US', {maximumFractionDigits: 4});
    timing.textContent = 'Paper costs ' + cents + '¢ per brew. At ' + unit(weekly, 'brew') +
      ' per week, you reach that point in week ' +
      format(weeks) + ' from today' + (stock ? ', using your ' + unit(stock, 'sheet') + ' first.' : '.');
    cash.textContent = 'Buying whole packs instead? Your new paper purchases would cost more than the disc at brew ' +
      format(over) + ' from today.';
  }
  cost.addEventListener('input', recalculate);
  cost.addEventListener('reset', () => setTimeout(recalculate, 0));
  cost.hidden = false;
  recalculate();
}
