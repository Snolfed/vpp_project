"""Klasy dziedziny z diagramu 02. Nazwy klas, pól i operacji są takie same jak na diagramie.

Asocjacje są polami tylko po tej stronie, która jest nawigowalna. Na przykład Rewers zna swój egzemplarz, a Egzemplarz nie zna rewersu.
Przejścia stanów sprawdzają maszyny stanowe z diagramów 05 (Egzemplarz), 06 (Rewers) i 07 (Wypozyczenie).
"""
from __future__ import annotations

from abc import ABC
from datetime import date, timedelta
from enum import Enum

from .interfejsy import IPrzedluzanie
from .slad import operacja, petla

# Model nie ustala tych wartości (punkt 2 opisu). To przykłady potrzebne, żeby program działał.
DNI_WYPOZYCZENIA = 30
DNI_PRZEDLUZENIA_ZWROTU = 14
STAWKA_ZA_DZIEN = 0.50


class Odmowa(Exception):
    """System odmawia wykonania operacji: brak uprawnień albo operacja niedozwolona w obecnym stanie."""


class BrakEgzemplarza(Odmowa):
    """UC-02, przepływ 3a: student może poprosić o powiadomienie (UC-18)."""


class Zegar:
    """Symulowany czas aplikacji. Przesuwa go przycisk w aplikacji, żeby pokazać zdarzenia at(...) z diagramów 06 i 07."""

    def __init__(self, dzien: date):
        self.dzien = dzien

    def dzis(self) -> date:
        return self.dzien


zegar = Zegar(date.today())


class StatusRewersu(Enum):
    ZLOZONY = 'Złożony'
    GOTOWY_DO_ODBIORU = 'Gotowy do odbioru'
    ZREALIZOWANY = 'Zrealizowany'
    ANULOWANY = 'Anulowany'


class StanEgzemplarza(Enum):
    DOSTEPNY = 'Dostępny'
    ZAREZERWOWANY = 'Zarezerwowany'
    WYPOZYCZONY = 'Wypożyczony'
    USZKODZONY = 'Uszkodzony'
    NIEODNALEZIONY = 'Nieodnaleziony'
    WYCOFANY = 'Wycofany'


# ---------------------------------------------------------------- użytkownicy

class Uzytkownik(ABC):
    """Klasa abstrakcyjna: konto ma zawsze jedną z ról."""

    def __init__(self, id: int, imie: str, nazwisko: str, email: str, waznoscKontaDo: date):
        self.id, self.imie, self.nazwisko, self.email, self.waznoscKontaDo = id, imie, nazwisko, email, waznoscKontaDo

    def __str__(self):
        return f'{type(self).__name__} {self.pobierzPelneNazwisko()}'

    def pobierzPelneNazwisko(self) -> str:
        return f'{self.imie} {self.nazwisko}'

    def _kontoNieWygaslo(self) -> bool:
        return zegar.dzis() <= self.waznoscKontaDo

    @operacja
    def czyKontoWazne(self) -> bool:
        return self._kontoNieWygaslo()


class Student(Uzytkownik):
    def __init__(self, id, imie, nazwisko, email, waznoscKontaDo, numerIndeksu: str, limitKsiazek: int, aktywny: bool = True):
        super().__init__(id, imie, nazwisko, email, waznoscKontaDo)
        self.numerIndeksu, self.aktywny, self.limitKsiazek = numerIndeksu, aktywny, limitKsiazek
        self.rewersy: list[Rewers] = []
        self.wypozyczenia: list[Wypozyczenie] = []
        self.oczekiwania: list[Oczekiwanie] = []

    @operacja
    def czyMozeWypozyczac(self) -> bool:
        return self.czyKontoWazne() and not self.czyOsiagnietoLimit()

    @operacja
    def czyKontoWazne(self) -> bool:
        """Nadpisuje wersję z Uzytkownik: konto musi być też aktywne (decyzja B3)."""
        return self.aktywny and self._kontoNieWygaslo()

    @operacja
    def czyOsiagnietoLimit(self) -> bool:
        return self._liczbaKsiazek() >= self.limitKsiazek

    def _liczbaKsiazek(self) -> int:
        """Książki zamówione i jeszcze nieoddane."""
        otwarte = {StatusRewersu.ZLOZONY, StatusRewersu.GOTOWY_DO_ODBIORU}
        return sum(r.status in otwarte for r in self.rewersy) + sum(w.dataZwrotu is None for w in self.wypozyczenia)

    def powodBrakuUprawnien(self) -> str:
        if not (self.aktywny and self._kontoNieWygaslo()):
            return 'Konto jest nieaktywne lub nieważne (UC-14, 2a).'
        return f'Osiągnięto limit książek: {self.limitKsiazek} (UC-14, 3a).'


