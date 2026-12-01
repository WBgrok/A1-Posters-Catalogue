(function () {
  'use strict';

  const input = document.getElementById('sheet-url');
  const button = document.getElementById('open-sheet');
  const status = document.getElementById('status');

  if (!input || !button || !status) {
    return;
  }

  button.addEventListener('click', function () {
    const value = input.value.trim();

    if (!value) {
      status.textContent = 'Paste the volunteer edit link first.';
      return;
    }

    let url;
    try {
      url = new URL(value);
    } catch (error) {
      status.textContent = 'That does not look like a valid link.';
      return;
    }

    if (url.protocol !== 'https:' || url.hostname !== 'docs.google.com' || !url.pathname.startsWith('/spreadsheets/')) {
      status.textContent = 'Please use an https://docs.google.com/spreadsheets/ edit link.';
      return;
    }

    window.open(url.href, '_blank', 'noopener');
    status.textContent = 'Opened the sheet in a new tab.';
    input.value = '';
  });
})();
