const fs = require('fs');
const path = require('path');

// Resolve exceljs from any installed test suite workspace so no separate install is required
function loadExcelJS() {
  const candidatePaths = [
    __dirname,
    path.join(__dirname, 'api-unit'),
    path.join(__dirname, 'selenium'),
    path.join(__dirname, 'appium'),
    path.join(__dirname, 'baseline-load'),
    path.join(__dirname, 'vulnerability'),
  ];
  const resolved = require.resolve('exceljs', { paths: candidatePaths });
  return require(resolved);
}

const ExcelJS = loadExcelJS();

const SUITES = [
  {
    key: 'api-unit',
    name: 'API Unit Tests',
    sheetName: 'API Unit (300)',
    headerColor: '0F766E',
    jsonPath: path.join(__dirname, 'api-unit', 'jest-results.json'),
    fallbackXlsx: path.join(__dirname, 'reports', 'api-unit-report-300.xlsx'),
  },
  {
    key: 'selenium',
    name: 'Selenium Web E2E Tests',
    sheetName: 'Selenium Web E2E (300)',
    headerColor: '1E40AF',
    jsonPath: path.join(__dirname, 'selenium', 'jest-results.json'),
    fallbackXlsx: path.join(__dirname, 'reports', 'selenium-report-300.xlsx'),
  },
  {
    key: 'appium',
    name: 'Appium Mobile E2E Tests',
    sheetName: 'Appium Mobile E2E (300)',
    headerColor: '047857',
    jsonPath: path.join(__dirname, 'appium', 'jest-results.json'),
    fallbackXlsx: path.join(__dirname, 'reports', 'appium-report-300.xlsx'),
  },
  {
    key: 'baseline-load',
    name: 'Baseline & Load Tests',
    sheetName: 'Baseline & Load (300)',
    headerColor: '5B21B6',
    jsonPath: path.join(__dirname, 'baseline-load', 'jest-results.json'),
    fallbackXlsx: path.join(__dirname, 'reports', 'baseline-load-report-300.xlsx'),
  },
  {
    key: 'vulnerability',
    name: 'Vulnerability Security Tests',
    sheetName: 'Vulnerability Security (300)',
    headerColor: '991B1B',
    jsonPath: path.join(__dirname, 'vulnerability', 'jest-results.json'),
    fallbackXlsx: path.join(__dirname, 'reports', 'vulnerability-report-300.xlsx'),
  },
];

function cleanCategory(rawAncestorTitle) {
  if (!rawAncestorTitle) return 'General';
  return rawAncestorTitle
    .replace(/^Suite\s+\d+:\s*/i, '')
    .replace(/\s*\([^)]*TC_[^)]*\)\s*$/i, '')
    .trim();
}

function parseTestTitle(rawTitle) {
  const match = rawTitle.match(/^([A-Z0-9_]+):\s*(.+)$/);
  if (match) {
    return { testId: match[1].trim(), testName: match[2].trim() };
  }
  return { testId: 'N/A', testName: rawTitle };
}

