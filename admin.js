(function () {
  'use strict';

  const config = window.CATALOGUE_CONFIG || {};

  const pinForm = document.getElementById('pin-form');
  const pinInput = document.getElementById('pin');
  const unlockButton = document.getElementById('unlock');
  const status = document.getElementById('status');
  const stockPanel = document.getElementById('stock-panel');
  const posterSearch = document.getElementById('poster-search');
  const hideUnavailable = document.getElementById('hide-unavailable');
  const stockAlphabet = document.getElementById('stock-alphabet');
  const refreshStock = document.getElementById('refresh-stock');
  const stockList = document.getElementById('stock-list');

  if (!pinForm || !pinInput || !unlockButton || !status || !stockPanel || !posterSearch || !hideUnavailable || !stockAlphabet || !refreshStock || !stockList) {
    return;
  }

  const ALPHABET = ['0-9'].concat('ABCDEFGHIJKLMNOPQRSTUVWXYZ'.split(''));

  const state = {
    pin: '',
    posters: [],
    hideUnavailable: false
  };

  function sortTitle(title) {
    return String(title || '').trim().replace(/^(?:the|a)\s+/i, '');
  }

  function letterFor(title) {
    const sorted = sortTitle(title);
    if (/^[0-9]/.test(sorted)) {
      return '0-9';
    }
    const match = sorted.match(/[A-Za-z]/);
    return match ? match[0].toUpperCase() : '';
  }

  function buildAlphabet() {
    stockAlphabet.replaceChildren();
    ALPHABET.forEach(function (letter) {
      const link = document.createElement('a');
      link.href = '#admin-letter-' + letter;
      link.textContent = letter;
      link.setAttribute(
        'aria-label',
        letter === '0-9'
          ? 'Jump to titles beginning with a number'
          : 'Jump to titles beginning with ' + letter
      );
      stockAlphabet.appendChild(link);
    });
  }

  function setStatus(message, isError) {
    status.textContent = message;
    status.classList.toggle('status-error', Boolean(isError));
    status.setAttribute('role', isError ? 'alert' : 'status');
  }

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
        if (!header) {
          return;
        }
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

  function safeImageUrl(rawUrl) {
    const value = (rawUrl || '').trim();
    if (!value) {
      return '';
    }
    if (/^https:\/\//i.test(value)) {
      return value;
    }
    if (/^(?:\.\/)?assets\//i.test(value)) {
      return new URL(value, document.baseURI).href;
    }
    return '';
  }

  function withVersion(imageUrl) {
    if (!imageUrl || config.assetVersion === undefined || !/^(?:https:\/\/|\.\/)?assets\//i.test(imageUrl)) {
      return imageUrl;
    }
    const version = 'v=' + encodeURIComponent(config.assetVersion);
    if (/[?&]v=[^&]*/.test(imageUrl)) {
      return imageUrl.replace(/([?&]v=)[^&]*/, '$1' + config.assetVersion);
    }
    return imageUrl + (imageUrl.includes('?') ? '&' : '?') + version;
  }

  function thumbnailUrl(imageUrl) {
    // The Sheet still stores the master path; the stock list loads the smaller copy.
    if (!imageUrl || /^https:\/\//i.test(imageUrl)) {
      return imageUrl;
    }
    return withVersion(imageUrl.replace(/^(\.\/)?(assets\/posters\/)([^/]+)$/i, '$1$2thumbs/$3'));
  }

  function stickerLabel(record) {
    return record['Sticker Number'] || 'P';
  }

  function renderStock() {
    const term = posterSearch.value.trim().toLowerCase();
    stockList.replaceChildren();

    const visible = state.posters.filter(function (poster) {
      if (state.hideUnavailable && poster.quantity === 0) {
        return false;
      }
      if (!term) {
        return true;
      }
      return (poster.title + ' ' + poster.sticker).toLowerCase().includes(term);
    });

    ALPHABET.forEach(function (letter) {
      const items = visible.filter(function (poster) {
        return letterFor(poster.title) === letter;
      });

      const group = document.createElement('section');
      group.className = 'letter-group' + (items.length === 0 ? ' is-empty' : '');
      group.id = 'admin-letter-' + letter;

      const heading = document.createElement('h2');
      heading.className = 'letter-heading';
      heading.id = 'admin-letter-' + letter + '-heading';
      heading.textContent = letter;
      group.appendChild(heading);

      if (items.length > 0) {
        const rows = document.createElement('div');
        rows.className = 'stock-list';

        items.forEach(function (poster) {
          const row = document.createElement('div');
          row.className = 'stock-row';

          const info = document.createElement('div');
          info.className = 'stock-info';

          const thumbUrl = thumbnailUrl(poster.imageUrl);
          if (thumbUrl) {
            const image = document.createElement('img');
            image.className = 'stock-thumb';
            image.src = thumbUrl;
            image.alt = '';
            image.loading = 'lazy';
            image.decoding = 'async';
            info.appendChild(image);
          }

          const text = document.createElement('div');
          text.className = 'stock-text';

          const title = document.createElement('div');
          title.className = 'stock-title';
          title.textContent = poster.title;

          const meta = document.createElement('div');
          meta.className = 'stock-meta';
          meta.textContent = 'Sticker ' + poster.sticker + ' · Quantity ' + poster.quantity;

          text.appendChild(title);
          text.appendChild(meta);
          info.appendChild(text);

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
          rows.appendChild(row);
        });

        group.appendChild(rows);
      }

      stockList.appendChild(group);
    });

    if (visible.length === 0) {
      const empty = document.createElement('p');
      empty.className = 'status';
      empty.textContent = 'No posters match that search.';
      stockList.prepend(empty);
    }
  }

  function scrollToHash() {
    const id = window.location.hash.slice(1);
    const target = id ? document.getElementById(id) : null;
    if (target && stockList.contains(target)) {
      target.scrollIntoView();
    }
  }

  async function loadStock() {
    refreshStock.disabled = true;
    try {
      let records;

      if (config.apiUrl) {
        const response = await fetch(config.apiUrl, { cache: 'no-store' });
        if (!response.ok) {
          throw new Error('Request failed with status ' + response.status);
        }
        const result = await response.json();
        if (!result.ok) {
          throw new Error(result.error || 'API error');
        }
        records = result.posters || [];
      } else {
        const url = config.dataUrl || config.localFallback;
        if (!url) {
          setStatus('No data URL configured in config.js.', true);
          return;
        }
        const response = await fetch(url, { cache: 'no-store' });
        if (!response.ok) {
          throw new Error('Request failed with status ' + response.status);
        }
        records = parseCSV(await response.text());
      }

      state.posters = records.map(function (record) {
        return {
          title: record.Title || '',
          quantity: quantityOf(record.Quantity),
          sticker: stickerLabel(record),
          imageUrl: safeImageUrl(record['Image URL'])
        };
      }).filter(function (poster) {
        return poster.title;
      }).sort(function (a, b) {
        return sortTitle(a.title).localeCompare(sortTitle(b.title)) || a.title.localeCompare(b.title);
      });
      renderStock();
      scrollToHash();
      setStatus('Unlocked. ' + state.posters.length + ' posters loaded live from the Sheet.');
    } catch (error) {
      setStatus('Could not load stock: ' + error.message, true);
    } finally {
      refreshStock.disabled = false;
    }
  }

  async function giveAway(poster, button) {
    if (!config.apiUrl) {
      setStatus('No Apps Script URL configured in config.js.', true);
      return;
    }

    button.disabled = true;
    setStatus('Updating ' + poster.title + '…');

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
        if (result.error === 'Invalid PIN') {
          state.pin = '';
          pinInput.value = '';
          pinForm.hidden = false;
          unlockButton.disabled = false;
          unlockButton.textContent = 'Unlock';
          stockPanel.hidden = true;
          setStatus('Incorrect PIN. Please try again.', true);
          pinInput.focus();
        } else {
          setStatus('Could not update: ' + result.error, true);
        }
        return;
      }

      poster.quantity = result.quantity;
      renderStock();
      setStatus('Done. ' + poster.title + ' is now quantity ' + result.quantity + '.');
    } catch (error) {
      setStatus('Could not update: ' + error.message, true);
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
      setStatus('Enter the PIN first.', true);
      pinInput.focus();
      return;
    }

    state.pin = pin;
    pinInput.value = '';
    pinForm.hidden = true;
    stockPanel.hidden = false;
    setStatus('Loading stock…');
    loadStock();
  });

  window.addEventListener('hashchange', scrollToHash);
  posterSearch.addEventListener('input', renderStock);

  hideUnavailable.addEventListener('change', function () {
    state.hideUnavailable = hideUnavailable.checked;
    renderStock();
  });

  refreshStock.addEventListener('click', loadStock);

  buildAlphabet();
})();
