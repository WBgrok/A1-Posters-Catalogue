/**
 * Poster catalogue endpoint.
 *
 * Deploy as a web app:
 *   Execute as: Me
 *   Who has access: Anyone
 *
 * Script Properties:
 *   BOX_OFFICE_TOKEN - shared PIN used by admin.html for "Give one away".
 *   ADMIN_TOKEN      - separate owner PIN used to check/add posters.
 *
 * doPost actions: give, check (dry-run lookup), add (new row or stock increment).
 *
 * Never put either token in config.js, the frontend, Git, or a tracked script.
 */

const SHEET_NAME = 'Sheet1';
const TOKEN_PROPERTY = 'BOX_OFFICE_TOKEN';
const ADMIN_TOKEN_PROPERTY = 'ADMIN_TOKEN';

function doGet(e) {
  try {
    const action = e && e.parameter && e.parameter.action;

    if (action === 'health') {
      return jsonResponse({ ok: true, service: 'poster-catalogue' });
    }

    return jsonResponse({ ok: true, posters: readPosters() });
  } catch (error) {
    return jsonResponse({ ok: false, error: error.message });
  }
}

function readPosters() {
  const sheet = SpreadsheetApp.getActiveSpreadsheet().getSheetByName(SHEET_NAME);
  if (!sheet) {
    throw new Error('Sheet1 not found');
  }

  const headers = sheet
    .getRange(1, 1, 1, sheet.getLastColumn())
    .getValues()[0]
    .map(String);

  const columns = {
    title: headers.indexOf('Title') + 1,
    year: headers.indexOf('Year') + 1,
    quantity: headers.indexOf('Quantity') + 1,
    number: headers.indexOf('Sticker Number') + 1,
    image: headers.indexOf('Image URL') + 1,
    notes: headers.indexOf('Public Notes') + 1
  };

  if (!columns.title || !columns.quantity || !columns.image) {
    throw new Error('Title, Quantity or Image URL column not found');
  }

  const lastRow = sheet.getLastRow();
  if (lastRow < 2) {
    return [];
  }

  return sheet
    .getRange(2, 1, lastRow - 1, sheet.getLastColumn())
    .getValues()
    .map(function (row) {
      const title = cellText(row, columns.title);
      if (!title) {
        return null;
      }
      return {
        Title: title,
        Year: cellText(row, columns.year),
        Quantity: Number(cellText(row, columns.quantity)) || 0,
        'Sticker Number': cellText(row, columns.number),
        'Image URL': cellText(row, columns.image),
        'Public Notes': cellText(row, columns.notes)
      };
    })
    .filter(Boolean);
}

function cellText(row, column) {
  return column > 0 ? String(row[column - 1] == null ? '' : row[column - 1]).trim() : '';
}

function doPost(e) {
  try {
    const contents = (e && e.postData && e.postData.contents) || '{}';
    const payload = JSON.parse(contents);
    const action = payload.action || 'give';

    if (action === 'add' || action === 'check') {
      const expectedAdminToken = PropertiesService
        .getScriptProperties()
        .getProperty(ADMIN_TOKEN_PROPERTY);

      if (!expectedAdminToken || payload.token !== expectedAdminToken) {
        return jsonResponse({ ok: false, error: 'Invalid admin PIN' });
      }

      if (action === 'check') {
        const checkPayload = Object.assign({}, payload, {
          action: 'add',
          dryRun: true
        });
        return addPoster(checkPayload);
      }

      return addPoster(payload);
    }

    if (action === 'give') {
      const expectedToken = PropertiesService
        .getScriptProperties()
        .getProperty(TOKEN_PROPERTY);

      if (!expectedToken || payload.token !== expectedToken) {
        return jsonResponse({ ok: false, error: 'Invalid PIN' });
      }

      return givePoster(payload);
    }

    return jsonResponse({ ok: false, error: 'Unknown action' });
  } catch (error) {
    return jsonResponse({ ok: false, error: error.message });
  }
}

function givePoster(payload) {
  const title = String(payload.title || '').trim();
  if (!title) {
    return jsonResponse({ ok: false, error: 'Missing title' });
  }

  const lock = LockService.getScriptLock();
  lock.waitLock(10000);

  try {
    const sheet = SpreadsheetApp.getActiveSpreadsheet().getSheetByName(SHEET_NAME);
    if (!sheet) {
      throw new Error('Sheet1 not found');
    }

    const headers = sheet
      .getRange(1, 1, 1, sheet.getLastColumn())
      .getValues()[0]
      .map(String);

    const titleColumn = headers.indexOf('Title') + 1;
    const quantityColumn = headers.indexOf('Quantity') + 1;

    if (!titleColumn || !quantityColumn) {
      throw new Error('Title or Quantity column not found');
    }

    const lastRow = sheet.getLastRow();
    if (lastRow < 2) {
      throw new Error('No poster rows found');
    }

    const titleValues = sheet
      .getRange(2, titleColumn, lastRow - 1, 1)
      .getValues();

    const matches = [];
    titleValues.forEach(function (row, index) {
      if (String(row[0]).trim() === title) {
        matches.push(index + 2);
      }
    });

    if (matches.length === 0) {
      return jsonResponse({ ok: false, error: 'Poster not found' });
    }

    if (matches.length > 1) {
      return jsonResponse({ ok: false, error: 'Duplicate titles found' });
    }

    const quantityCell = sheet.getRange(matches[0], quantityColumn);
    const currentQuantity = Number(quantityCell.getValue());

    if (!Number.isFinite(currentQuantity)) {
      throw new Error('Quantity is not a number');
    }

    if (currentQuantity <= 0) {
      return jsonResponse({
        ok: false,
        error: 'Already marked as given away',
        quantity: 0
      });
    }

    const newQuantity = currentQuantity - 1;
    quantityCell.setValue(newQuantity);

    return jsonResponse({
      ok: true,
      action: 'give',
      title: title,
      quantity: newQuantity
    });
  } finally {
    lock.releaseLock();
  }
}

