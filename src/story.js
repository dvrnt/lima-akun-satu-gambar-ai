'use strict';

const $ = id => document.getElementById(id);
const { accounts, photo, common, pairs, extent } = JSON.parse($('data').textContent);
const copy = Array.from(document.querySelectorAll('[data-en]'), node => [node, node.textContent]);
const sum = key => accounts.reduce((n, row) => n + row[key], 0);
const total = sum('posts');
const matched = sum('matched');
const span = event => event.items.at(-1).delay;
const fast = common.filter(event => span(event) <= 300).length;
const handle = index => '@' + accounts[index].handle;
let example = common.findIndex(event => event.date === '2026-08-01');
let reference = 0;
let english;

const tr = (id, en) => english ? en : id;
const number = (value, options) => value.toLocaleString(tr('id-ID', 'en-US'), options);
function date(value, options = { day: 'numeric', month: 'long', year: 'numeric' }) {
  const day = new Date(value + 'T00:00:00Z');
  return day.toLocaleDateString(tr('id-ID', 'en-GB'), { ...options, timeZone: 'UTC' });
}

function add(parent, tag, className = '', text = '') {
  const node = document.createElement(tag);
  if (className) node.className = className;
  node.textContent = text;
  parent.append(node);
  return node;
}

function renderSummary() {
  const share = number(matched / total, { style: 'percent', maximumFractionDigits: 1 });
  const lead = $('lead');
  lead.replaceChildren(tr('Kelima akun Threads ini bergabung pada April 2026. ', 'All five Threads accounts joined in April 2026. '));
  add(lead, 'strong', '', tr(`${number(matched)} dari ${number(total)} unggahan (${share})`,
                            `${number(matched)} of ${number(total)} posts (${share})`));
  lead.append(tr(' memuat teks yang sama persis dengan unggahan akun lain di kelompok ini dalam selang 48 jam.',
                 ' matched another account’s text in this group word for word within 48 hours.'));
  $('commonNote').textContent = tr(`Untuk ${fast} teks, selang waktu dari unggahan pertama hingga kelima tidak lebih dari lima menit.`,
                                  `For ${fast} of these texts, all five accounts posted within five minutes of one another.`);
  $('scope').textContent = tr(
    `Arsip memuat ${number(total)} unggahan Threads dari ${date(extent[0])} hingga ${date(extent[1])}, berdasarkan lima berkas profil_threads_json. Sebagian riwayat tidak lengkap. Angka ini tidak mewakili seluruh Threads.`,
    `The five profil_threads_json histories contain ${number(total)} archived Threads posts from ${date(extent[0])} to ${date(extent[1])}. Some histories are incomplete. This is not a representative sample of Threads.`);
}

function renderPhoto() {
  const score = number(photo.hive);
  const rows = [...photo.rows].sort((a, b) => a - b).join(', ');
  $('attribution').textContent = tr(`Skor Hive AI tercatat ${score}. Belum ada bukti yang memastikan model pembuat foto ini.`,
                                    `The recorded Hive AI score is ${score}. The image generator has not been independently verified.`);
  $('workbook').textContent = tr(
    `Pada lembar Threads_Target di 20261226 - Account Analysis.xlsx, baris ${rows} mencantumkan “${photo.flag}”, model “${photo.model}” dan skor Hive AI ${score}. Ini satu foto yang sama, bukan lima deteksi independen.`,
    `In 20261226 - Account Analysis.xlsx, sheet Threads_Target, rows ${rows} list “${photo.flag}”, model “${photo.model}” and Hive AI score ${score}. This is one shared image, not five independent detections.`);
  $('bytes').textContent = tr(`Kelima berkas di threads_images_1026 berukuran ${number(photo.bytes)} byte dan identik saat dibandingkan langsung.`,
                              `All five images in threads_images_1026 are ${number(photo.bytes)} bytes each and match byte for byte.`);
  $('sha').textContent = photo.sha256;
  $('record').textContent = tr(`Account Analysis mencatat “${photo.model}” (Gemini 3) dan skor Hive AI ${score} untuk kelima akun. Catatan itu tidak memuat sidik berkas yang diuji.`,
                               `Account Analysis lists “${photo.model}” (Gemini 3) and a Hive AI score of ${score} for all five accounts. It does not identify the tested file by hash.`);
  $('mismatch').textContent = tr(`Sidik berkas F048 di Penelusuran_Sumber_Foto_Profil.xlsx berbeda (${photo.previousHash.slice(0, 12)}…). Sumber asli belum terlacak.`,
                                 `File F048 in Penelusuran_Sumber_Foto_Profil.xlsx has a different hash (${photo.previousHash.slice(0, 12)}…). The original source remains unknown.`);
  $('fullPhoto').alt = tr('Foto profil bersama: potret berbaju batik di taman.', 'Shared profile photo: a portrait in a batik shirt in a garden.');
}