class Bibliotekarz(Uzytkownik):
    def __init__(self, id, imie, nazwisko, email, waznoscKontaDo, numerPracownika: str):
        super().__init__(id, imie, nazwisko, email, waznoscKontaDo)
        self.numerPracownika = numerPracownika
        self.obsluzone: list[Wypozyczenie] = []


class Administrator(Uzytkownik):
    def __init__(self, id, imie, nazwisko, email, waznoscKontaDo, poziomUprawnien: int = 1):
        super().__init__(id, imie, nazwisko, email, waznoscKontaDo)
        self.poziomUprawnien = poziomUprawnien

    @operacja
    def utworzKonto(self, uzytkownik: Uzytkownik) -> None:
        """UC-12: sprawdza dane nowego konta. Zapisuje je komponent Konta użytkowników."""
        if not uzytkownik.imie.strip() or not uzytkownik.nazwisko.strip():
            raise Odmowa('Podaj imię i nazwisko (UC-12, 3a).')
        if '@' not in uzytkownik.email:
            raise Odmowa('Adres e-mail jest niepoprawny (UC-12, 3a).')
        if uzytkownik.waznoscKontaDo < zegar.dzis():
            raise Odmowa('Data ważności konta już minęła (UC-12, 3a).')
        if isinstance(uzytkownik, Student) and uzytkownik.limitKsiazek < 1:
            raise Odmowa('Limit książek musi wynosić co najmniej 1 (UC-12, 3a).')

    @operacja
    def zablokujKonto(self, student: Student) -> None:
        student.aktywny = False


# ---------------------------------------------------------------- katalog i egzemplarze

class Ksiazka:
    def __init__(self, isbn: str, tytul: str, autor: str, rokWydania: int):
        self.isbn, self.tytul, self.autor, self.rokWydania = isbn, tytul, autor, rokWydania
        self.egzemplarze: list[Egzemplarz] = []
        self.oczekiwania: list[Oczekiwanie] = []

    def __str__(self):
        return f'Ksiazka „{self.tytul}”'

    @operacja
    def znajdzDostepnyEgzemplarz(self) -> Egzemplarz | None:
        """UC-13. Pętla jak operator loop na diagramie 08: każde sprawdzenie ma numer 1.2.1."""
        with petla():
            for e in self.egzemplarze:
                if e.czyDostepny():
                    return e
        return None

    @operacja
    def dodajOczekujacego(self, student: Student) -> None:
        if any(o.student is student for o in self.oczekiwania):
            raise Odmowa('Student jest już na liście oczekujących (UC-18, 2a).')
        o = Oczekiwanie(zegar.dzis(), student, self)
        self.oczekiwania.append(o)
        student.oczekiwania.append(o)

    @operacja
    def pobierzOczekujacych(self) -> list[Student]:
        return [o.student for o in self.oczekiwania]

    @operacja
    def usunOczekujacych(self) -> None:
        for o in self.oczekiwania:
            o.student.oczekiwania.remove(o)
        self.oczekiwania.clear()


class Oczekiwanie:
    """Zapis jednego studenta na listę oczekujących na jedną książkę."""

    def __init__(self, dataZapisu: date, student: Student, ksiazka: Ksiazka):
        self.dataZapisu, self.student, self.ksiazka = dataZapisu, student, ksiazka