function addPoster(payload) {
  const title = String(payload.title || '').trim();
  const stickerNumber = String(payload.stickerNumber || '').trim();
  const quantity = payload.quantity === undefined ? 1 : Number(payload.quantity);
  const imageUrl = String(payload.imageUrl || '').trim();
  const notes = String(payload.notes || '').trim();
  const dryRun = payload.dryRun === true;

  if (!title) {
    return jsonResponse({ ok: false, error: 'Missing title' });
  }

  if (!stickerNumber) {
    return jsonResponse({ ok: false, error: 'Missing sticker number' });
  }

  if (!Number.isInteger(quantity) || quantity < 0) {
    return jsonResponse({ ok: false, error: 'Quantity must be a non-negative integer' });
  }

  if (!imageUrl) {
    return jsonResponse({ ok: false, error: 'Missing image URL' });
  }

  if (title.length > 200) {
    return jsonResponse({ ok: false, error: 'Title is too long' });
  }

  if (stickerNumber.length > 50) {
    return jsonResponse({ ok: false, error: 'Sticker number is too long' });
  }

  if (notes.length > 1000) {
    return jsonResponse({ ok: false, error: 'Notes are too long' });
  }

  if (!isValidImageUrl(imageUrl)) {
    return jsonResponse({
      ok: false,
      error: 'Image URL must be https://... or assets/...'
    });
  }

  const lock = LockService.getScriptLock();
  lock.waitLock(10000);

  try {
    const sheet = SpreadsheetApp.getActiveSpreadsheet().getSheetByName(SHEET_NAME);
    if (!sheet) {
      throw new Error('Sheet1 not found');
    }

    const headers = sheet
      .getRange(1, 1, 1, sheet.getLastColumn())
      .getValues()[0]
      .map(String);

    const columns = {
      title: headers.indexOf('Title') + 1,
      year: headers.indexOf('Year') + 1,
      quantity: headers.indexOf('Quantity') + 1,
      number: headers.indexOf('Sticker Number') + 1,
      image: headers.indexOf('Image URL') + 1,
      notes: headers.indexOf('Public Notes') + 1
    };

    const required = ['title', 'year', 'quantity', 'number', 'image', 'notes'];
    const missing = required.filter(function (name) {
      return !columns[name];
    });

    if (missing.length > 0) {
      throw new Error('Missing columns: ' + missing.join(', '));
    }

    const lastRow = sheet.getLastRow();
    let existingRow = 0;
    if (lastRow >= 2) {
      const existingTitles = sheet
        .getRange(2, columns.title, lastRow - 1, 1)
        .getValues();

      for (let index = 0; index < existingTitles.length; index += 1) {
        if (String(existingTitles[index][0]).trim() === title) {
          existingRow = index + 2;
          break;
        }
      }
    }

    if (existingRow) {
      const quantityCell = sheet.getRange(existingRow, columns.quantity);
      const currentQuantity = Number(quantityCell.getValue());
      if (!Number.isFinite(currentQuantity)) {
        throw new Error('Quantity is not a number');
      }

      const newQuantity = Math.max(0, currentQuantity) + quantity;
      const existingSticker = String(
        sheet.getRange(existingRow, columns.number).getValue() || ''
      ).trim() || stickerNumber;

      if (dryRun) {
        return jsonResponse({
          ok: true,
          action: 'check',
          existing: true,
          title: title,
          stickerNumber: existingSticker,
          quantity: newQuantity
        });
      }

      quantityCell.setValue(newQuantity);
      return jsonResponse({
        ok: true,
        action: 'increment',
        existing: true,
        title: title,
        stickerNumber: existingSticker,
        quantity: newQuantity,
        added: quantity
      });
    }

    if (dryRun) {
      return jsonResponse({
        ok: true,
        action: 'check',
        existing: false,
        title: title,
        stickerNumber: stickerNumber,
        quantity: quantity
      });
    }

    const row = [];
    for (let column = 1; column <= sheet.getLastColumn(); column += 1) {
      row.push('');
    }

    row[columns.title - 1] = title;
    row[columns.year - 1] = '';
    row[columns.quantity - 1] = quantity;
    row[columns.number - 1] = stickerNumber;
    row[columns.image - 1] = imageUrl;
    row[columns.notes - 1] = notes;

    sheet.appendRow(row);

    return jsonResponse({
      ok: true,
      action: 'add',
      existing: false,
      title: title,
      stickerNumber: stickerNumber,
      quantity: quantity
    });
  } finally {
    lock.releaseLock();
  }
}

function isValidImageUrl(value) {
  if (/\s/.test(value)) {
    return false;
  }

  return /^https:\/\/\S+$/i.test(value) || /^assets\/\S+$/i.test(value);
}

function jsonResponse(data) {
  return ContentService
    .createTextOutput(JSON.stringify(data))
    .setMimeType(ContentService.MimeType.JSON);
}

function testAuthorisation() {
  Logger.log(SpreadsheetApp.getActiveSpreadsheet().getName());
}
