/**
 * SPS BAZAR — Islamic Kids Nasheed Studio database + approved-job scheduler.
 *
 * Sheets are the source of truth. Only rows explicitly marked Approved may
 * enter the production queue. The two daily triggers dispatch at most one
 * approved nasheed each (08:00 and 20:00 Asia/Dhaka).
 *
 * IMPORTANT: GitHub's current sheet-job-intake workflow only validates and
 * stores requests. It does NOT yet generate audio/video. Keep the scheduler
 * disabled until the production workflow is connected and acceptance-tested.
 * GitHub token is stored only in Script Properties, never in cells.
 */
const SPS = {
  repo: 'spsbazarinfo-cloud/islamic-kids-nasheed-automation',
  eventType: 'sheet_job_requested',
  timezone: 'Asia/Dhaka',
  dailyLimit: 2,
  sheets: {
    library: 'Nasheed Library',
    metadata: 'Platform Metadata',
    outputs: 'Output Library',
    settings: 'Settings'
  },
  libraryHeaders: [
    'Nasheed ID', 'Created At', 'Topic / Story', 'Core Lesson', 'Lyrics',
    'Lyrics SHA256', 'Language', 'Duration (sec)', 'Nasheed Mood',
    'Approval Status', 'Approved At', 'Production Status', 'GitHub Run ID',
    'Audio URL', 'Final Output URL', 'Last Error'
  ],
  metadataHeaders: [
    'Nasheed ID', 'Platform', 'Title', 'Caption / Description',
    'Hashtags', 'CTA', 'Metadata Status'
  ],
  outputHeaders: [
    'Nasheed ID', 'Platform', 'Aspect Ratio', 'Video URL',
    'Release URL', 'Review Status', 'Published URL', 'Updated At'
  ],
  settingsRows: [
    ['Setting', 'Value'],
    ['GitHub repository', 'spsbazarinfo-cloud/islamic-kids-nasheed-automation'],
    ['Timezone', 'Asia/Dhaka'],
    ['Daily production target', '2 approved nasheeds'],
    ['Schedule', '08:00 and 20:00 Bangladesh time'],
    ['Scheduler status', 'DISABLED until end-to-end production workflow is verified'],
    ['Important', 'Current GitHub intake validates requests only; it does not generate media.']
  ]
};

function onOpen() {
  SpreadsheetApp.getUi().createMenu('SPS BAZAR Nasheed Studio')
    .addItem('১. ডাটাবেজ সেটআপ / Update sheets', 'setupSpsDatabase')
    .addItem('২. GitHub Token সংরক্ষণ', 'saveGitHubToken')
    .addSeparator()
    .addItem('নতুন নাশিদ Row যোগ করুন', 'addNasheedRow')
    .addItem('নির্বাচিত অনুমোদিত নাশিদ পাঠান', 'dispatchSelectedApprovedNasheed')
    .addSeparator()
    .addItem('দৈনিক Scheduler ইনস্টল করুন (সতর্কতা পড়ুন)', 'installDailyScheduler')
    .addItem('Scheduler বন্ধ করুন', 'removeDailyScheduler')
    .addToUi();
}

function setupSpsDatabase() {
  const ss = SpreadsheetApp.getActive();
  ss.setSpreadsheetTimeZone(SPS.timezone);
  ensureSheet_(ss, SPS.sheets.library, SPS.libraryHeaders);
  ensureSheet_(ss, SPS.sheets.metadata, SPS.metadataHeaders);
  ensureSheet_(ss, SPS.sheets.outputs, SPS.outputHeaders);
  const settings = ss.getSheetByName(SPS.sheets.settings) || ss.insertSheet(SPS.sheets.settings);
  if (settings.getLastRow() === 0) {
    settings.getRange(1, 1, SPS.settingsRows.length, 2).setValues(SPS.settingsRows);
    settings.setFrozenRows(1);
    settings.autoResizeColumns(1, 2);
  }
  const lib = ss.getSheetByName(SPS.sheets.library);
  setListRule_(lib, 'G2:G2000', ['বাংলা', 'English', 'বাংলা + English']);
  setListRule_(lib, 'I2:I2000', ['মৃদু ও আবেগপূর্ণ', 'আনন্দময় শিশুতোষ', 'শান্ত ও শিক্ষণীয়', 'উদ্দীপনামূলক']);
  setListRule_(lib, 'J2:J2000', ['Draft', 'Needs Review', 'Approved', 'Rejected']);
  setListRule_(lib, 'L2:L2000', ['Not Queued', 'Queued', 'In Progress', 'Audio Ready', 'Video Ready', 'Review', 'Completed', 'Failed']);
  setListRule_(ss.getSheetByName(SPS.sheets.metadata), 'B2:B5000', ['YouTube Shorts', 'Facebook Reels', 'Instagram Reels', 'TikTok']);
  setListRule_(ss.getSheetByName(SPS.sheets.metadata), 'G2:G5000', ['Draft', 'Needs Review', 'Approved']);
  SpreadsheetApp.getUi().alert('ডাটাবেজ প্রস্তুত: Nasheed Library, Platform Metadata, Output Library ও Settings। Approval Status-এ Approved না করা পর্যন্ত কোনো নাশিদ পাঠানো হবে না।');
}