class Egzemplarz:
    def __init__(self, sygnatura: str, ksiazka: Ksiazka):
        self.sygnatura = sygnatura
        self.stan = StanEgzemplarza.DOSTEPNY
        self.powodWycofania: str | None = None
        self.ksiazka = ksiazka
        ksiazka.egzemplarze.append(self)

    def __str__(self):
        return f'Egzemplarz {self.sygnatura}'

    def _zmien(self, z: set[StanEgzemplarza], na: StanEgzemplarza, co: str):
        if self.stan not in z:
            raise Odmowa(f'Egzemplarz {self.sygnatura} ma stan „{self.stan.value}”, więc nie można go {co}.')
        self.stan = na

    @operacja
    def czyDostepny(self) -> bool:
        return self.stan is StanEgzemplarza.DOSTEPNY

    @operacja
    def zarezerwuj(self) -> None:
        self._zmien({StanEgzemplarza.DOSTEPNY}, StanEgzemplarza.ZAREZERWOWANY, 'zarezerwować')

    @operacja
    def anulujRezerwacje(self) -> None:
        self._zmien({StanEgzemplarza.ZAREZERWOWANY}, StanEgzemplarza.DOSTEPNY, 'zwolnić z rezerwacji')

    @operacja
    def wydaj(self) -> None:
        self._zmien({StanEgzemplarza.ZAREZERWOWANY}, StanEgzemplarza.WYPOZYCZONY, 'wydać')

    @operacja
    def oznaczNieodnaleziony(self) -> None:
        self._zmien({StanEgzemplarza.ZAREZERWOWANY}, StanEgzemplarza.NIEODNALEZIONY, 'oznaczyć jako nieodnaleziony')

    @operacja
    def odnajdz(self) -> None:
        self._zmien({StanEgzemplarza.NIEODNALEZIONY}, StanEgzemplarza.DOSTEPNY, 'oznaczyć jako odnaleziony')

    @operacja
    def przyjmijZwrot(self, uszkodzony: bool) -> None:
        self._zmien({StanEgzemplarza.WYPOZYCZONY}, StanEgzemplarza.USZKODZONY if uszkodzony else StanEgzemplarza.DOSTEPNY, 'przyjąć ze zwrotu')

    @operacja
    def napraw(self) -> None:
        self._zmien({StanEgzemplarza.USZKODZONY}, StanEgzemplarza.DOSTEPNY, 'naprawić')

    @operacja
    def wycofaj(self, powod: str) -> None:
        if not powod.strip():
            raise Odmowa('Trzeba podać powód wycofania (UC-09).')
        self._zmien({StanEgzemplarza.DOSTEPNY, StanEgzemplarza.USZKODZONY, StanEgzemplarza.NIEODNALEZIONY}, StanEgzemplarza.WYCOFANY,
                    'wycofać (UC-09, 1a)')
        self.powodWycofania = powod.strip()


class Katalog:
    def __init__(self, nazwa: str):
        self.nazwa = nazwa
        self.ksiazki: list[Ksiazka] = []

    @operacja
    def wyszukaj(self, fraza: str) -> list[Ksiazka]:
        f = fraza.strip().lower()
        return [k for k in self.ksiazki if f in f'{k.tytul} {k.autor} {k.isbn}'.lower()]

    @operacja
    def dodajKsiazke(self, ksiazka: Ksiazka) -> None:
        if any(k.isbn == ksiazka.isbn for k in self.ksiazki):
            raise Odmowa(f'Książka o ISBN {ksiazka.isbn} jest już w katalogu (UC-08, 2b).')
        self.ksiazki.append(ksiazka)

    def __str__(self):
        return f'Katalog „{self.nazwa}”'


class Magazyn:
    def __init__(self, kod: str):
        self.kod = kod
        self.zasob: list[Egzemplarz] = []

    def __str__(self):
        return f'Magazyn {self.kod}'

    @operacja
    def dodajEgzemplarz(self, egzemplarz: Egzemplarz) -> None:
        self.zasob.append(egzemplarz)

    @operacja
    def usunEgzemplarz(self, egzemplarz: Egzemplarz) -> None:
        self.zasob.remove(egzemplarz)


class Biblioteka:
    def __init__(self, nazwa: str, adres: str, katalog: Katalog, wypozyczalnia):
        self.nazwa, self.adres = nazwa, adres
        self.katalog = katalog  # kompozycja 1-1
        self.wypozyczalnia = wypozyczalnia  # kompozycja 1-1
        self.magazyny: list[Magazyn] = []  # kompozycja 1..*

    def dodajMagazyn(self, magazyn: Magazyn) -> None:
        self.magazyny.append(magazyn)


# ---------------------------------------------------------------- rewersy, wypożyczenia, opłaty

