// Общие помощники для генерации локальных актов ИП Морозовой А.М. (docx-js)
const fs = require('fs');
const path = require('path');
const {
  Document, Packer, Paragraph, TextRun, AlignmentType, HeadingLevel, Table, TableRow, TableCell,
  WidthType, BorderStyle, LevelFormat, PageBreak, ShadingType, TabStopType,
} = require('docx');

const ORG = {
  ip: 'Индивидуальный предприниматель Морозова Анна Михайловна',
  ipShort: 'ИП Морозова А.М.',
  fio: 'Морозова Анна Михайловна',
  initials: 'А.М. Морозова',
  ogrnip: '326508100150031',
  inn: '502482486976',
  addr: '143430, Московская обл., г. Красногорск, рп. Нахабино, ул. Школьная, д. 11, кв. 141',
  phone: '+7 (962) 999-93-62',
  email: 'urmalina@mail.ru',
  site: 'https://ipmorozova.ru',
  lic: 'Лицензия на осуществление образовательной деятельности № Л035-01255-50/04920863 от 27.04.2026, предоставлена Министерством образования Московской области',
  bank: 'р/с 40802810900810271588 в Филиале «Центральный» Банка ВТБ (ПАО) г. Москва, к/с 30101810145250000411, БИК 044525411',
  approvalDate: '27.04.2026',
  vat: 'в том числе НДС по ставке 5 %',
  vatNote: 'Исполнитель применяет упрощённую систему налогообложения и является плательщиком налога на добавленную стоимость по ставке 5 % (пункт 8 статьи 164 Налогового кодекса Российской Федерации); стоимость услуг указана с учётом НДС.',
  education: 'высшее образование – бакалавриат, направление подготовки 37.03.01 Психология, квалификация «Бакалавр»; Негосударственное образовательное частное учреждение высшего образования «Международный университет психолого-педагогических инноваций» (г. Москва); диплом бакалавра 137724 2442638, регистрационный номер 02909',
};

const FONT = 'Times New Roman';
const SZ = 24; // 12 pt

function run(text, opts = {}) {
  return new TextRun({ text, font: FONT, size: opts.size || SZ, bold: !!opts.bold, italics: !!opts.italics, underline: opts.underline ? {} : undefined });
}

function para(text, opts = {}) {
  const runs = Array.isArray(text) ? text : [run(text, opts)];
  return new Paragraph({
    children: runs,
    alignment: opts.align || AlignmentType.JUSTIFIED,
    spacing: { before: opts.before ?? 0, after: opts.after ?? 100, line: 276 },
    indent: opts.noIndent ? undefined : { firstLine: opts.firstLine ?? 709 },
    keepNext: opts.keepNext,
    numbering: opts.numbering,
  });
}

function center(text, opts = {}) {
  return para([run(text, opts)], { ...opts, align: AlignmentType.CENTER, noIndent: true });
}
function right(text, opts = {}) {
  return para([run(text, opts)], { ...opts, align: AlignmentType.RIGHT, noIndent: true });
}
function left(text, opts = {}) {
  return para([run(text, opts)], { ...opts, align: AlignmentType.LEFT, noIndent: true });
}
function h1(text) {
  return new Paragraph({ children: [run(text, { bold: true })], heading: HeadingLevel.HEADING_1, alignment: AlignmentType.CENTER, spacing: { before: 240, after: 120 }, keepNext: true });
}
function h2(text) {
  return new Paragraph({ children: [run(text, { bold: true })], heading: HeadingLevel.HEADING_2, alignment: AlignmentType.LEFT, spacing: { before: 200, after: 100 }, keepNext: true });
}
function bullet(text) {
  return new Paragraph({ children: [run(text)], numbering: { reference: 'bullets', level: 0 }, alignment: AlignmentType.JUSTIFIED, spacing: { after: 60, line: 276 } });
}
function empty() { return new Paragraph({ children: [run('')], spacing: { after: 0 } }); }
function pageBreak() { return new Paragraph({ children: [new PageBreak()] }); }