function renderRoster() {
  const max = Math.max(...accounts.map(row => row.posts));
  $('roster').replaceChildren();
  for (const row of [...accounts].sort((a, b) => b.posts - a.posts)) {
    const item = add($('roster'), 'li', 'data-line');
    const name = add(item, 'div', 'person');
    const avatar = add(name, 'img');
    avatar.alt = '';
    avatar.src = $('original').src;
    add(name, 'b', 'handle', '@' + row.handle);
    const joined = add(item, 'span', 'joined');
    add(joined, 'span', 'sr', tr('Bergabung ', 'Joined '));
    joined.append(date(row.joined + '-01', { month: 'long', year: 'numeric' }));
    const bar = add(item, 'div', 'bar');
    bar.setAttribute('aria-hidden', 'true');
    const track = add(bar, 'div', 'stack');
    track.style.width = `${100 * row.posts / max}%`;
    add(track, 'div', 'fill').style.width = `${100 * row.matched / row.posts}%`;
    const count = add(item, 'div', 'numeric fraction');
    add(count, 'b', '', number(row.matched));
    add(count, 'span', 'sr', tr(' unggahan cocok dari ', ' matched posts out of '));
    add(count, 'span', 'slash', ' / ').setAttribute('aria-hidden', 'true');
    add(count, 'span', '', number(row.posts));
  }
}

function renderExample() {
  const event = common[example];
  $('example').value = example;
  $('prev').disabled = example === 0;
  $('next').disabled = example === common.length - 1;
  $('textNumber').textContent = tr(`Teks ${example + 1} dari ${common.length}`, `Text ${example + 1} of ${common.length}`);
  $('quote').replaceChildren();
  for (const fragment of event.text.split(/(#[\p{L}\p{M}\d_]+)/gu)) {
    if (fragment.startsWith('#')) add($('quote'), 'span', 'tag', fragment);
    else $('quote').append(fragment);
  }
  const duration = span(event);
  $('when').replaceChildren(tr('Lima unggahan dalam ', 'Five posts in '));
  add($('when'), 'strong', '', tr(`${duration} detik`, `${duration} seconds`));
  add($('when'), 'span', 'sr', ', ' + date(event.date) + ', ' + $('textNumber').textContent);
  $('times').replaceChildren();
  for (const { account, time, delay, code } of event.items) {
    const row = add($('times'), 'li', 'time-row');
    add(row, 'span', 'handle', handle(account));
    const track = add(row, 'div', 'line');
    track.setAttribute('aria-hidden', 'true');
    add(track, 'div', 'elapsed').style.width = `${100 * delay / duration}%`;
    const link = add(row, 'a', 'post-time', time);
    link.href = `https://www.threads.com/${handle(account)}/post/${code}`;
    link.rel = 'noreferrer noopener';
    link.target = '_blank';
    link.setAttribute('aria-label', tr(`Buka unggahan ${handle(account)}, ${time} WIB di Threads`,
                                       `Open ${handle(account)}’s post at ${time} WIB on Threads`));
    link.insertAdjacentHTML('beforeend', '<svg class="icon" aria-hidden="true"><use href="#external"/></svg>');
  }
}

function renderPairs() {
  $('pairCaption').textContent = tr('Perbandingan dengan ', 'Comparison with ') + handle(reference);
  const headers = [...document.querySelectorAll('#comparison thead th')].map(cell => cell.textContent);
  const max = Math.max(...pairs.map(p => p.pairs));
  $('pairs').replaceChildren();
  for (const p of pairs) {
    if (p.a !== reference && p.b !== reference) continue;
    const other = p.a === reference ? p.b : p.a;
    const row = add($('pairs'), 'tr');
    add(row, 'th', 'handle', handle(other)).scope = 'row';
    [accounts[other].posts, p.texts, p.pairs, p.events].forEach((count, i) => {
      const cell = add(row, 'td');
      add(cell, 'span', 'mobile-label', headers[i + 1]).setAttribute('aria-hidden', 'true');
      const value = add(cell, 'div', 'pair-value');
      if (i === 2) {
        const track = add(value, 'div', 'pair-track');
        track.setAttribute('aria-hidden', 'true');
        add(track, 'div', 'fill').style.width = `${100 * count / max}%`;
      }
      add(value, 'span', 'numeric', number(count));
    });
  }
}

function render() {
  english = location.hash === '#en';
  document.documentElement.lang = tr('id', 'en');
  for (const [node, id] of copy) node.textContent = tr(id, node.dataset.en);
  document.title = document.querySelector('h1').textContent;
  $('otherLanguage').textContent = tr('English', 'Indonesia');
  $('otherLanguage').lang = tr('en', 'id');
  $('example').replaceChildren();
  common.forEach((event, index) => {
    const duplicateDate = common.some(other => other !== event && other.date === event.date);
    const label = date(event.date) + (duplicateDate ? ' · ' + event.items[0].time.slice(0, 5) : '');
    $('example').add(new Option(label, index));
  });
  renderSummary();
  renderPhoto();
  renderRoster();
  renderExample();
  renderPairs();
}

$('fullPhoto').src = $('original').src;
$('inspect').addEventListener('click', () => $('photo').showModal());
$('language').addEventListener('click', () => { location.hash = tr('en', 'id'); });
window.addEventListener('hashchange', render);
$('prev').addEventListener('click', () => { example--; renderExample(); });
$('next').addEventListener('click', () => { example++; renderExample(); });
$('example').addEventListener('change', e => { example = Number(e.target.value); renderExample(); });
accounts.forEach((_, i) => $('reference').add(new Option(handle(i), i)));
$('reference').addEventListener('change', e => { reference = Number(e.target.value); renderPairs(); });
render();
