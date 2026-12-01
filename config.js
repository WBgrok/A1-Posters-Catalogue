/*
 * Public configuration only. Never put private edit links or passwords here.
 *
 * Paste the Google Sheets "Publish to web" CSV URL here, for example:
 *   dataUrl: 'https://docs.google.com/spreadsheets/d/e/2PACX.../pub?gid=0&single=true&output=csv',
 *
 * Until dataUrl is set, the site loads localFallback from this repository so
 * the catalogue can still be viewed and tested.
 */
window.CATALOGUE_CONFIG = Object.freeze({
  siteTitle: 'A1 Posters Catalogue',
  dataUrl: 'https://docs.google.com/spreadsheets/d/e/2PACX-1vQGUMUlLJUDeQD5CQskPr69wi3CIdwYjWvMIl5Bj8A4mvvI8djPw5xn3lrFBBvs-L-YSK4v2sYiG5wS/pub?gid=622568501&single=true&output=csv',
  localFallback: 'migration/sheet1_import.csv'
});
