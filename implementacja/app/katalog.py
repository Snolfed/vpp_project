"""Komponent Katalog książek (diagram 11): wyszukiwanie i dodawanie książek oraz zmiany zasobu egzemplarzy."""
from .interfejsy import IDaneBiblioteki, IKatalog
from .model import Egzemplarz, Ksiazka, Odmowa, StanEgzemplarza


class KatalogKsiazek(IKatalog):
    def __init__(self, dane: IDaneBiblioteki):
        self._dane = dane

    @property
    def _biblioteka(self):
        return self._dane.biblioteka

    def wyszukaj(self, fraza: str) -> list[Ksiazka]:
        """UC-01."""
        return self._biblioteka.katalog.wyszukaj(fraza)

    def dodajKsiazke(self, isbn: str, tytul: str, autor: str, rokWydania: int) -> Ksiazka:
        """UC-08, kroki 1–3."""
        if not (isbn.strip() and tytul.strip() and autor.strip()) or not 1450 <= rokWydania <= 2100:
            raise Odmowa('Dane książki są niepoprawne (UC-08, 2a).')
        ksiazka = Ksiazka(isbn.strip(), tytul.strip(), autor.strip(), rokWydania)
        self._biblioteka.katalog.dodajKsiazke(ksiazka)
        return ksiazka

    def dodajEgzemplarze(self, isbn: str, sygnatury: list[str], kodMagazynu: str) -> list[Egzemplarz]:
        """UC-08, kroki 4–5. Powiadomienie oczekujących wysyła potem Wypozyczalnia."""
        ksiazka = self._dane.ksiazka(isbn)
        magazyn = self._dane.magazyn(kodMagazynu)
        sygnatury = [s.strip() for s in sygnatury if s.strip()]
        if not sygnatury:
            raise Odmowa('Podaj co najmniej jedną sygnaturę (UC-08, 2a).')
        istniejace = {e.sygnatura for m in self._biblioteka.magazyny for e in m.zasob} | {e.sygnatura for e in ksiazka.egzemplarze}
        powtorzone = sorted(set(sygnatury) & istniejace) or sorted({s for s in sygnatury if sygnatury.count(s) > 1})
        if powtorzone:
            raise Odmowa(f'Sygnatury nie mogą się powtarzać: {", ".join(powtorzone)} (UC-08).')
        nowe = [Egzemplarz(s, ksiazka) for s in sygnatury]
        for e in nowe:
            magazyn.dodajEgzemplarz(e)
        return nowe

    def wycofajEgzemplarz(self, sygnatura: str, powod: str) -> Egzemplarz:
        """UC-09: wycofaj(powod), a potem entry / usuń z magazynu ze stanu „Wycofany”."""
        egzemplarz = self._dane.egzemplarz(sygnatura)
        egzemplarz.wycofaj(powod)
        self._dane.magazynEgzemplarza(egzemplarz).usunEgzemplarz(egzemplarz)
        return egzemplarz

    def wycofajZuzyty(self, sygnatura: str, opis: str) -> Egzemplarz:
        """UC-10: egzemplarz dostępny, ale zużyty. Powód wpisuje bibliotekarz."""
        if self._dane.egzemplarz(sygnatura).stan is not StanEgzemplarza.DOSTEPNY:
            raise Odmowa('Z powodu zużycia wycofuje się egzemplarz w stanie „Dostępny” (UC-10).')
        return self.wycofajEgzemplarz(sygnatura, f'zużycie: {opis.strip()}' if opis.strip() else '')

    def wycofajZniszczony(self, sygnatura: str) -> Egzemplarz:
        """UC-11: egzemplarz uszkodzony, którego nie da się naprawić."""
        if self._dane.egzemplarz(sygnatura).stan is not StanEgzemplarza.USZKODZONY:
            raise Odmowa('Z powodu zniszczenia wycofuje się egzemplarz w stanie „Uszkodzony” (UC-11).')
        # shortcut: model nie przechowuje opisu uszkodzenia ze zwrotu (przyjmijZwrot ma tylko parametr uszkodzony), więc powód jest stały
        return self.wycofajEgzemplarz(sygnatura, 'zniszczenie: uszkodzenie zgłoszone przy zwrocie')

    def naprawEgzemplarz(self, sygnatura: str) -> Egzemplarz:
        egzemplarz = self._dane.egzemplarz(sygnatura)
        egzemplarz.napraw()
        return egzemplarz

    def odnajdzEgzemplarz(self, sygnatura: str) -> Egzemplarz:
        egzemplarz = self._dane.egzemplarz(sygnatura)
        egzemplarz.odnajdz()
        return egzemplarz