class Rewers(IPrzedluzanie):
    @operacja
    def __init__(self, numer: int, dataZlozenia: date, student: Student, egzemplarz: Egzemplarz, dniNaOdbior: int):
        self.numer = numer  # entry / nadaj numer
        self.dataZlozenia = dataZlozenia
        self.terminOdbioru: date | None = None
        self.status = StatusRewersu.ZLOZONY
        self.student, self.egzemplarz = student, egzemplarz
        self.wypozyczenie: Wypozyczenie | None = None
        self._dniNaOdbior = dniNaOdbior

    def __str__(self):
        return f'Rewers nr {self.numer}'

    def _wymagaj(self, status: StatusRewersu, co: str):
        if self.status is not status:
            raise Odmowa(f'Rewers nr {self.numer} ma stan „{self.status.value}”, więc nie można go {co}.')

    @operacja
    def przygotuj(self, odnaleziony: bool) -> None:
        self._wymagaj(StatusRewersu.ZLOZONY, 'przygotować')
        if odnaleziony:
            self.status = StatusRewersu.GOTOWY_DO_ODBIORU
            self.terminOdbioru = zegar.dzis() + timedelta(days=self._dniNaOdbior)  # entry / ustal termin odbioru
        else:
            self.egzemplarz.oznaczNieodnaleziony()
            self.status = StatusRewersu.ANULOWANY

    @operacja
    def zrealizuj(self) -> None:
        self._wymagaj(StatusRewersu.GOTOWY_DO_ODBIORU, 'zrealizować')
        self.egzemplarz.wydaj()
        self.status = StatusRewersu.ZREALIZOWANY

    @operacja
    def anuluj(self) -> None:
        self._wymagaj(StatusRewersu.ZLOZONY, 'anulować')
        self.egzemplarz.anulujRezerwacje()
        self.status = StatusRewersu.ANULOWANY

    @operacja
    def przedluz(self) -> bool:
        """Przejście własne w stanie „Gotowy do odbioru” z dozorem [przed terminem odbioru]."""
        if self.status is not StatusRewersu.GOTOWY_DO_ODBIORU or zegar.dzis() > self.terminOdbioru:
            return False
        self.terminOdbioru += timedelta(days=self._dniNaOdbior)
        return True

    @operacja
    def atTerminOdbioru(self) -> None:
        """Zdarzenie czasowe at(terminOdbioru) z diagramu 06: rewers przechodzi do „Anulowany” i zwalnia egzemplarz."""
        self._wymagaj(StatusRewersu.GOTOWY_DO_ODBIORU, 'anulować po terminie odbioru')
        self.egzemplarz.anulujRezerwacje()
        self.status = StatusRewersu.ANULOWANY


class Oplata:
    @operacja
    def __init__(self, kwota: float):
        self.kwota = round(kwota, 2)
        self.oplacona = False

    def __str__(self):
        return f'Oplata {self.kwota:.2f} zł'.replace('.', ',')

    @operacja
    def oplac(self) -> None:
        if self.oplacona:
            raise Odmowa('Opłata jest już opłacona.')
        self.oplacona = True


class Wypozyczenie(IPrzedluzanie):
    @operacja
    def __init__(self, numer: int, dataWydania: date, czytelnik: Student, wydajacy: Bibliotekarz, rewers: Rewers, egzemplarz: Egzemplarz):
        self.numer = numer
        self.dataWydania = dataWydania
        self.terminZwrotu = dataWydania + timedelta(days=DNI_WYPOZYCZENIA)  # entry / ustal termin zwrotu
        self.dataZwrotu: date | None = None
        self.czytelnik, self.wydajacy, self.rewers, self.egzemplarz = czytelnik, wydajacy, rewers, egzemplarz
        self.oplata: Oplata | None = None  # kompozycja 0..1

    def __str__(self):
        return f'Wypozyczenie nr {self.numer}'

    @property
    def stan(self) -> str:
        """Stan z diagramu 07. Nie ma osobnego pola: wynika z terminu, daty zwrotu i opłaty (punkt 6.1)."""
        if self.dataZwrotu is None:
            return 'Przetrzymane' if zegar.dzis() > self.terminZwrotu else 'Aktywne'
        if self.oplata and not self.oplata.oplacona:
            return 'Oczekuje na opłatę'
        return 'Zakończone'

    @operacja
    def czyPoTerminie(self, data: date) -> bool:
        return data > self.terminZwrotu

    @operacja
    def naliczOplate(self, data: date) -> Oplata:
        if self.oplata is not None:
            raise Odmowa('Wypożyczenie ma już opłatę (UC-15).')
        self.oplata = Oplata((data - self.terminZwrotu).days * STAWKA_ZA_DZIEN)
        return self.oplata

    @operacja
    def zakoncz(self, data: date) -> None:
        if self.dataZwrotu is not None:
            raise Odmowa('Zwrot można przyjąć tylko raz (UC-07).')
        self.dataZwrotu = data
        if self.czyPoTerminie(data):
            self.naliczOplate(data)

    @operacja
    def rozlicz(self) -> None:
        if self.stan != 'Oczekuje na opłatę':
            raise Odmowa(f'Wypożyczenie nr {self.numer} nie czeka na opłatę.')
        self.oplata.oplac()

    @operacja
    def przedluz(self) -> bool:
        """Przejście własne w stanie „Aktywne”. Po terminie wypożyczenie jest „Przetrzymane” i przedłużyć go nie można."""
        if self.stan != 'Aktywne':
            return False
        self.terminZwrotu += timedelta(days=DNI_PRZEDLUZENIA_ZWROTU)
        return True