function ensureSheet_(ss, name, headers) {
  const sh = ss.getSheetByName(name) || ss.insertSheet(name);
  if (sh.getLastRow() === 0) {
    sh.getRange(1, 1, 1, headers.length).setValues([headers]);
    sh.setFrozenRows(1);
    sh.getRange(1, 1, 1, headers.length).setFontWeight('bold');
    sh.setColumnWidths(1, headers.length, 155);
  }
  return sh;
}

function setListRule_(sheet, range, values) {
  const rule = SpreadsheetApp.newDataValidation().requireValueInList(values, true)
    .setAllowInvalid(false).build();
  sheet.getRange(range).setDataValidation(rule);
}

function saveGitHubToken() {
  const ui = SpreadsheetApp.getUi();
  const result = ui.prompt('GitHub Personal Access Token',
    'Fine-grained token: এই repository-তে Contents: Read and write permission দিন। Token Sheet cell-এ রাখা হবে না।',
    ui.ButtonSet.OK_CANCEL);
  if (result.getSelectedButton() !== ui.Button.OK) return;
  const token = result.getResponseText().trim();
  if (!token) return ui.alert('Token খালি রাখা যাবে না।');
  PropertiesService.getScriptProperties().setProperty('SPS_GITHUB_TOKEN', token);
  ui.alert('Token Script Properties-এ নিরাপদে সংরক্ষিত হয়েছে।');
}

function addNasheedRow() {
  const ss = SpreadsheetApp.getActive();
  const sh = ss.getSheetByName(SPS.sheets.library);
  if (!sh) return SpreadsheetApp.getUi().alert('আগে ডাটাবেজ সেটআপ করুন।');
  const row = Math.max(2, sh.getLastRow() + 1);
  const id = 'NAS-' + Utilities.formatDate(new Date(), SPS.timezone, 'yyyyMMdd-HHmmss') + '-' + Utilities.getUuid().slice(0, 4).toUpperCase();
  const values = [id, new Date(), '', '', '', '', 'বাংলা', 42, 'মৃদু ও আবেগপূর্ণ', 'Draft', '', 'Not Queued', '', '', '', ''];
  sh.getRange(row, 1, 1, values.length).setValues([values]);
  sh.setActiveRange(sh.getRange(row, 3));
}

function dispatchSelectedApprovedNasheed() {
  const sh = SpreadsheetApp.getActiveSheet();
  if (sh.getName() !== SPS.sheets.library) return SpreadsheetApp.getUi().alert('Nasheed Library থেকে একটি Row নির্বাচন করুন।');
  const row = sh.getActiveRange().getRow();
  if (row < 2) return SpreadsheetApp.getUi().alert('একটি নাশিদ Row নির্বাচন করুন।');
  const result = dispatchRow_(sh, row, false);
  SpreadsheetApp.getUi().alert(result.message);
}

/** Install only after production worker is connected and end-to-end tested. */
function installDailyScheduler() {
  const ui = SpreadsheetApp.getUi();
  const answer = ui.alert('Scheduler এখনো চালু করা নিরাপদ নয়',
    'বর্তমান GitHub workflow শুধু request validate করে; অডিও/ভিডিও তৈরি করে না। Production worker যুক্ত ও পরীক্ষা না হওয়া পর্যন্ত দৈনিক trigger ইনস্টল করবেন না।',
    ui.ButtonSet.OK_CANCEL);
  if (answer !== ui.Button.OK) return;
  ui.alert('Scheduler ইনস্টল করা হয়নি। Production integration সম্পন্ন হলে এই নিরাপত্তা-গেট সরানো হবে।');
}

function removeDailyScheduler() {
  ScriptApp.getProjectTriggers().forEach(t => {
    if (t.getHandlerFunction() === 'dispatchNextApprovedNasheed') ScriptApp.deleteTrigger(t);
  });
  SpreadsheetApp.getUi().alert('Nasheed scheduler triggers সরানো হয়েছে।');
}

