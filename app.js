(function () {
  'use strict';

  const config = window.CATALOGUE_CONFIG || {};
  const status = document.getElementById('status');

  if (config.siteTitle) {
    document.title = config.siteTitle;
  }

  if (!status) {
    return;
  }

  if (config.useStubData || !config.apiUrl) {
    status.textContent = 'Stub mode: the catalogue is not connected yet. Add the Apps Script URL to config.js and set useStubData to false when ready.';
    return;
  }

  status.textContent = 'The API is configured. The full catalogue interface is still being built.';
})();
