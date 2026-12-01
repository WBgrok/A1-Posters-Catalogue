/**
 * Poster giveaway endpoint.
 *
 * Deploy as a web app:
 *   Execute as: Me
 *   Who has access: Anyone
 *
 * Store the shared PIN in Script Properties as BOX_OFFICE_TOKEN.
 * Never put the PIN in config.js, the frontend, or Git.
 */

const SHEET_NAME = 'Sheet1';
const TOKEN_PROPERTY = 'BOX_OFFICE_TOKEN';

function doGet(e) {
  try {
    const action = e && e.parameter && e.parameter.action;

    if (action === 'health') {
      return jsonResponse({ ok: true, service: 'poster-giveaway' });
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
    colour: headers.indexOf('Sticker Colour') + 1,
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
        'Sticker Colour': cellText(row, columns.colour),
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

    const expectedToken = PropertiesService
      .getScriptProperties()
      .getProperty(TOKEN_PROPERTY);

    if (!expectedToken || payload.token !== expectedToken) {
      return jsonResponse({ ok: false, error: 'Invalid PIN' });
    }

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
        title: title,
        quantity: newQuantity
      });
    } finally {
      lock.releaseLock();
    }
  } catch (error) {
    return jsonResponse({ ok: false, error: error.message });
  }
}

function jsonResponse(data) {
  return ContentService
    .createTextOutput(JSON.stringify(data))
    .setMimeType(ContentService.MimeType.JSON);
}

function testAuthorisation() {
  Logger.log(SpreadsheetApp.getActiveSpreadsheet().getName());
}
