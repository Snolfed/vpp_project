"""Komponent Aplikacja WWW (diagram 11): obsługa żądań z przeglądarki.

Nie ma tu logiki biblioteki. Endpointy tylko wywołują interfejsy komponentów usługowych:
IObslugaWypozyczen (Wypozyczalnia), IKatalog (KatalogKsiazek) i IKonta (KontaUzytkownikow).
Uruchomienie: python -m uvicorn app.main:app  (w folderze implementacja), potem http://localhost:8000
"""
from datetime import date, timedelta
from pathlib import Path
from types import SimpleNamespace
from typing import Literal

from fastapi import Depends, FastAPI, Header, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from . import slad
from .dane import DaneBiblioteki, NieZnaleziono, daneStartowe
from .katalog import KatalogKsiazek
from .konta import BrakDostepu, KontaUzytkownikow
from .model import (Administrator, Bibliotekarz, BrakEgzemplarza, Egzemplarz, Ksiazka, Odmowa, Rewers, Student, Uzytkownik, Wypozyczenie,
                    zegar)
from .powiadomienia import PowiadomieniaEmail
from .wypozyczalnia import ustawPowiadomienia

SYS = SimpleNamespace()


def reset(dzis: date | None = None) -> None:
    """Składa komponenty jak na diagramie 11 i wczytuje dane startowe."""
    SYS.poczta = PowiadomieniaEmail('biblioteka@uczelnia.example')
    ustawPowiadomienia(SYS.poczta)
    SYS.dane: DaneBiblioteki = daneStartowe(dzis or date.today())
    SYS.konta = KontaUzytkownikow(SYS.dane)
    SYS.katalog = KatalogKsiazek(SYS.dane)
    slad.wyczysc()


def wypozyczalnia():
    return SYS.dane.biblioteka.wypozyczalnia


reset()
app = FastAPI(title='Biblioteka uczelniana')


# ---------------------------------------------------------------- błędy

def _blad(status: int, e: Exception) -> JSONResponse:
    return JSONResponse(status_code=status, content={'detail': str(e), 'brakEgzemplarza': isinstance(e, BrakEgzemplarza),
                                                     'slad': slad.pobierz()})


@app.exception_handler(Odmowa)
def _odmowa(_: Request, e: Odmowa):
    return _blad(403 if isinstance(e, BrakDostepu) else 409, e)


@app.exception_handler(NieZnaleziono)
def _nie_znaleziono(_: Request, e: NieZnaleziono):
    return _blad(404, e)


# ---------------------------------------------------------------- logowanie i role

def ja(x_uzytkownik: int = Header(description='Id użytkownika wybranego z listy (decyzja C5)')) -> Uzytkownik:
    slad.wyczysc()  # każde żądanie zaczyna nowy ślad
    return SYS.konta.pobierzUzytkownika(x_uzytkownik)


def rola(klasa: type):
    def sprawdz(u: Uzytkownik = Depends(ja)):
        SYS.konta.sprawdzDostep(u, klasa)
        return u
    return Depends(sprawdz)


def odp(wynik=None) -> dict:
    return {'wynik': wynik, 'slad': slad.pobierz()}


# ---------------------------------------------------------------- zamiana obiektów na JSON

def j_uzytkownik(u: Uzytkownik) -> dict:
    d = {'id': u.id, 'rola': type(u).__name__, 'imie': u.imie, 'nazwisko': u.nazwisko, 'email': u.email,
         'waznoscKontaDo': u.waznoscKontaDo.isoformat()}
    if isinstance(u, Student):
        d |= {'numerIndeksu': u.numerIndeksu, 'aktywny': u.aktywny, 'limitKsiazek': u.limitKsiazek,
              'kontoWazne': u.aktywny and u._kontoNieWygaslo()}
    return d


def j_egzemplarz(e: Egzemplarz) -> dict:
    magazyn = next((m.kod for m in SYS.dane.biblioteka.magazyny if e in m.zasob), None)
    return {'sygnatura': e.sygnatura, 'stan': e.stan.value, 'powodWycofania': e.powodWycofania, 'magazyn': magazyn}