/** Reserved handler for the two daily time triggers after production go-live. */
function dispatchNextApprovedNasheed() {
  const lock = LockService.getScriptLock();
  if (!lock.tryLock(1000)) return;
  try {
    const today = Utilities.formatDate(new Date(), SPS.timezone, 'yyyy-MM-dd');
    const props = PropertiesService.getScriptProperties();
    const key = 'SPS_DISPATCH_COUNT_' + today;
    const count = Number(props.getProperty(key) || 0);
    if (count >= SPS.dailyLimit) return;
    const sh = SpreadsheetApp.getActive().getSheetByName(SPS.sheets.library);
    if (!sh || sh.getLastRow() < 2) return;
    const rows = sh.getRange(2, 1, sh.getLastRow() - 1, SPS.libraryHeaders.length).getValues();
    for (let i = 0; i < rows.length; i++) {
      if (rows[i][9] === 'Approved' && (!rows[i][11] || rows[i][11] === 'Not Queued')) {
        const result = dispatchRow_(sh, i + 2, true);
        if (result.ok) props.setProperty(key, String(count + 1));
        return;
      }
    }
  } finally {
    lock.releaseLock();
  }
}

function dispatchRow_(sh, row, scheduled) {
  const values = sh.getRange(row, 1, 1, SPS.libraryHeaders.length).getValues()[0];
  const [id, createdAt, topic, lesson, lyrics, oldHash, language, duration, mood, approval, approvedAt, productionStatus] = values;
  if (approval !== 'Approved') return {ok: false, message: 'এই নাশিদ Approved নয়। আগে Approval Status = Approved করুন।'};
  if (!id || !topic || !lyrics) return {ok: false, message: 'Nasheed ID, Topic এবং সম্পূর্ণ Lyrics পূরণ করুন।'};
  if (![30, 42, 45, 50].includes(Number(duration))) return {ok: false, message: 'Duration 30, 42, 45 অথবা 50 সেকেন্ড হতে হবে।'};
  if (['Queued', 'In Progress', 'Audio Ready', 'Video Ready', 'Review', 'Completed'].includes(productionStatus)) {
    return {ok: false, message: 'এই নাশিদ ইতিমধ্যে Queue-তে আছে বা প্রক্রিয়াধীন।'};
  }
  const hash = sha256_(String(lyrics).trim());
  const duplicate = findDuplicateLyrics_(sh, row, hash);
  if (duplicate) return {ok: false, message: 'একই Lyrics আগে Nasheed ID ' + duplicate + '-তে আছে। নতুন নাশিদ পাঠানো হয়নি।'};
  const token = PropertiesService.getScriptProperties().getProperty('SPS_GITHUB_TOKEN');
  if (!token) return {ok: false, message: 'প্রথমে GitHub Token সংরক্ষণ করুন।'};
  const payload = {
    job_id: String(id), topic: String(topic).trim(), core_lesson: String(lesson || ''),
    lyrics: String(lyrics).trim(), lyrics_sha256: hash,
    duration_seconds: Number(duration), language: String(language || 'বাংলা'),
    nasheed_mood: String(mood || 'মৃদু ও আবেগপূর্ণ'),
    approval_status: 'Approved', approved_at: approvedAt ? new Date(approvedAt).toISOString() : new Date().toISOString(),
    requested_at: new Date().toISOString(), source: 'google_sheets',
    scheduled_dispatch: Boolean(scheduled), platform_targets: ['YouTube Shorts', 'Facebook Reels', 'Instagram Reels', 'TikTok']
  };
  const response = UrlFetchApp.fetch('https://api.github.com/repos/' + SPS.repo + '/dispatches', {
    method: 'post', contentType: 'application/json',
    headers: {Authorization: 'Bearer ' + token, Accept: 'application/vnd.github+json', 'X-GitHub-Api-Version': '2022-11-28'},
    payload: JSON.stringify({event_type: SPS.eventType, client_payload: payload}),
    muteHttpExceptions: true
  });
  const code = response.getResponseCode();
  if (code === 204) {
    sh.getRange(row, 6).setValue(hash);
    sh.getRange(row, 11).setValue(approvedAt || new Date());
    // repository_dispatch returns HTTP 204 but no Actions run ID. Do not label this as a media queue or store a note in the Run ID column.
    sh.getRange(row, 12).setValue('Intake Accepted');
    sh.getRange(row, 13).clearContent();
    return {ok: true, message: 'GitHub intake request গ্রহণ করেছে। এটি এখনো Media generation completion নয়।'};
  }
  sh.getRange(row, 16).setValue('HTTP ' + code + ': ' + response.getContentText().slice(0, 400));
  return {ok: false, message: 'GitHub request ব্যর্থ: HTTP ' + code};
}

function findDuplicateLyrics_(sh, currentRow, hash) {
  if (sh.getLastRow() < 2) return '';
  const data = sh.getRange(2, 1, sh.getLastRow() - 1, SPS.libraryHeaders.length).getValues();
  for (let i = 0; i < data.length; i++) {
    const sheetRow = i + 2;
    if (sheetRow !== currentRow && data[i][5] === hash) return data[i][0];
  }
  return '';
}

function sha256_(value) {
  const bytes = Utilities.computeDigest(Utilities.DigestAlgorithm.SHA_256, value, Utilities.Charset.UTF_8);
  return bytes.map(b => ('0' + ((b + 256) % 256).toString(16)).slice(-2)).join('');
}
