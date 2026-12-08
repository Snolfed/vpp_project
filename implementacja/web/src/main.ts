// Cienki frontend (część Aplikacji WWW z diagramu 11): wyświetla dane i wywołuje API. Całą logikę ma serwer w Pythonie.

interface Egz { sygnatura: string; stan: string; powodWycofania: string | null; magazyn: string | null }
interface Ksiazka { isbn: string; tytul: string; autor: string; rokWydania: number; egzemplarze: Egz[]; oczekujacy: string[] }
interface Oplata { kwota: number; oplacona: boolean }
interface Wyp {
  numer: number; stan: string; dataWydania: string; terminZwrotu: string; dataZwrotu: string | null;
  czytelnik: string; czytelnikId: number; sygnatura: string; tytul: string; oplata: Oplata | null
}
interface Rewers {
  numer: number; status: string; dataZlozenia: string; przygotowacDo: string; terminOdbioru: string | null;
  student: string; studentId: number; sygnatura: string; tytul: string; wypozyczenie: Wyp | null
}
interface Uzytk {
  id: number; rola: string; imie: string; nazwisko: string; email: string; waznoscKontaDo: string;
  numerIndeksu?: string; aktywny?: boolean; limitKsiazek?: number; kontoWazne?: boolean
}
interface Wpis { nr: string; obiekt: string; operacja: string; wynik?: string; blad?: string }
interface Mail { data: string; od: string; do: string; tresc: string }
interface Stan { dzis: string; ksiazki: Ksiazka[]; rewersy: Rewers[]; wypozyczenia: Wyp[]; skrzynka: Mail[]; uzytkownicy: Uzytk[] }

class BladApi extends Error {
  constructor(tekst: string, public brakEgzemplarza = false) { super(tekst) }
}

let ja = Number(localStorage.getItem('ja') ?? 1);
let stan: Stan;
let slad: { tytul: string; wpisy: Wpis[] } | null = null;
let komunikat: { tekst: string; blad: boolean } | null = null;
let fraza = '';
let wyniki: Ksiazka[] = [];
let brakIsbn: string | null = null;  // książka, dla której UC-02 skończył się brakiem egzemplarza: można zapisać się na listę (UC-18)
let moje: { rewersy: Rewers[]; wypozyczenia: Wyp[] } = { rewersy: [], wypozyczenia: [] };
let rewersy: Rewers[] = [];
let konta: Uzytk[] = [];
let zmienione = new Set<string>();  // obiekty, których stan zmieniła ostatnia akcja

// ---------------------------------------------------------------- pomocnicze