function stripAnsi(str) {
  return String(str || '').replace(/\x1B\[[0-9;]*m/g, '').trim();
}

function loadFromJestJson(suite) {
  const raw = JSON.parse(fs.readFileSync(suite.jsonPath, 'utf-8'));
  const records = [];

  for (const suiteFile of raw.testResults || []) {
    const timestamp = suiteFile.startTime
      ? new Date(suiteFile.startTime).toISOString()
      : new Date().toISOString();

    if (
      (!suiteFile.assertionResults || suiteFile.assertionResults.length === 0) &&
      suiteFile.status === 'failed'
    ) {
      records.push({
        suite: suite.name,
        testId: path.basename(suiteFile.name, '.test.ts'),
        testName: `Suite Execution Failure: ${path.basename(suiteFile.name)}`,
        category: 'Suite Setup / Compilation',
        status: 'FAIL',
        errorMessage: stripAnsi(suiteFile.message).slice(0, 500),
        durationMs: Math.max(0, (suiteFile.endTime || 0) - (suiteFile.startTime || 0)),
        timestamp,
        dataSource: 'Live Jest Execution',
      });
      continue;
    }

    for (const assertion of suiteFile.assertionResults || []) {
      const { testId, testName } = parseTestTitle(assertion.title || assertion.fullName || '');
      const category = cleanCategory((assertion.ancestorTitles || [])[0]);
      let status = 'SKIP';
      if (assertion.status === 'passed') status = 'PASS';
      else if (assertion.status === 'failed') status = 'FAIL';

      const errMsg =
        assertion.failureMessages && assertion.failureMessages.length > 0
          ? stripAnsi(assertion.failureMessages.join(' | ')).slice(0, 500)
          : '';

      records.push({
        suite: suite.name,
        testId,
        testName,
        category,
        status,
        errorMessage: errMsg,
        durationMs: typeof assertion.duration === 'number' ? assertion.duration : 0,
        timestamp,
        dataSource: 'Live Jest Execution',
      });
    }
  }

  // Sort numerically by Test ID if available
  records.sort((a, b) => a.testId.localeCompare(b.testId, undefined, { numeric: true }));
  return records;
}

async function loadFromFallbackXlsx(suite) {
  const wb = new ExcelJS.Workbook();
  await wb.xlsx.readFile(suite.fallbackXlsx);
  const ws = wb.worksheets[0];
  if (!ws) return [];

  const records = [];
  ws.eachRow((row, rowNumber) => {
    if (rowNumber === 1) return;
    const testId = String(row.getCell(1).value || '').trim();
    const testName = String(row.getCell(2).value || '').trim();
    const category = String(row.getCell(3).value || '').trim();
    const status = String(row.getCell(4).value || 'PASS').trim().toUpperCase();
    const errorMessage = String(row.getCell(5).value || '').trim();
    const durationMs = Number(row.getCell(6).value || 0);
    const timestamp = String(row.getCell(7).value || new Date().toISOString()).trim();

    if (!testId && !testName) return;
    records.push({
      suite: suite.name,
      testId,
      testName,
      category,
      status: status === 'PASS' || status === 'FAIL' ? status : 'SKIP',
      errorMessage,
      durationMs,
      timestamp,
      dataSource: 'Cached Suite Excel Report',
    });
  });
  return records;
}

function styleStatusCell(cell, status) {
  if (status === 'PASS') {
    cell.fill = { type: 'pattern', pattern: 'solid', fgColor: { argb: 'DCFCE7' } };
    cell.font = { color: { argb: '166534' }, bold: true };
  } else if (status === 'FAIL') {
    cell.fill = { type: 'pattern', pattern: 'solid', fgColor: { argb: 'FEE2E2' } };
    cell.font = { color: { argb: '991B1B' }, bold: true };
  } else {
    cell.fill = { type: 'pattern', pattern: 'solid', fgColor: { argb: 'FEF3C7' } };
    cell.font = { color: { argb: '92400E' }, bold: true };
  }
  cell.alignment = { vertical: 'middle', horizontal: 'center' };
}

function populateTestSheet(workbook, sheetName, headerColor, rows, includeSuiteCol) {
  const ws = workbook.addWorksheet(sheetName, {
    views: [{ state: 'frozen', ySplit: 1 }],
  });

  const columns = [
    { header: 'S.No', key: 'sno', width: 8 },
    ...(includeSuiteCol ? [{ header: 'Test Suite', key: 'suite', width: 28 }] : []),
    { header: 'Test ID', key: 'testId', width: 15 },
    { header: 'Test Name', key: 'testName', width: 65 },
    { header: 'Category', key: 'category', width: 34 },
    { header: 'Status', key: 'status', width: 12 },
    { header: 'Error Message', key: 'errorMessage', width: 36 },
    { header: 'Duration (ms)', key: 'durationMs', width: 15 },
    { header: 'Timestamp', key: 'timestamp', width: 26 },
    { header: 'Data Source', key: 'dataSource', width: 24 },
  ];

  ws.columns = columns;

  const headerRow = ws.getRow(1);
  headerRow.height = 24;
  headerRow.font = { bold: true, color: { argb: 'FFFFFF' }, size: 11 };
  headerRow.fill = {
    type: 'pattern',
    pattern: 'solid',
    fgColor: { argb: headerColor },
  };
  headerRow.alignment = { vertical: 'middle', horizontal: 'center' };

  rows.forEach((rec, idx) => {
    const row = ws.addRow({
      sno: idx + 1,
      ...(includeSuiteCol ? { suite: rec.suite } : {}),
      testId: rec.testId,
      testName: rec.testName,
      category: rec.category,
      status: rec.status,
      errorMessage: rec.errorMessage,
      durationMs: rec.durationMs,
      timestamp: rec.timestamp,
      dataSource: rec.dataSource,
    });
    styleStatusCell(row.getCell('status'), rec.status);
  });

  ws.autoFilter = {
    from: { row: 1, column: 1 },
    to: { row: 1, column: columns.length },
  };

  return ws;
}

async function generateAllTestsReport() {
  const reportsDir = path.join(__dirname, 'reports');
  if (!fs.existsSync(reportsDir)) {
    fs.mkdirSync(reportsDir, { recursive: true });
  }

  const outputPath = path.join(reportsDir, 'all-tests-report.xlsx');
  const fallbackOutputPath = path.join(reportsDir, 'all-tests-report-1500.xlsx');

  const workbook = new ExcelJS.Workbook();
  workbook.creator = 'AgriConnect CI Test Suite';
  workbook.created = new Date();

  // Create Summary sheet first so it appears as tab #1
  const summarySheet = workbook.addWorksheet('Summary Dashboard');

  const suiteSummaries = [];
  const allRecords = [];

  for (const suite of SUITES) {
    let records = [];
    if (fs.existsSync(suite.jsonPath)) {
      records = loadFromJestJson(suite);
    } else if (fs.existsSync(suite.fallbackXlsx)) {
      records = await loadFromFallbackXlsx(suite);
    }

    const total = records.length;
    const passed = records.filter((r) => r.status === 'PASS').length;
    const failed = records.filter((r) => r.status === 'FAIL').length;
    const skipped = records.filter((r) => r.status === 'SKIP').length;
    const totalDurationMs = records.reduce((acc, r) => acc + (Number(r.durationMs) || 0), 0);
    const avgDurationMs = total > 0 ? Math.round((totalDurationMs / total) * 100) / 100 : 0;
    const passRate = total > 0 ? `${((passed / total) * 100).toFixed(2)}%` : '0.00%';
    const dataSource = records[0]?.dataSource || 'No Results Found';

    suiteSummaries.push({
      name: suite.name,
      sheetName: suite.sheetName,
      total,
      passed,
      failed,
      skipped,
      passRate,
      avgDurationMs,
      totalDurationMs,
      dataSource,
      records,
      headerColor: suite.headerColor,
    });

    allRecords.push(...records);
  }

  // Build Summary Dashboard
  summarySheet.columns = [
    { width: 32 },
    { width: 28 },
    { width: 14 },
    { width: 14 },
    { width: 14 },
    { width: 14 },
    { width: 14 },
    { width: 18 },
    { width: 20 },
    { width: 26 },
  ];

  summarySheet.mergeCells('A1:J1');
  const titleCell = summarySheet.getCell('A1');
  titleCell.value = 'AgriConnect — Consolidated All-Tests Execution Report';
  titleCell.font = { bold: true, size: 16, color: { argb: 'FFFFFF' } };
  titleCell.fill = { type: 'pattern', pattern: 'solid', fgColor: { argb: '14532D' } };
  titleCell.alignment = { vertical: 'middle', horizontal: 'center' };
  summarySheet.getRow(1).height = 34;

  summarySheet.mergeCells('A2:J2');
  const metaCell = summarySheet.getCell('A2');
  metaCell.value = `Generated: ${new Date().toISOString()}  |  Total Suites: ${SUITES.length}  |  Total Tests: ${allRecords.length}`;
  metaCell.font = { italic: true, size: 10, color: { argb: '1E293B' } };
  metaCell.fill = { type: 'pattern', pattern: 'solid', fgColor: { argb: 'F0FDF4' } };
  metaCell.alignment = { vertical: 'middle', horizontal: 'center' };
  summarySheet.getRow(2).height = 22;

  const grandTotal = allRecords.length;
  const grandPassed = allRecords.filter((r) => r.status === 'PASS').length;
  const grandFailed = allRecords.filter((r) => r.status === 'FAIL').length;
  const grandSkipped = allRecords.filter((r) => r.status === 'SKIP').length;
  const grandDurationMs = allRecords.reduce((acc, r) => acc + (Number(r.durationMs) || 0), 0);
  const grandAvgMs = grandTotal > 0 ? Math.round((grandDurationMs / grandTotal) * 100) / 100 : 0;
  const grandPassRate = grandTotal > 0 ? `${((grandPassed / grandTotal) * 100).toFixed(2)}%` : '0.00%';

  const headerRowIdx = 4;
  const headers = [
    'Test Suite',
    'Worksheet Tab',
    'Total Tests',
    'Passed',
    'Failed',
    'Skipped',
    'Pass Rate',
    'Avg Duration (ms)',
    'Total Duration (ms)',
    'Data Source',
  ];
  const sumHeaderRow = summarySheet.getRow(headerRowIdx);
  sumHeaderRow.values = headers;
  sumHeaderRow.height = 24;
  sumHeaderRow.eachCell((cell) => {
    cell.font = { bold: true, color: { argb: 'FFFFFF' }, size: 11 };
    cell.fill = { type: 'pattern', pattern: 'solid', fgColor: { argb: '1E293B' } };
    cell.alignment = { vertical: 'middle', horizontal: 'center' };
  });

  suiteSummaries.forEach((s) => {
    const r = summarySheet.addRow([
      s.name,
      s.sheetName,
      s.total,
      s.passed,
      s.failed,
      s.skipped,
      s.passRate,
      s.avgDurationMs,
      s.totalDurationMs,
      s.dataSource,
    ]);
    r.getCell(4).fill = { type: 'pattern', pattern: 'solid', fgColor: { argb: 'DCFCE7' } };
    r.getCell(4).font = { bold: true, color: { argb: '166534' } };
    if (s.failed > 0) {
      r.getCell(5).fill = { type: 'pattern', pattern: 'solid', fgColor: { argb: 'FEE2E2' } };
      r.getCell(5).font = { bold: true, color: { argb: '991B1B' } };
    }
    [3, 4, 5, 6, 7, 8, 9].forEach((c) => {
      r.getCell(c).alignment = { horizontal: 'center', vertical: 'middle' };
    });
  });

  const totalRow = summarySheet.addRow([
    'ALL SUITES TOTAL',
    'All Tests (Consolidated)',
    grandTotal,
    grandPassed,
    grandFailed,
    grandSkipped,
    grandPassRate,
    grandAvgMs,
    grandDurationMs,
    'Combined Report',
  ]);
  totalRow.height = 24;
  totalRow.eachCell((cell) => {
    cell.font = { bold: true, size: 11, color: { argb: '0F172A' } };
    cell.fill = { type: 'pattern', pattern: 'solid', fgColor: { argb: 'E2E8F0' } };
  });
  [3, 4, 5, 6, 7, 8, 9].forEach((c) => {
    totalRow.getCell(c).alignment = { horizontal: 'center', vertical: 'middle' };
  });

  // Sheet 2: Master Consolidated Sheet containing all tests
  populateTestSheet(workbook, 'All Tests (Consolidated)', '14532D', allRecords, true);

  // Sheets 3-7: Dedicated tab per suite inside the consolidated workbook
  for (const s of suiteSummaries) {
    populateTestSheet(workbook, s.sheetName, s.headerColor, s.records, false);
  }

  try {
    await workbook.xlsx.writeFile(outputPath);
    console.log(`CONFIRMED: ${outputPath} generated with ${grandTotal} total test rows across ${SUITES.length} suites.`);
  } catch (err) {
    console.warn(`Primary file busy, writing fallback: ${fallbackOutputPath}`);
    await workbook.xlsx.writeFile(fallbackOutputPath);
    console.log(`CONFIRMED: ${fallbackOutputPath} generated with ${grandTotal} total test rows.`);
  }
}

generateAllTestsReport().catch((err) => {
  console.error('Failed to generate consolidated Excel report:', err);
  process.exit(1);
});
