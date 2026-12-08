"""Komponent Baza danych (diagram 11): udostępnia IDaneBiblioteki.

shortcut: dane są w pamięci i po restarcie wracają do stanu startowego (decyzja C2); trwałe dane wymagałyby np. SQLite w tej klasie
"""
from datetime import date, timedelta

from .interfejsy import IDaneBiblioteki
from .model import (Administrator, Biblioteka, Bibliotekarz, Egzemplarz, Katalog, Ksiazka, Magazyn, Student, Uzytkownik, zegar)
from .wypozyczalnia import Wypozyczalnia


class NieZnaleziono(Exception):
    pass


class DaneBiblioteki(IDaneBiblioteki):
    def __init__(self, biblioteka: Biblioteka):
        self.biblioteka = biblioteka
        self.uzytkownicy: dict[int, Uzytkownik] = {}

    def _znajdz(self, elementy, warunek, opis):
        for x in elementy:
            if warunek(x):
                return x
        raise NieZnaleziono(f'Nie ma {opis}.')

    def ksiazka(self, isbn: str) -> Ksiazka:
        return self._znajdz(self.biblioteka.katalog.ksiazki, lambda k: k.isbn == isbn, f'książki o ISBN {isbn}')

    def egzemplarz(self, sygnatura: str) -> Egzemplarz:
        wszystkie = (e for k in self.biblioteka.katalog.ksiazki for e in k.egzemplarze)  # także wycofane, których nie ma już w magazynie
        return self._znajdz(wszystkie, lambda e: e.sygnatura == sygnatura, f'egzemplarza {sygnatura}')

    def magazyn(self, kod: str) -> Magazyn:
        return self._znajdz(self.biblioteka.magazyny, lambda m: m.kod == kod, f'magazynu {kod}')

    def magazynEgzemplarza(self, egzemplarz: Egzemplarz) -> Magazyn:
        return self._znajdz(self.biblioteka.magazyny, lambda m: egzemplarz in m.zasob, f'magazynu z egzemplarzem {egzemplarz.sygnatura}')

    def rewers(self, numer: int):
        return self._znajdz(self.biblioteka.wypozyczalnia.rewersy, lambda r: r.numer == numer, f'rewersu nr {numer}')

    def wypozyczenie(self, numer: int):
        return self._znajdz(self.biblioteka.wypozyczalnia.wypozyczenia, lambda w: w.numer == numer, f'wypożyczenia nr {numer}')

    def uzytkownik(self, id: int) -> Uzytkownik:
        if id not in self.uzytkownicy:
            raise NieZnaleziono(f'Nie ma użytkownika {id}.')
        return self.uzytkownicy[id]

    def zapiszUzytkownika(self, uzytkownik: Uzytkownik) -> None:
        self.uzytkownicy[uzytkownik.id] = uzytkownik

    def noweIdUzytkownika(self) -> int:
        return max(self.uzytkownicy, default=0) + 1


def daneStartowe(dzis: date) -> DaneBiblioteki:
    """Przykładowe dane. Historię tworzą zwykłe operacje przy cofniętym zegarze, więc stany są zgodne z maszynami stanowymi."""
    rok = dzis + timedelta(days=365)
    wypozyczalnia = Wypozyczalnia(dniNaPrzygotowanie=1, dniNaOdbior=3)
    b = Biblioteka('Biblioteka uczelniana', 'ul. Akademicka 1', Katalog('Katalog główny'), wypozyczalnia)
    for kod in ('M1', 'M2'):
        b.dodajMagazyn(Magazyn(kod))
    d = DaneBiblioteki(b)

    anna = Student(1, 'Anna', 'Nowak', 'anna.nowak@uczelnia.example', rok, '120001', limitKsiazek=5)
    piotr = Student(2, 'Piotr', 'Kowalski', 'piotr.kowalski@uczelnia.example', rok, '120002', limitKsiazek=3)
    zofia = Student(3, 'Zofia', 'Wójcik', 'zofia.wojcik@uczelnia.example', dzis - timedelta(days=1), '110003', limitKsiazek=5)
    ewa = Bibliotekarz(4, 'Ewa', 'Zielińska', 'ewa.zielinska@uczelnia.example', rok, 'P-01')
    marek = Administrator(5, 'Marek', 'Lewandowski', 'marek.lewandowski@uczelnia.example', rok, poziomUprawnien=1)
    for u in (anna, piotr, zofia, ewa, marek):
        d.zapiszUzytkownika(u)

    ksiazki = [('978-83-0000-001-1', 'Pan Tadeusz', 'Adam Mickiewicz', 1834, 'M1', ['PT-1', 'PT-2', 'PT-3']),
               ('978-83-0000-002-8', 'Lalka', 'Bolesław Prus', 1890, 'M1', ['L-1', 'L-2']),
               ('978-83-0000-003-5', 'Solaris', 'Stanisław Lem', 1961, 'M2', ['S-1']),
               ('978-83-0000-004-2', 'Cyberiada', 'Stanisław Lem', 1965, 'M2', ['C-1']),
               ('978-83-0000-005-9', 'Ferdydurke', 'Witold Gombrowicz', 1937, 'M2', [])]
    for isbn, tytul, autor, rok_w, kod, sygnatury in ksiazki:
        k = Ksiazka(isbn, tytul, autor, rok_w)
        b.katalog.ksiazki.append(k)
        for s in sygnatury:
            d.magazyn(kod).dodajEgzemplarz(Egzemplarz(s, k))

    def dnia(przesuniecie: int):
        zegar.dzien = dzis + timedelta(days=przesuniecie)

    dnia(-27)  # Anna wypożycza jedyny egzemplarz „Solaris”, termin zwrotu za 3 dni
    r = wypozyczalnia.zamowKsiazke(anna, d.ksiazka('978-83-0000-003-5'))
    wypozyczalnia.przygotujRewers(r, True)
    wypozyczalnia.wydajKsiazke(r, ewa)
    dnia(-20)  # Piotr wypożycza „Cyberiadę” i oddaje ją uszkodzoną
    r = wypozyczalnia.zamowKsiazke(piotr, d.ksiazka('978-83-0000-004-2'))
    wypozyczalnia.przygotujRewers(r, True)
    w = wypozyczalnia.wydajKsiazke(r, ewa)
    dnia(-5)
    wypozyczalnia.przyjmijZwrot(w, True)
    dnia(-1)  # Piotr zamawia „Lalkę”, bibliotekarz już ją przygotował
    r = wypozyczalnia.zamowKsiazke(piotr, d.ksiazka('978-83-0000-002-8'))
    wypozyczalnia.przygotujRewers(r, True)
    dnia(0)  # Anna zamawia „Pana Tadeusza” dziś
    wypozyczalnia.zamowKsiazke(anna, d.ksiazka('978-83-0000-001-1'))
    return d