const h = (s: unknown) => String(s ?? '').replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`);
const data = (d: string | null) => d ? d.split('-').reverse().join('.') : '—';
const zl = (k: number) => k.toFixed(2).replace('.', ',') + ' zł';
const $ = (id: string) => document.getElementById(id)!;
const uc = (nr: string) => `<span class="uc">${nr}</span>`;

const KLASA_STANU: Record<string, string> = {
  'Dostępny': 'ok', 'Zrealizowany': 'ok', 'Zakończone': 'ok',
  'Zarezerwowany': 'info', 'Wypożyczony': 'info', 'Złożony': 'info', 'Gotowy do odbioru': 'info', 'Aktywne': 'info',
  'Uszkodzony': 'uwaga', 'Nieodnaleziony': 'uwaga', 'Przetrzymane': 'uwaga', 'Oczekuje na opłatę': 'uwaga',
  'Wycofany': 'wyl', 'Anulowany': 'wyl',
};
const odznaka = (s: string) => `<span class="stan ${KLASA_STANU[s] ?? ''}">${h(s)}</span>`;

function przycisk(akcja: string, tekst: string, dane: Record<string, string | number> = {}, klasa = '') {
  const atrybuty = Object.entries(dane).map(([k, v]) => ` data-${k}="${h(v)}"`).join('');
  return `<button type="button" class="${klasa}" data-akcja="${akcja}"${atrybuty}>${tekst}</button>`;
}

function tabela(naglowki: string[], wiersze: string[], pusta: string) {
  if (!wiersze.length) return `<p class="pusto">${pusta}</p>`;
  return `<div class="przewijanie"><table><thead><tr>${naglowki.map(n => `<th scope="col">${n}</th>`).join('')}</tr></thead>
    <tbody>${wiersze.join('')}</tbody></table></div>`;
}

// ---------------------------------------------------------------- komunikacja z API

async function api<T>(metoda: string, url: string, body?: object, tytulSladu?: string): Promise<T> {
  const r = await fetch(url, {
    method: metoda,
    headers: { 'Content-Type': 'application/json', 'X-Uzytkownik': String(ja) },
    body: body ? JSON.stringify(body) : undefined,
  });
  const odp = await r.json();
  if (tytulSladu && odp.slad) slad = { tytul: tytulSladu, wpisy: odp.slad };
  if (!r.ok) throw new BladApi(typeof odp.detail === 'string' ? odp.detail : 'Sprawdź dane w formularzu.', odp.brakEgzemplarza);
  return odp.wynik as T;
}

function migawka(s: Stan) {
  const m = new Map<string, string>();
  s.ksiazki.forEach(k => k.egzemplarze.forEach(e => m.set('e' + e.sygnatura, e.stan)));
  s.rewersy.forEach(r => m.set('r' + r.numer, r.status));
  s.wypozyczenia.forEach(w => m.set('w' + w.numer, w.stan));
  return m;
}

async function zaladuj() {
  const przed = stan ? migawka(stan) : null;
  const uzytkownicy = await (await fetch('/api/uzytkownicy')).json() as Uzytk[];
  if (!uzytkownicy.some(u => u.id === ja)) ja = uzytkownicy[0].id;
  stan = await (await fetch('/api/stan')).json();
  const rola = uzytkownicy.find(u => u.id === ja)!.rola;
  wyniki = await api<Ksiazka[]>('GET', `/api/katalog?fraza=${encodeURIComponent(fraza)}`);
  if (rola === 'Student') moje = await api('GET', '/api/moje');
  if (rola === 'Bibliotekarz') rewersy = await api('GET', '/api/rewersy');
  if (rola === 'Administrator') konta = await api('GET', '/api/konta');
  const po = migawka(stan);
  zmienione = new Set(przed ? [...po].filter(([k, v]) => przed.has(k) && przed.get(k) !== v || !przed.has(k)).map(([k]) => k) : []);
  rysuj(uzytkownicy, rola);
}

async function wykonaj(tytul: string, metoda: string, url: string, body?: object, ok = 'Gotowe.') {
  try {
    await api(metoda, url, body, tytul);
    komunikat = { tekst: ok, blad: false };
    brakIsbn = null;
  } catch (e) {
    const b = e as BladApi;
    komunikat = { tekst: b.message, blad: true };
    brakIsbn = b.brakEgzemplarza && body && 'isbn' in body ? String((body as { isbn: string }).isbn) : null;
  }
  await zaladuj();
}

// ---------------------------------------------------------------- widoki ról

function widokKatalogu(rola: string) {
  const wiersze = wyniki.map(k => {
    const dostepne = k.egzemplarze.filter(e => e.stan === 'Dostępny').length;
    let akcja = '';
    if (rola === 'Student') {
      akcja = brakIsbn === k.isbn
        ? przycisk('oczekuj', 'Powiadom mnie e-mailem', { isbn: k.isbn }, 'wazny') + ' ' + uc('UC-18')
        : przycisk('zamow', 'Zamów', { isbn: k.isbn }) + ' ' + uc('UC-02');
    }
    return `<tr><td><strong>${h(k.tytul)}</strong><br><small>ISBN ${h(k.isbn)}</small></td><td>${h(k.autor)}</td><td>${k.rokWydania}</td>
      <td>${dostepne} z ${k.egzemplarze.length}${k.oczekujacy.length ? `<br><small>czeka: ${k.oczekujacy.length}</small>` : ''}</td>
      ${rola === 'Student' ? `<td>${akcja}</td>` : ''}</tr>`;
  });
  const naglowki = ['Książka', 'Autor', 'Rok', 'Dostępne'].concat(rola === 'Student' ? ['Akcja'] : []);
  return `<section><h2>Katalog ${uc('UC-01')}</h2>
    <form data-form="szukaj" class="w-linii"><label>Szukaj w tytule, autorze lub ISBN
      <input name="fraza" type="search" value="${h(fraza)}"></label><button>Szukaj</button></form>
    ${tabela(naglowki, wiersze, 'Nie ma pasujących książek. Zmień szukany tekst (UC-01, 3a).')}</section>`;
}

function widokStudenta(u: Uzytk) {
  const r = moje.rewersy.map(x => `<tr class="${zmienione.has('r' + x.numer) ? 'zmiana' : ''}"><td>${x.numer}</td><td>${h(x.tytul)} <small>(${h(x.sygnatura)})</small></td>
    <td>${odznaka(x.status)}</td><td>${data(x.terminOdbioru)}</td>
    <td>${x.status === 'Gotowy do odbioru' ? przycisk('przedluz', 'Przedłuż odbiór', { rodzaj: 'rewers', numer: x.numer }) + ' ' + uc('UC-17') : ''}</td></tr>`);
  const w = moje.wypozyczenia.map(x => `<tr class="${zmienione.has('w' + x.numer) ? 'zmiana' : ''}"><td>${x.numer}</td><td>${h(x.tytul)} <small>(${h(x.sygnatura)})</small></td>
    <td>${odznaka(x.stan)}</td><td>${data(x.terminZwrotu)}</td><td>${x.oplata ? zl(x.oplata.kwota) + (x.oplata.oplacona ? ' (opłacona)' : '') : '—'}</td>
    <td>${x.stan === 'Aktywne' ? przycisk('przedluz', 'Przedłuż zwrot', { rodzaj: 'wypozyczenie', numer: x.numer }) + ' ' + uc('UC-17') : ''}</td></tr>`);
  return `<section><h2>Moje zamówienia i wypożyczenia ${uc('UC-03')}</h2>
    <p class="konto">Konto ${u.kontoWazne ? 'aktywne' : '<strong>nieaktywne lub nieważne</strong>'}, ważne do ${data(u.waznoscKontaDo)}, limit książek: ${u.limitKsiazek}.</p>
    <h3>Rewersy</h3>${tabela(['Nr', 'Książka', 'Stan', 'Odbiór do', ''], r, 'Nie masz zamówień (UC-03, 2a).')}
    <h3>Wypożyczenia</h3>${tabela(['Nr', 'Książka', 'Stan', 'Zwrot do', 'Opłata', ''], w, 'Nie masz wypożyczeń (UC-03, 2a).')}</section>`;
}

function widokBibliotekarza() {
  const r = rewersy.map(x => {
    let akcje = '';
    if (x.status === 'Złożony') {
      akcje = przycisk('przygotuj', 'Znaleziono', { numer: x.numer, odnaleziony: 1 }) + przycisk('przygotuj', 'Nie znaleziono', { numer: x.numer, odnaleziony: 0 }, 'drugorzedny')
        + ' ' + uc('UC-05') + '<br>' + przycisk('anuluj', 'Anuluj rewers', { numer: x.numer }, 'drugorzedny') + ' ' + uc('UC-04');
    } else if (x.status === 'Gotowy do odbioru') {
      akcje = przycisk('wydaj', 'Wydaj książkę', { numer: x.numer }) + ' ' + uc('UC-06');
    }
    return `<tr class="${zmienione.has('r' + x.numer) ? 'zmiana' : ''}"><td>${x.numer}</td><td>${h(x.student)}</td><td>${h(x.tytul)} <small>(${h(x.sygnatura)})</small></td>
      <td>${odznaka(x.status)}<br><small>${x.status === 'Złożony' ? 'przygotować do ' + data(x.przygotowacDo) : x.terminOdbioru ? 'odbiór do ' + data(x.terminOdbioru) : ''}</small></td>
      <td class="akcje">${akcje}</td></tr>`;
  });
  const w = rewersy.filter(x => x.wypozyczenie).map(x => x.wypozyczenie!).map(x => {
    let akcje = '';
    if (x.stan === 'Aktywne' || x.stan === 'Przetrzymane') {
      akcje = `<label class="pole-wyboru"><input type="checkbox" id="usz-${x.numer}"> uszkodzony ${uc('UC-16')}</label>`
        + przycisk('zwrot', 'Przyjmij zwrot', { numer: x.numer }) + ' ' + uc('UC-07');
    } else if (x.stan === 'Oczekuje na opłatę') {
      akcje = przycisk('wplata', 'Potwierdź wpłatę', { numer: x.numer }) + ' ' + uc('UC-15');
    }
    return `<tr class="${zmienione.has('w' + x.numer) ? 'zmiana' : ''}"><td>${x.numer}</td><td>${h(x.czytelnik)}</td><td>${h(x.tytul)} <small>(${h(x.sygnatura)})</small></td>
      <td>${odznaka(x.stan)}<br><small>zwrot do ${data(x.terminZwrotu)}</small></td>
      <td>${x.oplata ? zl(x.oplata.kwota) + (x.oplata.oplacona ? ' (opłacona)' : '') : '—'}</td><td class="akcje">${akcje}</td></tr>`;
  });
  const egzemplarze = wyniki.flatMap(k => k.egzemplarze.map(e => ({ ...e, tytul: k.tytul })));
  const e = egzemplarze.map(x => `<tr class="${zmienione.has('e' + x.sygnatura) ? 'zmiana' : ''}"><td>${h(x.sygnatura)}</td><td>${h(x.tytul)}</td><td>${h(x.magazyn ?? '—')}</td>
    <td>${odznaka(x.stan)}${x.powodWycofania ? `<br><small>${h(x.powodWycofania)}</small>` : ''}</td>
    <td>${x.stan === 'Uszkodzony' ? przycisk('napraw', 'Napraw', { sygnatura: x.sygnatura }) : ''}
        ${x.stan === 'Nieodnaleziony' ? przycisk('odnajdz', 'Odnaleziono', { sygnatura: x.sygnatura }) : ''}</td></tr>`);
  const doWycofania = egzemplarze.filter(x => ['Dostępny', 'Uszkodzony', 'Nieodnaleziony'].includes(x.stan));
  const magazyny = [...new Set(egzemplarze.map(x => x.magazyn).filter(Boolean))].sort() as string[];
  return `<section><h2>Rewersy ${uc('UC-04')}</h2>${tabela(['Nr', 'Student', 'Książka', 'Stan', 'Akcje'], r, 'Nie ma rewersów (UC-04, 2a).')}</section>
    <section><h2>Wypożyczenia ${uc('UC-07')}</h2>${tabela(['Nr', 'Czytelnik', 'Książka', 'Stan', 'Opłata', 'Akcje'], w, 'Nie ma wypożyczeń.')}</section>
    <section><h2>Egzemplarze</h2>${tabela(['Sygnatura', 'Książka', 'Magazyn', 'Stan', ''], e, 'Brak egzemplarzy.')}
      <h3>Wycofanie egzemplarza ${uc('UC-09')} ${uc('UC-10')} ${uc('UC-11')}</h3>
      <form data-form="wycofaj" class="siatka">
        <label>Egzemplarz<select name="sygnatura" required>${doWycofania.map(x => `<option value="${h(x.sygnatura)}">${h(x.sygnatura)}: ${h(x.tytul)} (${h(x.stan)})</option>`).join('')}</select></label>
        <label>Rodzaj<select name="wariant">
          <option value="UC-09">UC-09: inny powód</option><option value="UC-10">UC-10: zużycie (egzemplarz dostępny)</option>
          <option value="UC-11">UC-11: zniszczenie (egzemplarz uszkodzony)</option></select></label>
        <label>Powód lub opis zużycia<input name="powod" maxlength="300"></label>
        <button>Wycofaj</button></form></section>
    <section><h2>Nowa książka ${uc('UC-08')}</h2>
      <form data-form="ksiazka" class="siatka">
        <label>ISBN<input name="isbn" required maxlength="20"></label><label>Tytuł<input name="tytul" required maxlength="200"></label>
        <label>Autor<input name="autor" required maxlength="200"></label><label>Rok wydania<input name="rokWydania" type="number" required></label>
        <button>Dodaj książkę</button></form>
      <h3>Nowe egzemplarze</h3>
      <form data-form="egzemplarze" class="siatka">
        <label>Książka<select name="isbn">${wyniki.map(k => `<option value="${h(k.isbn)}">${h(k.tytul)}</option>`).join('')}</select></label>
        <label>Sygnatury (po przecinku)<input name="sygnatury" required placeholder="np. F-1, F-2"></label>
        <label>Magazyn<select name="magazyn">${(magazyny.length ? magazyny : ['M1']).map(m => `<option>${h(m)}</option>`).join('')}</select></label>
        <button>Dodaj egzemplarze</button></form></section>`;
}

function widokAdministratora() {
  const wiersze = konta.map(u => {
    const stanKonta = u.rola !== 'Student' ? '—' : !u.aktywny ? 'zablokowane' : u.kontoWazne ? 'aktywne' : 'wygasło';
    return `<tr><td>${u.id}</td><td>${h(u.imie)} ${h(u.nazwisko)}<br><small>${h(u.email)}</small></td><td>${h(u.rola)}</td>
      <td>${data(u.waznoscKontaDo)}</td><td>${stanKonta}${u.limitKsiazek ? `<br><small>limit ${u.limitKsiazek}</small>` : ''}</td>
      <td>${u.rola === 'Student' && u.aktywny ? przycisk('zablokuj', 'Zablokuj', { id: u.id }, 'drugorzedny') : ''}</td></tr>`;
  });
  return `<section><h2>Konta użytkowników ${uc('UC-12')}</h2>${tabela(['Id', 'Użytkownik', 'Rola', 'Ważne do', 'Stan', ''], wiersze, 'Brak kont.')}
    <h3>Nowe konto</h3>
    <form data-form="konto" class="siatka">
      <label>Rola<select name="rola"><option>Student</option><option>Bibliotekarz</option><option>Administrator</option></select></label>
      <label>Imię<input name="imie" required maxlength="100"></label><label>Nazwisko<input name="nazwisko" required maxlength="100"></label>
      <label>E-mail<input name="email" required maxlength="200"></label>
      <label>Konto ważne do<input name="waznoscKontaDo" type="date" required></label>
      <label>Nr indeksu (student)<input name="numerIndeksu" maxlength="20"></label>
      <label>Limit książek (student)<input name="limitKsiazek" type="number" value="5" min="1"></label>
      <label>Nr pracownika (bibliotekarz)<input name="numerPracownika" maxlength="20"></label>
      <button>Utwórz konto</button></form></section>`;
}

// ---------------------------------------------------------------- panel prezentacji

function panel() {
  const wpisy = slad?.wpisy.map(w => {
    const glebokosc = w.nr.replace('*', '').split('.').length - 1;
    return `<li style="--g:${glebokosc}" class="${w.blad ? 'odmowa' : ''}"><code>${h(w.nr)}</code>
      <span>${w.obiekt ? `<span class="obiekt">${h(w.obiekt)}</span>.` : ''}${h(w.operacja)}${w.wynik ? ` <span class="wynik">→ ${h(w.wynik)}</span>` : ''}
      ${w.blad ? `<br><strong>odmowa:</strong> ${h(w.blad)}` : ''}</span></li>`;
  }).join('') ?? '';
  const egz = stan.ksiazki.flatMap(k => k.egzemplarze.map(e => `<tr class="${zmienione.has('e' + e.sygnatura) ? 'zmiana' : ''}"><td>${h(e.sygnatura)}</td><td>${h(k.tytul)}</td><td>${odznaka(e.stan)}</td></tr>`));
  const rew = stan.rewersy.map(r => `<tr class="${zmienione.has('r' + r.numer) ? 'zmiana' : ''}"><td>${r.numer}</td><td>${h(r.student)}, ${h(r.sygnatura)}</td><td>${odznaka(r.status)}</td></tr>`);
  const wyp = stan.wypozyczenia.map(w => `<tr class="${zmienione.has('w' + w.numer) ? 'zmiana' : ''}"><td>${w.numer}</td><td>${h(w.czytelnik)}, ${h(w.sygnatura)}</td><td>${odznaka(w.stan)}</td></tr>`);
  const maile = stan.skrzynka.slice(0, 6).map(m => `<li><small>${data(m.data)} · do ${h(m.do)}</small><br>${h(m.tresc)}</li>`).join('');
  return `<section class="slad"><h2>Wywołane operacje</h2>
      ${slad ? `<p class="tytul-sladu">${h(slad.tytul)}</p>${wpisy ? `<ol>${wpisy}</ol>` : '<p class="pusto">Ta akcja nie wywołała operacji z diagramu klas.</p>'}`
             : '<p class="pusto">Wykonaj akcję po lewej. Tu pojawią się wywołane operacje z numerami takimi jak na diagramach 08 i 09.</p>'}</section>
    <section><h2>Stany obiektów</h2>
      <h3>Egzemplarze <small>diagram 05</small></h3>${tabela(['Sygn.', 'Książka', 'Stan'], egz, '—')}
      <h3>Rewersy <small>diagram 06</small></h3>${tabela(['Nr', 'Kto, egzemplarz', 'Stan'], rew, '—')}
      <h3>Wypożyczenia <small>diagram 07</small></h3>${tabela(['Nr', 'Kto, egzemplarz', 'Stan'], wyp, '—')}</section>
    <section><h2>Skrzynka Systemu poczty</h2>${maile ? `<ul class="maile">${maile}</ul>` : '<p class="pusto">Brak wiadomości.</p>'}</section>`;
}

function rysuj(uzytkownicy: Uzytk[], rola: string) {
  const u = uzytkownicy.find(x => x.id === ja)!;
  $('ja').innerHTML = ['Student', 'Bibliotekarz', 'Administrator'].map(r => `<optgroup label="${r}">${uzytkownicy.filter(x => x.rola === r)
    .map(x => `<option value="${x.id}"${x.id === ja ? ' selected' : ''}>${h(x.imie)} ${h(x.nazwisko)}</option>`).join('')}</optgroup>`).join('');
  $('dzis').textContent = data(stan.dzis);
  $('komunikat').innerHTML = komunikat ? `<p class="${komunikat.blad ? 'blad' : 'sukces'}">${h(komunikat.tekst)}</p>` : '';
  const widokRoli = rola === 'Student' ? widokStudenta(u) : rola === 'Bibliotekarz' ? widokBibliotekarza() : widokAdministratora();
  $('widok').innerHTML = (rola === 'Administrator' ? '' : widokKatalogu(rola)) + widokRoli;
  $('panel').innerHTML = panel();
}

// ---------------------------------------------------------------- zdarzenia

document.addEventListener('click', e => {
  const b = (e.target as HTMLElement).closest<HTMLButtonElement>('button[data-akcja]');
  if (!b) return;
  const d = b.dataset;
  const n = Number(d.numer);
  const akcje: Record<string, () => Promise<void>> = {
    zegar: () => wykonaj(`Upływ czasu: +${d.dni} dni (zdarzenia at(...), diagram 06)`, 'POST', '/api/zegar', { dni: Number(d.dni) }, 'Czas przesunięty.'),
    reset: () => { fraza = ''; slad = null; return wykonaj('Dane startowe', 'POST', '/api/reset', undefined, 'Przywrócono dane startowe.') },
    zamow: () => wykonaj('UC-02 Zamówienie książki (porównaj z diagramem 08)', 'POST', '/api/zamowienia', { isbn: d.isbn }, 'Zamówienie przyjęte: rewers ma stan „Złożony”.'),
    oczekuj: () => wykonaj('UC-18 Zapis na listę oczekujących', 'POST', '/api/oczekujacy', { isbn: d.isbn }, 'Zapisano. Dostaniesz e-mail, gdy książka będzie dostępna.'),
    przedluz: () => wykonaj('UC-17 Przedłużenie terminu (z UC-14)', 'POST', '/api/przedluz', { rodzaj: d.rodzaj, numer: n }, 'Termin przedłużony.'),
    przygotuj: () => wykonaj(`UC-05 Przygotowanie rewersu nr ${n}`, 'POST', `/api/rewersy/${n}/przygotuj`, { odnaleziony: d.odnaleziony === '1' }),
    anuluj: () => wykonaj(`UC-04 Anulowanie rewersu nr ${n}`, 'POST', `/api/rewersy/${n}/anuluj`, undefined, 'Rewers anulowany.'),
    wydaj: () => wykonaj(`UC-06 Wydanie książki (rewers nr ${n})`, 'POST', `/api/rewersy/${n}/wydaj`, undefined, 'Książka wydana.'),
    zwrot: () => {
      const uszkodzony = (document.getElementById(`usz-${n}`) as HTMLInputElement | null)?.checked ?? false;
      return wykonaj(`UC-07 Przyjęcie zwrotu nr ${n} (porównaj z diagramem 09)`, 'POST', `/api/wypozyczenia/${n}/zwrot`, { uszkodzony }, 'Zwrot przyjęty.');
    },
    wplata: () => wykonaj(`UC-15 Potwierdzenie wpłaty (wypożyczenie nr ${n})`, 'POST', `/api/wypozyczenia/${n}/wplata`, undefined, 'Wpłata potwierdzona.'),
    napraw: () => wykonaj(`Naprawa egzemplarza ${d.sygnatura} (diagram 05)`, 'POST', `/api/egzemplarze/${d.sygnatura}/napraw`, undefined, 'Egzemplarz znów jest dostępny.'),
    odnajdz: () => wykonaj(`Odnalezienie egzemplarza ${d.sygnatura} (diagram 05)`, 'POST', `/api/egzemplarze/${d.sygnatura}/odnajdz`, undefined, 'Egzemplarz znów jest dostępny.'),
    zablokuj: () => wykonaj(`UC-12 Blokada konta ${d.id}`, 'POST', `/api/konta/${d.id}/zablokuj`, undefined, 'Konto zablokowane.'),
  };
  akcje[d.akcja!]?.();
});

document.addEventListener('submit', e => {
  const f = e.target as HTMLFormElement;
  e.preventDefault();
  const p = Object.fromEntries(new FormData(f)) as Record<string, string>;
  const formularze: Record<string, () => Promise<void>> = {
    szukaj: () => { fraza = p.fraza; return wykonaj(`UC-01 Wyszukiwanie: „${fraza}”`, 'GET', `/api/katalog?fraza=${encodeURIComponent(fraza)}`, undefined, `Znaleziono książki dla „${fraza}”.`) },
    wycofaj: () => wykonaj(`${p.wariant} Wycofanie egzemplarza ${p.sygnatura}`, 'POST', `/api/egzemplarze/${encodeURIComponent(p.sygnatura)}/wycofaj`,
      { wariant: p.wariant, powod: p.powod }, 'Egzemplarz wycofany.'),
    ksiazka: () => wykonaj('UC-08 Dodanie książki', 'POST', '/api/ksiazki', { ...p, rokWydania: Number(p.rokWydania) }, 'Książka dodana. Teraz dodaj jej egzemplarze.'),
    egzemplarze: () => wykonaj('UC-08 Dodanie egzemplarzy', 'POST', `/api/ksiazki/${encodeURIComponent(p.isbn)}/egzemplarze`,
      { sygnatury: p.sygnatury.split(','), magazyn: p.magazyn }, 'Egzemplarze dodane.'),
    konto: () => wykonaj('UC-12 Utworzenie konta', 'POST', '/api/konta', { ...p, limitKsiazek: Number(p.limitKsiazek || 5) }, 'Konto utworzone.'),
  };
  formularze[f.dataset.form!]?.();
});

document.addEventListener('change', e => {
  const s = e.target as HTMLSelectElement;
  if (s.id !== 'ja') return;
  ja = Number(s.value);
  localStorage.setItem('ja', String(ja));
  komunikat = null; brakIsbn = null; slad = null;
  zaladuj();
});

zaladuj();
