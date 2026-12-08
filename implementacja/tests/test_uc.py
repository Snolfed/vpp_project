"""Testy przypadków użycia: główny przepływ i wyjątki z tabel w punkcie 4.2 opisu.

Dane startowe (dzień 2026-12-09): 1 Anna i 2 Piotr to studenci, 3 Zofia ma wygasłe konto, 4 Ewa jest bibliotekarką, 5 Marek administratorem.
Rewersy: 1 i 2 zrealizowane, 3 (Piotr, Lalka L-1) gotowy do odbioru do 11.12, 4 (Anna, Pan Tadeusz PT-1) złożony.
Wypożyczenia: 1 (Anna, Solaris S-1) aktywne do 12.12, 2 zakończone. Cyberiada C-1 jest uszkodzona, Ferdydurke nie ma egzemplarzy.
"""
from datetime import date

import pytest
from fastapi.testclient import TestClient

from app import main

ANNA, PIOTR, ZOFIA, EWA, MAREK = 1, 2, 3, 4, 5
PT, LALKA, SOLARIS, FERDY = '978-83-0000-001-1', '978-83-0000-002-8', '978-83-0000-003-5', '978-83-0000-005-9'


@pytest.fixture(autouse=True)
def c():
    main.reset(date(2026, 12, 9))
    return TestClient(main.app)


def zapytaj(c, metoda, url, kto=None, **json):
    r = c.request(metoda, url, headers={'X-Uzytkownik': str(kto)} if kto else {}, json=json or None)
    return r.status_code, r.json()


def stan(c):
    return c.get('/api/stan').json()


def egz(c, sygnatura):
    return next(e for k in stan(c)['ksiazki'] for e in k['egzemplarze'] if e['sygnatura'] == sygnatura)


def rewers(c, n):
    return next(r for r in stan(c)['rewersy'] if r['numer'] == n)


def wyp(c, n):
    return next(w for w in stan(c)['wypozyczenia'] if w['numer'] == n)


def numery(slad):
    return [(s['nr'], s['operacja'].split('(')[0]) for s in slad]


def test_uc01_wyszukiwanie(c):
    kod, b = zapytaj(c, 'GET', '/api/katalog?fraza=lem', ANNA)
    assert kod == 200 and [k['tytul'] for k in b['wynik']] == ['Solaris', 'Cyberiada']
    assert zapytaj(c, 'GET', '/api/katalog?fraza=xyz', EWA)[1]['wynik'] == []  # 3a


def test_uc01_wymaga_zalogowania(c):
    assert c.get('/api/katalog').status_code == 422
    assert zapytaj(c, 'GET', '/api/katalog', 99)[0] == 404


def test_uc02_zamowienie_jak_na_diagramie_08(c):
    kod, b = zapytaj(c, 'POST', '/api/zamowienia', ANNA, isbn=LALKA)
    assert kod == 200 and b['wynik']['status'] == 'Złożony' and b['wynik']['sygnatura'] == 'L-2'
    assert egz(c, 'L-2')['stan'] == 'Zarezerwowany'
    assert numery(b['slad']) == [('1', 'zamowKsiazke'), ('1.1', 'czyMozeWypozyczac'), ('1.1.1', 'czyKontoWazne'),
                                 ('1.1.2', 'czyOsiagnietoLimit'), ('1.2', 'znajdzDostepnyEgzemplarz'), ('*1.2.1', 'czyDostepny'),
                                 ('*1.2.1', 'czyDostepny'), ('1.3', 'zarezerwuj'), ('1.4', '«create»')]


def test_uc02_uc14_brak_uprawnien(c):
    kod, b = zapytaj(c, 'POST', '/api/zamowienia', ZOFIA, isbn=LALKA)
    assert kod == 409 and '2a' in b['detail']
    assert len(stan(c)['rewersy']) == 4 and egz(c, 'L-2')['stan'] == 'Dostępny'


def test_uc14_limit_ksiazek(c):
    assert zapytaj(c, 'POST', '/api/zamowienia', PIOTR, isbn=PT)[0] == 200
    assert zapytaj(c, 'POST', '/api/zamowienia', PIOTR, isbn=LALKA)[0] == 200  # Piotr ma teraz 3 książki, a limit to 3
    kod, b = zapytaj(c, 'POST', '/api/zamowienia', PIOTR, isbn=PT)
    assert kod == 409 and '3a' in b['detail']


def test_uc02_uc13_brak_egzemplarza(c):
    kod, b = zapytaj(c, 'POST', '/api/zamowienia', PIOTR, isbn=SOLARIS)
    assert kod == 409 and b['brakEgzemplarza'] and 'UC-18' in b['detail']
    assert len(stan(c)['rewersy']) == 4