def j_ksiazka(k: Ksiazka) -> dict:
    return {'isbn': k.isbn, 'tytul': k.tytul, 'autor': k.autor, 'rokWydania': k.rokWydania,
            'egzemplarze': [j_egzemplarz(e) for e in k.egzemplarze],
            'oczekujacy': [o.student.pobierzPelneNazwisko() for o in k.oczekiwania]}


def j_rewers(r: Rewers) -> dict:
    return {'numer': r.numer, 'status': r.status.value, 'dataZlozenia': r.dataZlozenia.isoformat(),
            'przygotowacDo': (r.dataZlozenia + timedelta(days=wypozyczalnia().dniNaPrzygotowanie)).isoformat(),
            'terminOdbioru': r.terminOdbioru and r.terminOdbioru.isoformat(),
            'student': r.student.pobierzPelneNazwisko(), 'studentId': r.student.id,
            'sygnatura': r.egzemplarz.sygnatura, 'tytul': r.egzemplarz.ksiazka.tytul,
            # bibliotekarz znajduje wypożyczenie przez rewers (asocjacja „skutkuje”), bo IObslugaWypozyczen nie ma listy wszystkich wypożyczeń
            'wypozyczenie': r.wypozyczenie and j_wypozyczenie(r.wypozyczenie)}


def j_wypozyczenie(w: Wypozyczenie) -> dict:
    return {'numer': w.numer, 'stan': w.stan, 'dataWydania': w.dataWydania.isoformat(), 'terminZwrotu': w.terminZwrotu.isoformat(),
            'dataZwrotu': w.dataZwrotu and w.dataZwrotu.isoformat(),
            'czytelnik': w.czytelnik.pobierzPelneNazwisko(), 'czytelnikId': w.czytelnik.id,
            'sygnatura': w.egzemplarz.sygnatura, 'tytul': w.egzemplarz.ksiazka.tytul,
            'oplata': w.oplata and {'kwota': w.oplata.kwota, 'oplacona': w.oplata.oplacona}}


# ---------------------------------------------------------------- panel prezentacji (bez logowania)

@app.get('/api/uzytkownicy')
def uzytkownicy():
    return [j_uzytkownik(u) for u in SYS.dane.uzytkownicy.values()]


@app.get('/api/stan')
def stan():
    """Stany wszystkich obiektów dla panelu prezentacji. To widok pokazowy, a nie widok żadnego aktora."""
    w = wypozyczalnia()
    return {'dzis': zegar.dzis().isoformat(), 'ksiazki': [j_ksiazka(k) for k in SYS.dane.biblioteka.katalog.ksiazki],
            'rewersy': [j_rewers(r) for r in w.rewersy], 'wypozyczenia': [j_wypozyczenie(x) for x in w.wypozyczenia],
            'skrzynka': SYS.poczta.skrzynka[::-1], 'uzytkownicy': uzytkownicy()}


class Przesuniecie(BaseModel):
    dni: int = Field(ge=1, le=60)


@app.post('/api/zegar')
def przesun_zegar(p: Przesuniecie):
    """Przesuwa symulowany czas dzień po dniu i uruchamia zdarzenia at(terminOdbioru) z diagramu 06."""
    slad.wyczysc()
    for _ in range(p.dni):
        zegar.dzien += timedelta(days=1)
        wypozyczalnia().obsluzZdarzeniaCzasowe(zegar.dzien)
    return odp(zegar.dzis().isoformat())


@app.post('/api/reset')
def reset_danych():
    reset()
    return odp()


# ---------------------------------------------------------------- UC-01: każdy zalogowany

@app.get('/api/katalog')
def wyszukaj(fraza: str = '', u: Uzytkownik = Depends(ja)):
    return odp([j_ksiazka(k) for k in SYS.katalog.wyszukaj(fraza)])


# ---------------------------------------------------------------- student

class WyborKsiazki(BaseModel):
    isbn: str


@app.post('/api/zamowienia')
def zamow(b: WyborKsiazki, s: Student = rola(Student)):
    """UC-02 (z UC-13 i UC-14)."""
    return odp(j_rewers(wypozyczalnia().zamowKsiazke(s, SYS.dane.ksiazka(b.isbn))))


