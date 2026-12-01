(function () {
  'use strict';

  const config = window.CATALOGUE_CONFIG || {};

  const pinForm = document.getElementById('pin-form');
  const pinInput = document.getElementById('pin');
  const unlockButton = document.getElementById('unlock');
  const status = document.getElementById('status');
  const stockPanel = document.getElementById('stock-panel');
  const posterSearch = document.getElementById('poster-search');
  const refreshStock = document.getElementById('refresh-stock');
  const stockList = document.getElementById('stock-list');

  const sheetInput = document.getElementById('sheet-url');
  const openSheet = document.getElementById('open-sheet');
  const sheetStatus = document.getElementById('sheet-status');

  if (!pinForm || !pinInput || !unlockButton || !status || !stockPanel || !posterSearch || !refreshStock || !stockList) {
    return;
  }

  const state = {
    pin: '',
    posters: []
  };

  function parseCSV(text) {
    const rows = [];
    let row = [];
    let field = '';
    let inQuotes = false;

    for (let index = 0; index < text.length; index += 1) {
      const char = text[index];

      if (inQuotes) {
        if (char === '"') {
          if (text[index + 1] === '"') {
            field += '"';
            index += 1;
          } else {
            inQuotes = false;
          }
        } else {
          field += char;
        }
        continue;
      }

      if (char === '"') {
        inQuotes = true;
      } else if (char === ',') {
        row.push(field);
        field = '';
      } else if (char === '\n' || char === '\r') {
        if (char === '\r' && text[index + 1] === '\n') {
          index += 1;
        }
        row.push(field);
        rows.push(row);
        row = [];
        field = '';
      } else {
        field += char;
      }
    }

    if (field.length > 0 || row.length > 0) {
      row.push(field);
      rows.push(row);
    }

    if (rows.length === 0) {
      return [];
    }

    const headers = rows[0].map(function (header) {
      return header.replace(/^\uFEFF/, '').trim();
    });

    return rows.slice(1).map(function (cells) {
      const record = {};
      headers.forEach(function (header, position) {
        record[header] = (cells[position] || '').trim();
      });
      return record;
    }).filter(function (record) {
      return Object.values(record).some(function (value) {
        return value !== '';
      });
    });
  }

  function quantityOf(value) {
    const number = Number.parseInt(value, 10);
    return Number.isFinite(number) && number > 0 ? number : 0;
  }

  function stickerLabel(record) {
    const colour = record['Sticker Colour'] || '';
    const number = record['Sticker Number'] || '';
    const parts = [colour, number ? (colour ? '#' + number : number) : ''].filter(Boolean);
    return parts.join(' ') || 'P';
  }

  function renderStock() {
    const term = posterSearch.value.trim().toLowerCase();
    stockList.replaceChildren();

    const visible = state.posters.filter(function (poster) {
      if (!term) {
        return true;
      }
      return (poster.title + ' ' + poster.sticker).toLowerCase().includes(term);
    });

    visible.forEach(function (poster) {
      const row = document.createElement('div');
      row.className = 'stock-row';

      const info = document.createElement('div');
      info.className = 'stock-info';

      const title = document.createElement('div');
      title.className = 'stock-title';
      title.textContent = poster.title;

      const meta = document.createElement('div');
      meta.className = 'stock-meta';
      meta.textContent = 'Sticker ' + poster.sticker + ' · Quantity ' + poster.quantity;

      info.appendChild(title);
      info.appendChild(meta);

      const button = document.createElement('button');
      button.type = 'button';
      button.className = 'give-button';
      button.textContent = poster.quantity === 0 ? 'Already given' : 'Give one away';
      button.disabled = poster.quantity === 0;
      button.addEventListener('click', function (event) {
        giveAway(poster, event.currentTarget);
      });

      row.appendChild(info);
      row.appendChild(button);
      stockList.appendChild(row);
    });

    if (visible.length === 0) {
      const empty = document.createElement('p');
      empty.className = 'status';
      empty.textContent = 'No posters match that search.';
      stockList.appendChild(empty);
    }
  }

  async function loadStock() {
    const url = config.dataUrl || config.localFallback;
    if (!url) {
      status.textContent = 'No data URL configured in config.js.';
      return;
    }

    refreshStock.disabled = true;
    try {
      const response = await fetch(url, { cache: 'no-store' });
      if (!response.ok) {
        throw new Error('Request failed with status ' + response.status);
      }
      const records = parseCSV(await response.text());
      state.posters = records.map(function (record) {
        return {
          title: record.Title || '',
          quantity: quantityOf(record.Quantity),
          sticker: stickerLabel(record)
        };
      }).filter(function (poster) {
        return poster.title;
      }).sort(function (a, b) {
        return a.title.localeCompare(b.title);
      });
      renderStock();
      status.textContent = 'Unlocked. ' + state.posters.length + ' posters loaded.';
    } catch (error) {
      status.textContent = 'Could not load stock: ' + error.message;
    } finally {
      refreshStock.disabled = false;
    }
  }

  async function giveAway(poster, button) {
    if (!config.apiUrl) {
      status.textContent = 'No Apps Script URL configured in config.js.';
      return;
    }

    button.disabled = true;
    status.textContent = 'Updating ' + poster.title + '…';

    try {
      const response = await fetch(config.apiUrl, {
        method: 'POST',
        headers: { 'Content-Type': 'text/plain;charset=utf-8' },
        body: JSON.stringify({
          token: state.pin,
          title: poster.title
        })
      });

      const result = await response.json();

      if (!result.ok) {
        status.textContent = 'Could not update: ' + result.error;

        if (result.error === 'Invalid PIN') {
          state.pin = '';
          pinInput.value = '';
          pinForm.hidden = false;
          unlockButton.disabled = false;
          unlockButton.textContent = 'Unlock';
          stockPanel.hidden = true;
        }
        return;
      }

      poster.quantity = result.quantity;
      renderStock();
      status.textContent = 'Done. ' + poster.title + ' is now quantity ' + result.quantity + '.';
    } catch (error) {
      status.textContent = 'Could not update: ' + error.message;
    } finally {
      if (button.isConnected) {
        button.disabled = false;
      }
    }
  }

  pinForm.addEventListener('submit', function (event) {
    event.preventDefault();

    const pin = pinInput.value.trim();
    if (!pin) {
      status.textContent = 'Enter the PIN first.';
      return;
    }

    state.pin = pin;
    pinInput.value = '';
    pinForm.hidden = true;
    stockPanel.hidden = false;
    status.textContent = 'Loading stock…';
    loadStock();
  });

  posterSearch.addEventListener('input', renderStock);
  refreshStock.addEventListener('click', loadStock);

  if (sheetInput && openSheet && sheetStatus) {
    openSheet.addEventListener('click', function () {
      const value = sheetInput.value.trim();

      if (!value) {
        sheetStatus.textContent = 'Paste the volunteer edit link first.';
        return;
      }

      let url;
      try {
        url = new URL(value);
      } catch (error) {
        sheetStatus.textContent = 'That does not look like a valid link.';
        return;
      }

      if (url.protocol !== 'https:' || url.hostname !== 'docs.google.com' || !url.pathname.startsWith('/spreadsheets/')) {
        sheetStatus.textContent = 'Please use an https://docs.google.com/spreadsheets/ edit link.';
        return;
      }

      window.open(url.href, '_blank', 'noopener');
      sheetStatus.textContent = 'Opened the sheet in a new tab.';
      sheetInput.value = '';
    });
  }
})();