def test_uc02_tylko_student(c):
    assert zapytaj(c, 'POST', '/api/zamowienia', EWA, isbn=LALKA)[0] == 403


def test_uc03_tylko_wlasne_dane(c):
    kod, b = zapytaj(c, 'GET', '/api/moje', ANNA)
    assert kod == 200
    assert [r['numer'] for r in b['wynik']['rewersy']] == [1, 4] and [w['numer'] for w in b['wynik']['wypozyczenia']] == [1]
    assert zapytaj(c, 'GET', '/api/moje', EWA)[0] == 403


def test_uc04_przegladanie_i_anulowanie(c):
    kod, b = zapytaj(c, 'GET', '/api/rewersy', EWA)
    assert kod == 200 and len(b['wynik']) == 4
    assert zapytaj(c, 'GET', '/api/rewersy', ANNA)[0] == 403
    assert zapytaj(c, 'POST', '/api/rewersy/4/anuluj', EWA)[0] == 200
    assert rewers(c, 4)['status'] == 'Anulowany' and egz(c, 'PT-1')['stan'] == 'Dostępny'
    assert zapytaj(c, 'POST', '/api/rewersy/3/anuluj', EWA)[0] == 409  # gotowego do odbioru nie anuluje się (diagram 06)


def test_uc04_anulowanie_powiadamia_oczekujacych(c):
    # Piotr czeka na Solaris; Anna oddaje, Piotr dostaje e-mail
    assert zapytaj(c, 'POST', '/api/oczekujacy', PIOTR, isbn=SOLARIS)[0] == 200
    zapytaj(c, 'POST', '/api/wypozyczenia/1/zwrot', EWA, uszkodzony=False)
    poczta = stan(c)['skrzynka']
    assert poczta[0]['do'] == 'piotr.kowalski@uczelnia.example' and 'znów dostępna' in poczta[0]['tresc']


def test_uc05_przygotowanie(c):
    przed = len(stan(c)['skrzynka'])
    assert zapytaj(c, 'POST', '/api/rewersy/4/przygotuj', EWA, odnaleziony=True)[0] == 200
    r = rewers(c, 4)
    assert r['status'] == 'Gotowy do odbioru' and r['terminOdbioru'] == '2026-12-12'
    s = stan(c)
    assert len(s['skrzynka']) == przed + 1 and s['skrzynka'][0]['do'] == 'anna.nowak@uczelnia.example'


def test_uc05_nie_znaleziono(c):
    assert zapytaj(c, 'POST', '/api/rewersy/4/przygotuj', EWA, odnaleziony=False)[0] == 200
    assert rewers(c, 4)['status'] == 'Anulowany' and egz(c, 'PT-1')['stan'] == 'Nieodnaleziony'
    assert 'anulowany' in stan(c)['skrzynka'][0]['tresc']
    assert zapytaj(c, 'POST', '/api/egzemplarze/PT-1/odnajdz', EWA)[0] == 200
    assert egz(c, 'PT-1')['stan'] == 'Dostępny'


def test_uc06_wydanie(c):
    kod, b = zapytaj(c, 'POST', '/api/rewersy/3/wydaj', EWA)
    assert kod == 200 and b['wynik']['stan'] == 'Aktywne' and b['wynik']['terminZwrotu'] == '2027-01-08'
    assert rewers(c, 3)['status'] == 'Zrealizowany' and egz(c, 'L-1')['stan'] == 'Wypożyczony'
    assert numery(b['slad'])[:3] == [('1', 'wydajKsiazke'), ('1.1', 'zrealizuj'), ('1.1.1', 'wydaj')]
    assert zapytaj(c, 'POST', '/api/rewersy/4/wydaj', EWA)[0] == 409  # złożony, jeszcze nieprzygotowany


def test_uc06_termin_odbioru_minal(c):
    kod, b = zapytaj(c, 'POST', '/api/zegar', dni=4)
    assert kod == 200 and ('1', 'atTerminOdbioru') in numery(b['slad'])
    assert rewers(c, 3)['status'] == 'Anulowany' and egz(c, 'L-1')['stan'] == 'Dostępny'
    assert zapytaj(c, 'POST', '/api/rewersy/3/wydaj', EWA)[0] == 409