// Гриф утверждения (правый верхний угол)
function approval(dateText = null, extra = [], num = '1') {
  const lines = ['УТВЕРЖДЕНО', 'приказом индивидуального предпринимателя', 'Морозовой А.М.', `от ${dateText || ORG.approvalDate} № ${num}`, ...extra];
  return lines.map(l => new Paragraph({ children: [run(l)], alignment: AlignmentType.LEFT, indent: { left: 5400 }, spacing: { after: 40 } }));
}

// Простой блок из строк (без красной строки)
function lines(arr, opts = {}) { return arr.map(l => left(l, opts)); }

// Основной текст: массив строк; строки, начинающиеся с "## " — подзаголовок, "- " — маркер, "" — пустая
function body(items) {
  const out = [];
  for (const it of items) {
    if (it === '') { out.push(empty()); continue; }
    if (it.startsWith('## ')) { out.push(h2(it.slice(3))); continue; }
    if (it.startsWith('# ')) { out.push(h1(it.slice(2))); continue; }
    if (it.startsWith('- ')) { out.push(bullet(it.slice(2))); continue; }
    if (it.startsWith('!c ')) { out.push(center(it.slice(3))); continue; }
    if (it.startsWith('!cb ')) { out.push(center(it.slice(4), { bold: true })); continue; }
    if (it.startsWith('!l ')) { out.push(left(it.slice(3))); continue; }
    if (it.startsWith('!r ')) { out.push(right(it.slice(3))); continue; }
    if (it === '!pb') { out.push(pageBreak()); continue; }
    out.push(para(it));
  }
  return out;
}

// Таблица: rows = [[c1,c2,...],...], widths в DXA (сумма = ширина таблицы), первая строка — шапка
function table(rows, widths, opts = {}) {
  const total = widths.reduce((a, b) => a + b, 0);
  const border = { style: BorderStyle.SINGLE, size: 4, color: '000000' };
  return new Table({
    width: { size: total, type: WidthType.DXA },
    columnWidths: widths,
    rows: rows.map((r, ri) => new TableRow({
      tableHeader: ri === 0 && !opts.noHeader,
      children: r.map((c, ci) => new TableCell({
        width: { size: widths[ci], type: WidthType.DXA },
        borders: { top: border, bottom: border, left: border, right: border },
        shading: (ri === 0 && !opts.noHeader) ? { type: ShadingType.CLEAR, fill: 'EDEDED', color: 'auto' } : undefined,
        margins: { top: 60, bottom: 60, left: 100, right: 100 },
        children: (Array.isArray(c) ? c : [c]).map(t => new Paragraph({ children: [run(String(t), { size: opts.size || 22, bold: ri === 0 && !opts.noHeader })], alignment: AlignmentType.LEFT, spacing: { after: 40 } })),
      })),
    })),
  });
}

function signature(label = 'Индивидуальный предприниматель') {
  return [empty(), left(`${label}                                   ${ORG.initials}`), empty()];
}

async function save(filename, children, opts = {}) {
  const doc = new Document({
    creator: ORG.ipShort,
    title: opts.title || filename,
    styles: {
      default: { document: { run: { font: FONT, size: SZ } } },
      paragraphStyles: [
        { id: 'Heading1', name: 'Heading 1', basedOn: 'Normal', next: 'Normal', quickFormat: true, run: { font: FONT, size: 26, bold: true }, paragraph: { spacing: { before: 240, after: 120 }, keepNext: true, alignment: AlignmentType.CENTER } },
        { id: 'Heading2', name: 'Heading 2', basedOn: 'Normal', next: 'Normal', quickFormat: true, run: { font: FONT, size: 24, bold: true }, paragraph: { spacing: { before: 200, after: 100 }, keepNext: true } },
      ],
    },
    numbering: {
      config: [{ reference: 'bullets', levels: [{ level: 0, format: LevelFormat.BULLET, text: '–', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 1068, hanging: 360 } } } }] }],
    },
    sections: [{
      properties: { page: { margin: { top: 1134, bottom: 1134, left: 1418, right: 850 } } },
      children,
    }],
  });
  const buf = await Packer.toBuffer(doc);
  const out = path.join(__dirname, 'out', filename);
  fs.mkdirSync(path.dirname(out), { recursive: true });
  fs.writeFileSync(out, buf);
  return out;
}

module.exports = { ORG, run, para, center, right, left, h1, h2, bullet, empty, pageBreak, approval, lines, body, table, signature, save, AlignmentType };