@app.post('/api/oczekujacy')
def zapisz_oczekujacego(b: WyborKsiazki, s: Student = rola(Student)):
    """UC-18."""
    wypozyczalnia().zapiszOczekujacego(s, SYS.dane.ksiazka(b.isbn))
    return odp()


@app.get('/api/moje')
def moje(s: Student = rola(Student)):
    """UC-03: student widzi tylko swoje dane."""
    w = wypozyczalnia()
    return odp({'rewersy': [j_rewers(r) for r in w.pobierzRewersy(s)],
                'wypozyczenia': [j_wypozyczenie(x) for x in w.pobierzWypozyczenia(s)]})


class Przedluzenie(BaseModel):
    rodzaj: Literal['rewers', 'wypozyczenie']
    numer: int


@app.post('/api/przedluz')
def przedluz(b: Przedluzenie, s: Student = rola(Student)):
    """UC-17: student może przedłużyć tylko własny termin."""
    pozycja = SYS.dane.rewers(b.numer) if b.rodzaj == 'rewers' else SYS.dane.wypozyczenie(b.numer)
    if (pozycja.student if b.rodzaj == 'rewers' else pozycja.czytelnik) is not s:
        raise BrakDostepu('Student może przedłużyć tylko własny termin (UC-17).')
    return odp(wypozyczalnia().przedluzTermin(pozycja))


# ---------------------------------------------------------------- bibliotekarz

@app.get('/api/rewersy')
def rewersy(u: Bibliotekarz = rola(Bibliotekarz)):
    """UC-04."""
    return odp([j_rewers(r) for r in wypozyczalnia().przegladajRewersy()])


@app.post('/api/rewersy/{numer}/anuluj')
def anuluj(numer: int, u: Bibliotekarz = rola(Bibliotekarz)):
    """UC-04, przepływ 4a."""
    wypozyczalnia().anulujRewers(SYS.dane.rewers(numer))
    return odp()


class Przygotowanie(BaseModel):
    odnaleziony: bool


@app.post('/api/rewersy/{numer}/przygotuj')
def przygotuj(numer: int, b: Przygotowanie, u: Bibliotekarz = rola(Bibliotekarz)):
    """UC-05."""
    wypozyczalnia().przygotujRewers(SYS.dane.rewers(numer), b.odnaleziony)
    return odp()


@app.post('/api/rewersy/{numer}/wydaj')
def wydaj(numer: int, u: Bibliotekarz = rola(Bibliotekarz)):
    """UC-06."""
    return odp(j_wypozyczenie(wypozyczalnia().wydajKsiazke(SYS.dane.rewers(numer), u)))


class Zwrot(BaseModel):
    uszkodzony: bool = False


@app.post('/api/wypozyczenia/{numer}/zwrot')
def zwrot(numer: int, b: Zwrot, u: Bibliotekarz = rola(Bibliotekarz)):
    """UC-07 z UC-15 i UC-16."""
    w = SYS.dane.wypozyczenie(numer)
    wypozyczalnia().przyjmijZwrot(w, b.uszkodzony)
    return odp(j_wypozyczenie(w))


@app.post('/api/wypozyczenia/{numer}/wplata')
def wplata(numer: int, u: Bibliotekarz = rola(Bibliotekarz)):
    """UC-15: potwierdzenie wpłaty."""
    wypozyczalnia().potwierdzWplate(SYS.dane.wypozyczenie(numer))
    return odp()


class NowaKsiazka(BaseModel):
    isbn: str = Field(max_length=20)
    tytul: str = Field(max_length=200)
    autor: str = Field(max_length=200)
    rokWydania: int


@app.post('/api/ksiazki')
def dodaj_ksiazke(b: NowaKsiazka, u: Bibliotekarz = rola(Bibliotekarz)):
    """UC-08, kroki 1–3."""
    return odp(j_ksiazka(SYS.katalog.dodajKsiazke(b.isbn, b.tytul, b.autor, b.rokWydania)))