def test_uc07_zwrot_jak_na_diagramie_09(c):
    zapytaj(c, 'POST', '/api/oczekujacy', PIOTR, isbn=SOLARIS)
    kod, b = zapytaj(c, 'POST', '/api/wypozyczenia/1/zwrot', EWA, uszkodzony=False)
    assert kod == 200 and b['wynik']['stan'] == 'Zakończone' and egz(c, 'S-1')['stan'] == 'Dostępny'
    assert numery(b['slad']) == [('1', 'przyjmijZwrot'), ('1.1', 'zakoncz'), ('1.1.1', 'czyPoTerminie'), ('1.2', 'przyjmijZwrot'),
                                 ('1.3', 'pobierzOczekujacych'), ('*1.4', 'wyslij'), ('1.5', 'usunOczekujacych')]
    assert stan(c)['ksiazki'][2]['oczekujacy'] == []
    assert zapytaj(c, 'POST', '/api/wypozyczenia/1/zwrot', EWA, uszkodzony=False)[0] == 409  # zwrot tylko raz


def test_uc15_oplata_po_terminie(c):
    zapytaj(c, 'POST', '/api/zegar', dni=5)
    assert wyp(c, 1)['stan'] == 'Przetrzymane'
    kod, b = zapytaj(c, 'POST', '/api/wypozyczenia/1/zwrot', EWA, uszkodzony=False)
    assert b['wynik']['stan'] == 'Oczekuje na opłatę' and b['wynik']['oplata'] == {'kwota': 1.0, 'oplacona': False}
    assert ('1.1.2.1', '«create»') in numery(b['slad'])
    assert zapytaj(c, 'POST', '/api/wypozyczenia/1/wplata', EWA)[0] == 200
    assert wyp(c, 1)['stan'] == 'Zakończone'
    assert zapytaj(c, 'POST', '/api/wypozyczenia/1/wplata', EWA)[0] == 409


def test_uc16_zwrot_uszkodzonego(c):
    zapytaj(c, 'POST', '/api/oczekujacy', PIOTR, isbn=SOLARIS)
    kod, b = zapytaj(c, 'POST', '/api/wypozyczenia/1/zwrot', EWA, uszkodzony=True)
    assert kod == 200 and egz(c, 'S-1')['stan'] == 'Uszkodzony'
    assert stan(c)['ksiazki'][2]['oczekujacy'] == ['Piotr Kowalski']  # niedostępny egzemplarz nikogo nie powiadamia
    zapytaj(c, 'POST', '/api/egzemplarze/S-1/napraw', EWA)
    assert egz(c, 'S-1')['stan'] == 'Dostępny' and stan(c)['ksiazki'][2]['oczekujacy'] == []


def test_uc08_dodanie_ksiazki_i_egzemplarzy(c):
    kod, b = zapytaj(c, 'POST', '/api/ksiazki', EWA, isbn='978-83-0000-006-6', tytul='Quo vadis', autor='Henryk Sienkiewicz', rokWydania=1896)
    assert kod == 200 and b['wynik']['egzemplarze'] == []
    assert zapytaj(c, 'POST', '/api/ksiazki', EWA, isbn=PT, tytul='X', autor='Y', rokWydania=2000)[0] == 409  # 2b
    assert zapytaj(c, 'POST', '/api/ksiazki', EWA, isbn='1', tytul='', autor='Y', rokWydania=2000)[0] == 409  # 2a
    kod, b = zapytaj(c, 'POST', '/api/ksiazki/978-83-0000-006-6/egzemplarze', EWA, sygnatury=['QV-1', 'QV-2'], magazyn='M1')
    assert kod == 200 and [e['stan'] for e in b['wynik']] == ['Dostępny', 'Dostępny'] and b['wynik'][0]['magazyn'] == 'M1'
    assert zapytaj(c, 'POST', f'/api/ksiazki/{PT}/egzemplarze', EWA, sygnatury=['PT-1'], magazyn='M1')[0] == 409
    assert zapytaj(c, 'POST', f'/api/ksiazki/{PT}/egzemplarze', EWA, sygnatury=['N-1'], magazyn='M9')[0] == 404


def test_uc08_nowy_egzemplarz_powiadamia(c):
    assert zapytaj(c, 'POST', '/api/oczekujacy', ANNA, isbn=FERDY)[0] == 200
    kod, b = zapytaj(c, 'POST', f'/api/ksiazki/{FERDY}/egzemplarze', EWA, sygnatury=['F-1'], magazyn='M2')
    assert kod == 200 and ('*2.2', 'wyslij') in numery(b['slad'])
    assert stan(c)['skrzynka'][0]['do'] == 'anna.nowak@uczelnia.example'


def test_uc09_wycofanie(c):
    kod, b = zapytaj(c, 'POST', '/api/egzemplarze/PT-2/wycofaj', EWA, wariant='UC-09', powod='zaginął w czytelni')
    assert kod == 200 and b['wynik'] == {'sygnatura': 'PT-2', 'stan': 'Wycofany', 'powodWycofania': 'zaginął w czytelni', 'magazyn': None}
    assert zapytaj(c, 'POST', '/api/egzemplarze/PT-3/wycofaj', EWA, wariant='UC-09', powod=' ')[0] == 409
    assert zapytaj(c, 'POST', '/api/egzemplarze/S-1/wycofaj', EWA, wariant='UC-09', powod='x')[0] == 409  # 1a: wypożyczony


