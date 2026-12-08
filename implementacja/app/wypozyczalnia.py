"""Komponent Obsługa wypożyczeń (diagram 11): klasa Wypozyczalnia realizuje IObslugaWypozyczen.

Kolejność wywołań odpowiada diagramom 08 (zamowKsiazke) i 09 (przyjmijZwrot), więc numery w śladzie są takie jak na diagramach.
"""
from __future__ import annotations

from datetime import date

from .interfejsy import IObslugaWypozyczen, IPowiadomienia, IPrzedluzanie
from .model import (BrakEgzemplarza, Bibliotekarz, Egzemplarz, Ksiazka, Odmowa, Rewers, StanEgzemplarza, StatusRewersu, Student,
                    Wypozyczenie, zegar)
from .slad import operacja, petla

# Zależność, a nie asocjacja (punkt 6.1): Wypozyczalnia używa IPowiadomienia, ale nie trzyma go w polu.
# Komponent Powiadomienia podłącza się tu przy starcie aplikacji.
_powiadomienia: IPowiadomienia | None = None


def ustawPowiadomienia(p: IPowiadomienia) -> None:
    global _powiadomienia
    _powiadomienia = p


class Wypozyczalnia(IObslugaWypozyczen):
    def __init__(self, dniNaPrzygotowanie: int = 1, dniNaOdbior: int = 3):
        self.dniNaPrzygotowanie, self.dniNaOdbior = dniNaPrzygotowanie, dniNaOdbior
        self.rewersy: list[Rewers] = []  # asocjacja „przyjmuje”
        self.wypozyczenia: list[Wypozyczenie] = []  # asocjacja „rejestruje”

    def __str__(self):
        return 'Wypozyczalnia'

    # ------------------------------------------------ operacje IObslugaWypozyczen

    @operacja
    def zamowKsiazke(self, student: Student, ksiazka: Ksiazka) -> Rewers:
        """UC-02 z UC-14 i UC-13, diagram 08."""
        if not student.czyMozeWypozyczac():
            raise Odmowa(student.powodBrakuUprawnien())
        egzemplarz = ksiazka.znajdzDostepnyEgzemplarz()
        if egzemplarz is None:
            raise BrakEgzemplarza('Brak dostępnego egzemplarza. Możesz poprosić o e-mail, gdy książka będzie dostępna (UC-18).')
        egzemplarz.zarezerwuj()
        rewers = Rewers(len(self.rewersy) + 1, zegar.dzis(), student, egzemplarz, self.dniNaOdbior)
        self.rewersy.append(rewers)
        student.rewersy.append(rewers)
        return rewers

    @operacja
    def przygotujRewers(self, rewers: Rewers, odnaleziony: bool) -> None:
        """UC-05."""
        rewers.przygotuj(odnaleziony)
        if odnaleziony:
            tresc = (f'Książka „{rewers.egzemplarz.ksiazka.tytul}” czeka na odbiór do {rewers.terminOdbioru:%d.%m.%Y} '
                     f'(rewers nr {rewers.numer}).')
        else:
            tresc = (f'Nie znaleźliśmy egzemplarza książki „{rewers.egzemplarz.ksiazka.tytul}”. '
                     f'Rewers nr {rewers.numer} jest anulowany.')
        _powiadomienia.wyslij(rewers.student.email, tresc)

    @operacja
    def wydajKsiazke(self, rewers: Rewers, bibliotekarz: Bibliotekarz) -> Wypozyczenie:
        """UC-06: wydajKsiazke → zrealizuj → wydaj (decyzja B14)."""
        rewers.zrealizuj()
        w = Wypozyczenie(len(self.wypozyczenia) + 1, zegar.dzis(), rewers.student, bibliotekarz, rewers, rewers.egzemplarz)
        rewers.wypozyczenie = w
        self.wypozyczenia.append(w)
        rewers.student.wypozyczenia.append(w)
        bibliotekarz.obsluzone.append(w)
        return w

    @operacja
    def przyjmijZwrot(self, wypozyczenie: Wypozyczenie, uszkodzony: bool) -> None:
        """UC-07 z UC-15 i UC-16, diagram 09."""
        wypozyczenie.zakoncz(zegar.dzis())
        wypozyczenie.egzemplarz.przyjmijZwrot(uszkodzony)
        self._powiadomGdyDostepny(wypozyczenie.egzemplarz)

    @operacja
    def przedluzTermin(self, pozycja: IPrzedluzanie) -> bool:
        """UC-17 z UC-14 (tylko część o koncie)."""
        student = pozycja.student if isinstance(pozycja, Rewers) else pozycja.czytelnik
        if not student.czyKontoWazne():
            raise Odmowa('Konto jest nieaktywne lub nieważne, więc nie można przedłużyć terminu (UC-17, 2a).')
        if not pozycja.przedluz():
            raise Odmowa('Termin minął albo tej pozycji nie można przedłużyć (UC-17, 3a).')
        return True

    @operacja
    def zapiszOczekujacego(self, student: Student, ksiazka: Ksiazka) -> None:
        """UC-18. Warunek wstępny: student ma uprawnienia, ale żaden egzemplarz nie jest dostępny."""
        if any(e.stan is StanEgzemplarza.DOSTEPNY for e in ksiazka.egzemplarze):
            raise Odmowa('Książka ma dostępny egzemplarz, więc można ją od razu zamówić.')
        if not student.czyMozeWypozyczac():
            raise Odmowa(student.powodBrakuUprawnien())
        ksiazka.dodajOczekujacego(student)

    @operacja
    def anulujRewers(self, rewers: Rewers) -> None:
        """UC-04, przepływ 4a."""
        rewers.anuluj()
        self._powiadomGdyDostepny(rewers.egzemplarz)

    @operacja
    def potwierdzWplate(self, wypozyczenie: Wypozyczenie) -> None:
        """UC-15: wpłata od razu przy zwrocie albo później."""
        wypozyczenie.rozlicz()

    @operacja
    def przegladajRewersy(self) -> list[Rewers]:
        return list(self.rewersy)

    @operacja
    def pobierzRewersy(self, student: Student) -> list[Rewers]:
        return [r for r in self.rewersy if r.student is student]

    @operacja
    def pobierzWypozyczenia(self, student: Student) -> list[Wypozyczenie]:
        return [w for w in self.wypozyczenia if w.czytelnik is student]

    # ------------------------------------------------ operacje spoza diagramu 02

    @operacja
    def powiadomOczekujacych(self, egzemplarz: Egzemplarz) -> None:
        """Poza diagramem 02. Egzemplarz wraca do stanu „Dostępny” po naprawie, odnalezieniu albo dodaniu (UC-08).
        Te operacje wywołuje Katalog książek, który według diagramu 11 nie pozyskuje IPowiadomienia, więc powiadamia Wypozyczalnia."""
        self._powiadomGdyDostepny(egzemplarz)

    def obsluzZdarzeniaCzasowe(self, data: date) -> None:
        """Poza diagramem 02: wywołuje go zegar aplikacji co dzień.
        at(terminOdbioru) z diagramu 06 anuluje rewers. at(terminZwrotu) z diagramu 07 nie potrzebuje kodu,
        bo stan „Przetrzymane” wynika z daty."""
        for r in self.rewersy:
            if r.status is StatusRewersu.GOTOWY_DO_ODBIORU and data > r.terminOdbioru:
                r.atTerminOdbioru()
                self._powiadomGdyDostepny(r.egzemplarz)

    def _powiadomGdyDostepny(self, egzemplarz: Egzemplarz) -> None:
        """Komunikaty 1.3–1.5 z diagramu 09 z dozorem [dostępny]. Stan sprawdza się bez wywołania operacji, jak dozór."""
        if egzemplarz.stan is not StanEgzemplarza.DOSTEPNY:
            return
        ksiazka = egzemplarz.ksiazka
        oczekujacy = ksiazka.pobierzOczekujacych()
        with petla():
            for s in oczekujacy:
                _powiadomienia.wyslij(s.email, f'Książka „{ksiazka.tytul}” jest znów dostępna. Wiadomość niczego nie rezerwuje: '
                                               f'żeby ją wypożyczyć, złóż nowe zamówienie.')
        ksiazka.usunOczekujacych()
