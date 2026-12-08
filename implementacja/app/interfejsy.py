"""Interfejsy z diagramu klas (02) i diagramu komponentów (11).

Realizacja interfejsu z diagramu to w kodzie dziedziczenie po klasie abstrakcyjnej.
IKatalog, IKonta i IDaneBiblioteki nie mają operacji w modelu, więc ich operacje ustala dopiero kod.
"""
from __future__ import annotations

from abc import ABC, abstractmethod


class IPrzedluzanie(ABC):
    """Diagram 02: realizują go Rewers i Wypozyczenie."""

    @abstractmethod
    def przedluz(self) -> bool: ...


class IPowiadomienia(ABC):
    """Diagramy 02 i 11: udostępnia go komponent Powiadomienia, pozyskuje Obsługa wypożyczeń."""

    @abstractmethod
    def wyslij(self, adres: str, tresc: str) -> None: ...


class IObslugaWypozyczen(ABC):
    """Diagramy 02 i 11: udostępnia go komponent Obsługa wypożyczeń (klasa Wypozyczalnia)."""

    @abstractmethod
    def zamowKsiazke(self, student, ksiazka): ...

    @abstractmethod
    def przygotujRewers(self, rewers, odnaleziony: bool) -> None: ...

    @abstractmethod
    def wydajKsiazke(self, rewers, bibliotekarz): ...

    @abstractmethod
    def przyjmijZwrot(self, wypozyczenie, uszkodzony: bool) -> None: ...

    @abstractmethod
    def przedluzTermin(self, pozycja: IPrzedluzanie) -> bool: ...

    @abstractmethod
    def zapiszOczekujacego(self, student, ksiazka) -> None: ...

    @abstractmethod
    def anulujRewers(self, rewers) -> None: ...

    @abstractmethod
    def potwierdzWplate(self, wypozyczenie) -> None: ...

    @abstractmethod
    def przegladajRewersy(self) -> list: ...

    @abstractmethod
    def pobierzRewersy(self, student) -> list: ...

    @abstractmethod
    def pobierzWypozyczenia(self, student) -> list: ...


class IKatalog(ABC):
    """Diagram 11: udostępnia go komponent Katalog książek."""

    @abstractmethod
    def wyszukaj(self, fraza: str) -> list: ...

    @abstractmethod
    def dodajKsiazke(self, isbn: str, tytul: str, autor: str, rokWydania: int): ...

    @abstractmethod
    def dodajEgzemplarze(self, isbn: str, sygnatury: list[str], kodMagazynu: str) -> list: ...


class IKonta(ABC):
    """Diagram 11: udostępnia go komponent Konta użytkowników."""

    @abstractmethod
    def pobierzUzytkownika(self, id: int): ...

    @abstractmethod
    def sprawdzDostep(self, uzytkownik, rola: type) -> None: ...

    @abstractmethod
    def utworzKonto(self, administrator, uzytkownik) -> None: ...

    @abstractmethod
    def zablokujKonto(self, administrator, student) -> None: ...


class IDaneBiblioteki(ABC):
    """Diagram 11: udostępnia go komponent Baza danych, pozyskują pozostałe komponenty usługowe."""

    @abstractmethod
    def ksiazka(self, isbn: str): ...

    @abstractmethod
    def egzemplarz(self, sygnatura: str): ...

    @abstractmethod
    def magazyn(self, kod: str): ...

    @abstractmethod
    def magazynEgzemplarza(self, egzemplarz): ...

    @abstractmethod
    def rewers(self, numer: int): ...

    @abstractmethod
    def wypozyczenie(self, numer: int): ...

    @abstractmethod
    def uzytkownik(self, id: int): ...

    @abstractmethod
    def zapiszUzytkownika(self, uzytkownik) -> None: ...
