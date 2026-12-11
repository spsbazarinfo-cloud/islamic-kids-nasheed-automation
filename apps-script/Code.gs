/**
 * SPS BAZAR — Islamic Kids Nasheed Video Queue
 * Paste this entire file into Extensions > Apps Script in the target Google Sheet.
 *
 * Security: the GitHub token is stored in Script Properties, never in cells.
 * This script only submits a validated job request to GitHub. The production
 * audio/video generation worker is a separate project stage and is not claimed
 * to be active by this intake script.
 */

const SPS = {
  repo: 'spsbazarinfo-cloud/islamic-kids-nasheed-automation',
  eventType: 'sheet_job_requested',
  queueSheet: 'Video Queue',
  settingsSheet: 'Settings',
  headers: [
    'Job ID', 'Created At', 'Topic / Story', 'Duration (sec)', 'Language',
    'Story Notes', 'Nasheed Mood', 'Status', 'GitHub Response', 'Output URL'
  ],
  statuses: ['Draft', 'Submitted', 'In Progress', 'Review', 'Completed', 'Failed']
};

function onOpen() {
  SpreadsheetApp.getUi()
    .createMenu('SPS BAZAR Video Studio')
    .addItem('১. সেটআপ / Queue তৈরি', 'setupSpsSheet')
    .addItem('২. GitHub Token সংরক্ষণ', 'saveGitHubToken')
    .addSeparator()
    .addItem('নির্বাচিত Row GitHub-এ পাঠান', 'submitSelectedJob')
    .addItem('নতুন Story Row যোগ করুন', 'addNewJobRow')
    .addToUi();
}

function setupSpsSheet() {
  const ss = SpreadsheetApp.getActive();
  let sh = ss.getSheetByName(SPS.queueSheet) || ss.insertSheet(SPS.queueSheet);
  if (sh.getLastRow() === 0) {
    sh.getRange(1, 1, 1, SPS.headers.length).setValues([SPS.headers]);
    sh.setFrozenRows(1);
    sh.getRange(1, 1, 1, SPS.headers.length).setFontWeight('bold');
    sh.setColumnWidths(1, SPS.headers.length, 155);
    sh.setColumnWidth(3, 260);
    sh.setColumnWidth(6, 300);
    sh.setColumnWidth(9, 240);
  }
  const durationRule = SpreadsheetApp.newDataValidation()
    .requireValueInList(['30', '45', '60'], true).setAllowInvalid(false).build();
  sh.getRange('D2:D1000').setDataValidation(durationRule);
  const languageRule = SpreadsheetApp.newDataValidation()
    .requireValueInList(['বাংলা', 'English', 'বাংলা + English'], true).setAllowInvalid(false).build();
  sh.getRange('E2:E1000').setDataValidation(languageRule);
  const moodRule = SpreadsheetApp.newDataValidation()
    .requireValueInList(['মৃদু ও আবেগপূর্ণ', 'আনন্দময় শিশুতোষ', 'শান্ত ও শিক্ষণীয়', 'উদ্দীপনামূলক'], true)
    .setAllowInvalid(true).build();
  sh.getRange('G2:G1000').setDataValidation(moodRule);

  let settings = ss.getSheetByName(SPS.settingsSheet) || ss.insertSheet(SPS.settingsSheet);
  if (settings.getLastRow() === 0) {
    settings.getRange(1, 1, 4, 2).setValues([
      ['Setting', 'Value'],
      ['GitHub repository', SPS.repo],
      ['Dispatch event', SPS.eventType],
      ['Note', 'GitHub token is stored securely in Apps Script Properties, not here.']
    ]);
    settings.setFrozenRows(1);
    settings.autoResizeColumns(1, 2);
  }
  SpreadsheetApp.getUi().alert(
    'Queue প্রস্তুত। Video Queue শিটে Topic, Duration, Language ও প্রয়োজনীয় Notes লিখুন।'
  );
}