class NoweEgzemplarze(BaseModel):
    sygnatury: list[str] = Field(max_length=50)
    magazyn: str


@app.post('/api/ksiazki/{isbn}/egzemplarze')
def dodaj_egzemplarze(isbn: str, b: NoweEgzemplarze, u: Bibliotekarz = rola(Bibliotekarz)):
    """UC-08, kroki 4–5: po dodaniu egzemplarzy Wypozyczalnia powiadamia oczekujących."""
    nowe = SYS.katalog.dodajEgzemplarze(isbn, b.sygnatury, b.magazyn)
    wypozyczalnia().powiadomOczekujacych(nowe[0])
    return odp([j_egzemplarz(e) for e in nowe])


class Wycofanie(BaseModel):
    wariant: Literal['UC-09', 'UC-10', 'UC-11']
    powod: str = Field('', max_length=300)


@app.post('/api/egzemplarze/{sygnatura}/wycofaj')
def wycofaj(sygnatura: str, b: Wycofanie, u: Bibliotekarz = rola(Bibliotekarz)):
    """UC-09 i jego odmiany UC-10 (zużycie) i UC-11 (zniszczenie)."""
    k = SYS.katalog
    e = {'UC-09': lambda: k.wycofajEgzemplarz(sygnatura, b.powod), 'UC-10': lambda: k.wycofajZuzyty(sygnatura, b.powod),
         'UC-11': lambda: k.wycofajZniszczony(sygnatura)}[b.wariant]()
    return odp(j_egzemplarz(e))


@app.post('/api/egzemplarze/{sygnatura}/napraw')
def napraw(sygnatura: str, u: Bibliotekarz = rola(Bibliotekarz)):
    """Diagram 05: Uszkodzony → Dostępny. Potem Wypozyczalnia powiadamia oczekujących."""
    e = SYS.katalog.naprawEgzemplarz(sygnatura)
    wypozyczalnia().powiadomOczekujacych(e)
    return odp(j_egzemplarz(e))


@app.post('/api/egzemplarze/{sygnatura}/odnajdz')
def odnajdz(sygnatura: str, u: Bibliotekarz = rola(Bibliotekarz)):
    """Diagram 05: Nieodnaleziony → Dostępny. Potem Wypozyczalnia powiadamia oczekujących."""
    e = SYS.katalog.odnajdzEgzemplarz(sygnatura)
    wypozyczalnia().powiadomOczekujacych(e)
    return odp(j_egzemplarz(e))


# ---------------------------------------------------------------- administrator

@app.get('/api/konta')
def konta(u: Administrator = rola(Administrator)):
    return odp(uzytkownicy())


class NoweKonto(BaseModel):
    rola: Literal['Student', 'Bibliotekarz', 'Administrator']
    imie: str = Field(max_length=100)
    nazwisko: str = Field(max_length=100)
    email: str = Field(max_length=200)
    waznoscKontaDo: date
    numerIndeksu: str = ''
    limitKsiazek: int = 5
    numerPracownika: str = ''


@app.post('/api/konta')
def utworz_konto(b: NoweKonto, u: Administrator = rola(Administrator)):
    """UC-12: tworzenie konta."""
    id = SYS.dane.noweIdUzytkownika()
    dane = (id, b.imie, b.nazwisko, b.email, b.waznoscKontaDo)
    nowy = {'Student': lambda: Student(*dane, b.numerIndeksu, b.limitKsiazek), 'Bibliotekarz': lambda: Bibliotekarz(*dane, b.numerPracownika),
            'Administrator': lambda: Administrator(*dane)}[b.rola]()
    SYS.konta.utworzKonto(u, nowy)
    return odp(j_uzytkownik(nowy))


@app.post('/api/konta/{id}/zablokuj')
def zablokuj(id: int, u: Administrator = rola(Administrator)):
    """UC-12, przepływ 1a."""
    SYS.konta.zablokujKonto(u, SYS.dane.uzytkownik(id))
    return odp()


# ---------------------------------------------------------------- frontend (skompilowany TypeScript)

app.mount('/', StaticFiles(directory=Path(__file__).parent.parent / 'web' / 'public', html=True), name='web')
