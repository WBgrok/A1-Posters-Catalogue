(function () {
  'use strict';

  const config = window.CATALOGUE_CONFIG || {};
  const form = document.getElementById('pin-form');
  const pinInput = document.getElementById('pin');
  const status = document.getElementById('status');

  if (!form || !pinInput || !status) {
    return;
  }

  form.addEventListener('submit', function (event) {
    event.preventDefault();

    const enteredPin = pinInput.value;
    pinInput.value = '';

    if (!enteredPin) {
      status.textContent = 'Enter the volunteer PIN to continue.';
      return;
    }

    if (config.useStubData || !config.apiUrl) {
      status.textContent = 'Stub mode: the volunteer API is not connected yet.';
      return;
    }

    status.textContent = 'The API is configured. The full volunteer interface is still being built.';
  });
})();
