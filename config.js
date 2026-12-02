/*
 * Public configuration only. Never put a PIN, password, token, or private
 * edit link in this file.
 *
 * dataUrl  = public read-only CSV URL from File → Share → Publish to web.
 * apiUrl   = public Apps Script Web App URL used only for "Give one away".
 *             The script checks the shared PIN stored in Script Properties.
 * fallback = local CSV used until dataUrl is set.
 * assetVersion = cache-busting query added to poster images; bump when
 *                replacing image files with the same names.
 */
window.CATALOGUE_CONFIG = Object.freeze({
  siteTitle: 'A1 Posters Catalogue',
  assetVersion: 8,
  dataUrl: 'https://docs.google.com/spreadsheets/d/e/2PACX-1vQGUMUlLJUDeQD5CQskPr69wi3CIdwYjWvMIl5Bj8A4mvvI8djPw5xn3lrFBBvs-L-YSK4v2sYiG5wS/pub?gid=622568501&single=true&output=csv',
  apiUrl: 'https://script.google.com/macros/s/AKfycbw7QUYyEVCjCUdu2Bv_SxSkAgUgcoAsu1_JbYms9GUqfEA4v5XFWNJTWHoZWwem-XeTDQ/exec',
  localFallback: 'migration/sheet1_import.csv'
});