function saveGitHubToken() {
  const ui = SpreadsheetApp.getUi();
  const result = ui.prompt(
    'GitHub Personal Access Token',
    'Fine-grained token দিন: এই repository-তে Contents: Read and write permission থাকতে হবে (repository_dispatch-এর জন্য)। Token কোনো Sheet cell-এ রাখা হবে না।',
    ui.ButtonSet.OK_CANCEL
  );
  if (result.getSelectedButton() !== ui.Button.OK) return;
  const token = result.getResponseText().trim();
  if (!token) {
    ui.alert('Token খালি রাখা যাবে না।');
    return;
  }
  PropertiesService.getScriptProperties().setProperty('SPS_GITHUB_TOKEN', token);
  ui.alert('Token Script Properties-এ সংরক্ষিত হয়েছে।');
}

function addNewJobRow() {
  const ss = SpreadsheetApp.getActive();
  const sh = ss.getSheetByName(SPS.queueSheet) || (setupSpsSheet(), ss.getSheetByName(SPS.queueSheet));
  const row = Math.max(2, sh.getLastRow() + 1);
  const id = 'SPS-' + Utilities.formatDate(new Date(), 'UTC', 'yyyyMMdd-HHmmss');
  sh.getRange(row, 1, 1, SPS.headers.length).setValues([[
    id, new Date(), '', 30, 'বাংলা', '', 'মৃদু ও আবেগপূর্ণ', 'Draft', '', ''
  ]]);
  sh.setActiveRange(sh.getRange(row, 3));
}

function submitSelectedJob() {
  const ui = SpreadsheetApp.getUi();
  const sh = SpreadsheetApp.getActiveSheet();
  if (sh.getName() !== SPS.queueSheet) {
    ui.alert('প্রথমে Video Queue শিটে যে Job পাঠাতে চান, সেই Row নির্বাচন করুন।');
    return;
  }
  const row = sh.getActiveRange().getRow();
  if (row < 2) {
    ui.alert('Header নয়, একটি Job Row নির্বাচন করুন।');
    return;
  }
  const values = sh.getRange(row, 1, 1, SPS.headers.length).getValues()[0];
  const [jobId, createdAt, topic, duration, language, notes, mood, status] = values;
  if (!topic || !String(topic).trim()) return ui.alert('Topic / Story লিখুন।');
  if (![30, 45, 60].includes(Number(duration))) return ui.alert('Duration 30, 45 অথবা 60 হতে হবে।');
  if (status === 'Submitted' || status === 'In Progress' || status === 'Completed') {
    return ui.alert('এই Job আগে পাঠানো হয়েছে বা ইতিমধ্যে প্রক্রিয়াধীন।');
  }
  const token = PropertiesService.getScriptProperties().getProperty('SPS_GITHUB_TOKEN');
  if (!token) return ui.alert('প্রথমে Menu থেকে “GitHub Token সংরক্ষণ” করুন।');

  const id = jobId || ('SPS-' + Utilities.getUuid().slice(0, 8));
  const payload = {
    job_id: id,
    topic: String(topic).trim(),
    duration_seconds: Number(duration),
    language: String(language || 'বাংলা'),
    story_notes: String(notes || ''),
    nasheed_mood: String(mood || 'মৃদু ও আবেগপূর্ণ'),
    requested_at: new Date().toISOString(),
    source: 'google_sheets'
  };
  const url = 'https://api.github.com/repos/' + SPS.repo + '/dispatches';
  const response = UrlFetchApp.fetch(url, {
    method: 'post',
    contentType: 'application/json',
    headers: {
      Authorization: 'Bearer ' + token,
      Accept: 'application/vnd.github+json',
      'X-GitHub-Api-Version': '2022-11-28'
    },
    payload: JSON.stringify({ event_type: SPS.eventType, client_payload: payload }),
    muteHttpExceptions: true
  });
  const code = response.getResponseCode();
  if (code === 204) {
    sh.getRange(row, 1).setValue(id);
    sh.getRange(row, 8).setValue('Submitted');
    sh.getRange(row, 9).setValue('GitHub গ্রহণ করেছে — ' + new Date().toISOString());
    ui.alert('Job request GitHub-এ পৌঁছেছে। এটি এখন intake/validation পর্যায়ে। AI audio/video তৈরি সম্পন্ন হয়েছে—এমন নয়।');
  } else {
    sh.getRange(row, 8).setValue('Failed');
    sh.getRange(row, 9).setValue('HTTP ' + code + ': ' + response.getContentText().slice(0, 500));
    ui.alert('GitHub request ব্যর্থ: HTTP ' + code + '\nToken permission ও repository access যাচাই করুন।');
  }
}
