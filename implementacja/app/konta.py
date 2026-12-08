"""Komponent Konta użytkowników (diagram 11): przechowuje konta i role i sprawdza dostęp do funkcji roli (UC-12)."""
from .interfejsy import IDaneBiblioteki, IKonta
from .model import Administrator, Odmowa, Student, Uzytkownik


class BrakDostepu(Odmowa):
    """Użytkownik nie ma roli, która może wykonać tę funkcję."""


class KontaUzytkownikow(IKonta):
    def __init__(self, dane: IDaneBiblioteki):
        self._dane = dane

    def pobierzUzytkownika(self, id: int) -> Uzytkownik:
        return self._dane.uzytkownik(id)

    def sprawdzDostep(self, uzytkownik: Uzytkownik, rola: type) -> None:
        if not isinstance(uzytkownik, rola):
            raise BrakDostepu(f'Tę funkcję ma tylko rola {rola.__name__}.')

    def utworzKonto(self, administrator: Administrator, uzytkownik: Uzytkownik) -> None:
        administrator.utworzKonto(uzytkownik)
        self._dane.zapiszUzytkownika(uzytkownik)

    def zablokujKonto(self, administrator: Administrator, student: Student) -> None:
        if not isinstance(student, Student):
            raise Odmowa('Zablokować można tylko konto studenta (UC-12).')
        administrator.zablokujKonto(student)