def test_uc10_zuzycie(c):
    kod, b = zapytaj(c, 'POST', '/api/egzemplarze/PT-3/wycofaj', EWA, wariant='UC-10', powod='luźne kartki')
    assert kod == 200 and b['wynik']['powodWycofania'] == 'zużycie: luźne kartki'
    assert zapytaj(c, 'POST', '/api/egzemplarze/C-1/wycofaj', EWA, wariant='UC-10', powod='x')[0] == 409


def test_uc11_zniszczenie(c):
    kod, b = zapytaj(c, 'POST', '/api/egzemplarze/C-1/wycofaj', EWA, wariant='UC-11')
    assert kod == 200 and b['wynik']['powodWycofania'].startswith('zniszczenie')
    assert zapytaj(c, 'POST', '/api/egzemplarze/PT-3/wycofaj', EWA, wariant='UC-11')[0] == 409


def test_uc12_konta(c):
    konto = dict(rola='Student', imie='Jan', nazwisko='Mazur', email='jan.mazur@uczelnia.example', waznoscKontaDo='2027-06-30',
                 numerIndeksu='120010', limitKsiazek=2)
    kod, b = zapytaj(c, 'POST', '/api/konta', MAREK, **konto)
    assert kod == 200 and b['wynik']['id'] == 6 and b['wynik']['kontoWazne']
    assert zapytaj(c, 'POST', '/api/konta', MAREK, **(konto | {'email': 'zly'}))[0] == 409  # 3a
    assert zapytaj(c, 'POST', '/api/konta', EWA, **konto)[0] == 403
    assert zapytaj(c, 'POST', '/api/konta/1/zablokuj', MAREK)[0] == 200  # 1a
    assert zapytaj(c, 'POST', '/api/zamowienia', ANNA, isbn=LALKA)[0] == 409
    assert zapytaj(c, 'POST', '/api/konta/4/zablokuj', MAREK)[0] == 409  # tylko konta studentów


def test_uc17_przedluzenie(c):
    kod, b = zapytaj(c, 'POST', '/api/przedluz', PIOTR, rodzaj='rewers', numer=3)
    assert kod == 200 and rewers(c, 3)['terminOdbioru'] == '2026-12-14'
    assert numery(b['slad']) == [('1', 'przedluzTermin'), ('1.1', 'czyKontoWazne'), ('1.2', 'przedluz')]
    assert zapytaj(c, 'POST', '/api/przedluz', ANNA, rodzaj='wypozyczenie', numer=1)[0] == 200
    assert wyp(c, 1)['terminZwrotu'] == '2026-12-26'
    assert zapytaj(c, 'POST', '/api/przedluz', ANNA, rodzaj='rewers', numer=3)[0] == 403  # tylko własny termin
    assert zapytaj(c, 'POST', '/api/przedluz', ANNA, rodzaj='rewers', numer=4)[0] == 409  # złożony, bez terminu odbioru


def test_uc17_po_terminie_i_zablokowane_konto(c):
    zapytaj(c, 'POST', '/api/zegar', dni=5)
    kod, b = zapytaj(c, 'POST', '/api/przedluz', ANNA, rodzaj='wypozyczenie', numer=1)
    assert kod == 409 and '3a' in b['detail']
    main.reset(date(2026, 12, 9))
    zapytaj(c, 'POST', '/api/konta/1/zablokuj', MAREK)
    kod, b = zapytaj(c, 'POST', '/api/przedluz', ANNA, rodzaj='wypozyczenie', numer=1)
    assert kod == 409 and '2a' in b['detail']


def test_uc18_lista_oczekujacych(c):
    assert zapytaj(c, 'POST', '/api/oczekujacy', PIOTR, isbn=SOLARIS)[0] == 200
    kod, b = zapytaj(c, 'POST', '/api/oczekujacy', PIOTR, isbn=SOLARIS)
    assert kod == 409 and '2a' in b['detail']
    assert zapytaj(c, 'POST', '/api/oczekujacy', PIOTR, isbn=LALKA)[0] == 409  # jest dostępny egzemplarz
    assert zapytaj(c, 'POST', '/api/oczekujacy', ZOFIA, isbn=SOLARIS)[0] == 409  # brak uprawnień


def test_nieznany_rewers(c):
    assert zapytaj(c, 'POST', '/api/rewersy/99/wydaj', EWA)[0] == 404
