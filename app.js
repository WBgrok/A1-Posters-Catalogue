(function () {
  'use strict';

  const config = window.CATALOGUE_CONFIG || {};
  const searchInput = document.getElementById('search');
  const refreshButton = document.getElementById('refresh');
  const filters = document.getElementById('filters');
  const alphabet = document.getElementById('alphabet');
  const grid = document.getElementById('grid');
  const status = document.getElementById('status');
  const dialog = document.getElementById('poster-dialog');
  const dialogBody = document.getElementById('dialog-body');
  const dialogClose = document.getElementById('dialog-close');

  if (config.siteTitle) {
    document.title = config.siteTitle;
  }

  if (!searchInput || !refreshButton || !filters || !alphabet || !grid || !status || !dialog || !dialogBody || !dialogClose) {
    return;
  }

  const ALPHABET = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'.split('');

  const state = {
    posters: [],
    activeColour: '',
    lastTrigger: null
  };

  function sortTitle(title) {
    return String(title || '').trim().replace(/^(?:the|a)\s+/i, '');
  }

  function letterFor(title) {
    const match = sortTitle(title).match(/[A-Za-z]/);
    return match ? match[0].toUpperCase() : '';
  }

  function buildAlphabet() {
    alphabet.replaceChildren();
    ALPHABET.forEach(function (letter) {
      const link = document.createElement('a');
      link.href = '#letter-' + letter;
      link.textContent = letter;
      link.setAttribute('aria-label', 'Jump to titles beginning with ' + letter);
      alphabet.appendChild(link);
    });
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
        record[header] = (cells[position] || '').trim();
      });
      return record;
    }).filter(function (record) {
      return Object.values(record).some(function (value) {
        return value !== '';
      });
    });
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
    // The Sheet still stores the master path; cards load the smaller copy.
    if (!imageUrl || /^https:\/\//i.test(imageUrl)) {
      return imageUrl;
    }
    return withVersion(imageUrl.replace(/^(\.\/)?(assets\/posters\/)([^/]+)$/i, '$1$2thumbs/$3'));
  }

  function quantityOf(value) {
    const number = Number.parseInt(value, 10);
    return Number.isFinite(number) && number > 0 ? number : 0;
  }

  function normalise(record) {
    const colour = record['Sticker Colour'] || '';
    const number = record['Sticker Number'] || '';
    const stickerParts = [colour, number ? (colour ? '#' + number : number) : ''].filter(Boolean);

    return {
      title: record.Title || '',
      year: record.Year || '',
      quantity: quantityOf(record.Quantity),
      colour: colour,
      sticker: stickerParts.join(' '),
      imageUrl: safeImageUrl(record['Image URL']),
      notes: record['Public Notes'] || ''
    };
  }

  function stickerLabel(poster) {
    return poster.sticker || 'P';
  }

  function filteredPosters() {
    const term = searchInput.value.trim().toLowerCase();

    return state.posters.filter(function (poster) {
      if (poster.quantity === 0) {
        return false;
      }
      if (state.activeColour && poster.colour !== state.activeColour) {
        return false;
      }
      if (!term) {
        return true;
      }
      return [poster.title, poster.year, poster.sticker, poster.notes]
        .join(' ')
        .toLowerCase()
        .includes(term);
    });
  }

  function buildCard(poster) {
    const card = document.createElement('button');
    card.type = 'button';
    card.className = 'poster-card';

    const cardThumb = thumbnailUrl(poster.imageUrl);
    if (cardThumb) {
      const image = document.createElement('img');
      image.src = cardThumb;
      image.alt = 'Poster for ' + poster.title;
      image.loading = 'lazy';
      image.decoding = 'async';
      card.appendChild(image);
    } else {
      const placeholder = document.createElement('div');
      placeholder.className = 'poster-placeholder';
      placeholder.textContent = 'No image';
      card.appendChild(placeholder);
    }

    const caption = document.createElement('div');
    caption.className = 'poster-caption';

    const title = document.createElement('div');
    title.className = 'poster-title';
    title.textContent = poster.title;

    const sticker = document.createElement('div');
    sticker.className = 'poster-sticker';
    sticker.textContent = 'Sticker (batch): ' + stickerLabel(poster);

    caption.appendChild(title);
    caption.appendChild(sticker);
    card.appendChild(caption);

    card.addEventListener('click', function () {
      state.lastTrigger = card;
      openDialog(poster);
    });

    return card;
  }

  function openDialog(poster) {
    dialogBody.replaceChildren();

    if (poster.imageUrl) {
      const image = document.createElement('img');
      image.src = withVersion(poster.imageUrl);
      image.alt = 'Poster for ' + poster.title;
      dialogBody.appendChild(image);
    }

    const heading = document.createElement('h2');
    heading.id = 'dialog-title';
    heading.textContent = poster.title;
    dialogBody.appendChild(heading);

    if (poster.year) {
      const year = document.createElement('p');
      year.textContent = 'Year: ' + poster.year;
      dialogBody.appendChild(year);
    }

    if (poster.notes) {
      const notes = document.createElement('p');
      notes.textContent = poster.notes;
      dialogBody.appendChild(notes);
    }

    const ask = document.createElement('p');
    ask.className = 'ask-line';
    ask.textContent = 'Sticker (batch): ' + stickerLabel(poster);
    dialogBody.appendChild(ask);

    if (typeof dialog.showModal === 'function') {
      dialog.showModal();
    } else {
      dialog.setAttribute('open', '');
    }
  }

  function closeDialog() {
    if (typeof dialog.close === 'function') {
      dialog.close();
    } else {
      dialog.removeAttribute('open');
    }
  }

  function buildFilters() {
    const colours = Array.from(new Set(
      state.posters.map(function (poster) {
        return poster.colour;
      }).filter(Boolean)
    )).sort();

    filters.replaceChildren();
    filters.hidden = colours.length === 0;

    if (colours.length === 0) {
      return;
    }

    const options = [''].concat(colours);
    options.forEach(function (colour) {
      const chip = document.createElement('button');
      chip.type = 'button';
      chip.className = 'chip';
      chip.textContent = colour || 'All colours';
      chip.setAttribute('aria-pressed', String(state.activeColour === colour));
      chip.addEventListener('click', function () {
        state.activeColour = colour;
        buildFilters();
        render();
      });
      filters.appendChild(chip);
    });
  }

  function render() {
    const visible = filteredPosters().sort(function (a, b) {
      return sortTitle(a.title).localeCompare(sortTitle(b.title)) || a.title.localeCompare(b.title);
    });

    grid.replaceChildren();

    ALPHABET.forEach(function (letter) {
      const items = visible.filter(function (poster) {
        return letterFor(poster.title) === letter;
      });

      const group = document.createElement('section');
      group.className = 'letter-group' + (items.length === 0 ? ' is-empty' : '');
      group.id = 'letter-' + letter;

      const heading = document.createElement('h2');
      heading.className = 'letter-heading';
      heading.id = 'letter-' + letter + '-heading';
      heading.textContent = letter;
      group.appendChild(heading);

      if (items.length > 0) {
        const cards = document.createElement('div');
        cards.className = 'poster-grid';
        items.forEach(function (poster) {
          cards.appendChild(buildCard(poster));
        });
        group.appendChild(cards);
      }

      grid.appendChild(group);
    });

    const availableCount = state.posters.filter(function (poster) {
      return poster.quantity > 0;
    }).length;

    status.textContent = visible.length + ' shown · ' + availableCount + ' available of ' + state.posters.length + ' posters';

    if (state.posters.length > 0 && visible.length === 0) {
      const empty = document.createElement('p');
      empty.className = 'status';
      empty.textContent = 'No posters match that search.';
      grid.prepend(empty);
    }
  }

  function scrollToHash() {
    const id = window.location.hash.slice(1);
    const target = id ? document.getElementById(id) : null;
    if (target && grid.contains(target)) {
      target.scrollIntoView();
    }
  }

  async function load() {
    refreshButton.disabled = true;
    status.textContent = 'Loading posters…';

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
          status.textContent = 'No data URL configured. Add dataUrl to config.js.';
          return;
        }
        const response = await fetch(url, { cache: 'no-store' });
        if (!response.ok) {
          throw new Error('Request failed with status ' + response.status);
        }
        records = parseCSV(await response.text());
      }

      state.posters = records.map(normalise).filter(function (poster) {
        return poster.title;
      });
      state.activeColour = '';
      buildFilters();
      render();
      scrollToHash();

      if (config.apiUrl) {
        status.textContent += ' · Live from the Sheet.';
      }
    } catch (error) {
      status.textContent = 'Could not load posters: ' + error.message;
      grid.replaceChildren();
    } finally {
      refreshButton.disabled = false;
    }
  }

  window.addEventListener('hashchange', scrollToHash);
  searchInput.addEventListener('input', render);
  refreshButton.addEventListener('click', load);
  dialogClose.addEventListener('click', closeDialog);
  dialog.addEventListener('click', function (event) {
    if (event.target === dialog) {
      closeDialog();
    }
  });
  dialog.addEventListener('close', function () {
    if (state.lastTrigger) {
      state.lastTrigger.focus();
      state.lastTrigger = null;
    }
  });

  buildAlphabet();
  load();
})();
