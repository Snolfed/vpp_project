"""Ślad wywołań operacji dla panelu prezentacji.

Numeruje wywołania tak jak diagramy 08 i 09: 1, 1.1, 1.1.1 itd.
Wywołania w pętli dostają ten sam numer z gwiazdką, jak *1.4 na diagramie 09.
"""
import functools
from contextlib import contextmanager
from datetime import date

# shortcut: jeden ślad na cały serwer, wystarcza do prezentacji z jedną przeglądarką; przy wielu użytkownikach trzymać go per żądanie
_wpisy: list[dict] = []
_stos: list[list] = [[0, None]]  # poziomy zagnieżdżenia: [licznik, numer stały w pętli albo None]


def wyczysc():
    _wpisy.clear()
    _stos[:] = [[0, None]]


def pobierz() -> list[dict]:
    return list(_wpisy)


def etykieta(x) -> str:
    if isinstance(x, bool):
        return 'true' if x else 'false'
    if isinstance(x, str):
        return f'"{x}"'
    if isinstance(x, date):
        return x.isoformat()
    if isinstance(x, list):
        return f'[{len(x)} el.]'
    return str(x)


def _nastepny_numer() -> tuple[str, bool]:
    poziom = _stos[-1]
    w_petli = poziom[1] is not None
    poziom[0] = poziom[1] if w_petli else poziom[0] + 1
    return '.'.join(str(p[0]) for p in _stos), w_petli


@contextmanager
def petla():
    """Każde wywołanie wewnątrz dostaje ten sam numer. Numer jest zajęty nawet przy zerowej liczbie powtórzeń, tak jak na diagramie."""
    poziom = _stos[-1]
    poziom[1] = poziom[0] + 1
    poczatek = len(_wpisy)
    try:
        yield
    finally:
        if len(_wpisy) == poczatek:  # bez tego wpisu w śladzie byłaby luka w numeracji
            _wpisy.append({'nr': '*' + '.'.join(str(p[0]) for p in _stos[:-1]) + ('.' if len(_stos) > 1 else '') + str(poziom[1]),
                           'obiekt': '', 'operacja': 'pętla: 0 powtórzeń'})
        poziom[0], poziom[1] = poziom[1], None


def operacja(f):
    """Dekorator operacji z diagramu klas: zapisuje wywołanie w śladzie."""
    tworzenie = f.__name__ == '__init__'

    @functools.wraps(f)
    def opakowanie(self, *args, **kw):
        numer, w_petli = _nastepny_numer()
        argumenty = ', '.join(etykieta(a) for a in [*args, *kw.values()])
        wpis = {'nr': ('*' if w_petli else '') + numer, 'obiekt': type(self).__name__,
                'operacja': '«create»' if tworzenie else f'{f.__name__}({argumenty})'}
        _wpisy.append(wpis)
        _stos.append([0, None])
        try:
            wynik = f(self, *args, **kw)
        except Exception as e:
            if not getattr(e, 'w_sladzie', False):  # odmowę zaznacza tylko operacja, która ją zgłosiła
                wpis['blad'] = str(e)
                e.w_sladzie = True
            raise
        finally:
            _stos.pop()
        wpis['obiekt'] = str(self)  # dopiero po wywołaniu, bo przy «create» obiekt wcześniej nie ma danych
        if wynik is not None and not tworzenie:
            wpis['wynik'] = etykieta(wynik)
        return wynik
    return opakowanie
