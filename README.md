# Biblioteka uczelniana

Model UML systemu dla biblioteki uczelnianej. Projekt zaliczeniowy z Inżynierii Oprogramowania (KUL), przygotowany w Visual Paradigm 18.0 Enterprise.

Model opisuje drogę książki od wyszukania w katalogu, przez zamówienie (rewers) i wydanie, aż do zwrotu. W folderze [`implementacja/`](implementacja) jest działająca aplikacja zbudowana według tego modelu (FastAPI + TypeScript).

**[Pełny opis projektu](docs/opis.md)** · [Opis w Wordzie](docs/Opis_projektu.docx) · [Plik Visual Paradigm](Biblioteka_uczelniana.vpp)

## Projekt w liczbach

| Diagramy | Przypadki użycia | Aktorzy | Klasy | Interfejsy na diagramie klas | Enumeracje |
| :---: | :---: | :---: | :---: | :---: | :---: |
| 16 | 18 | 5 | 15 | 3 | 2 |

## Co obejmuje system

| Kto | Co może zrobić |
| --- | --- |
| Każdy użytkownik | przeglądać katalog |
| Student | zamówić książkę, sprawdzić swoje zamówienia i wypożyczenia, przedłużyć termin, poprosić o e-mail, gdy książka znów będzie dostępna |
| Bibliotekarz | przeglądać rewersy, przygotować i wydać książkę, przyjąć zwrot, zgłosić uszkodzenie, dodać książkę do katalogu, wycofać egzemplarz |
| Administrator | tworzyć konta, ustalać ich ważność i limit książek studenta, blokować konta studentów |

Piątym aktorem jest zewnętrzny **System poczty**, który przekazuje wiadomości e-mail.

Przy zamówieniu system sprawdza konto studenta, limit książek i dostępność egzemplarza. Przy zwrocie po terminie nalicza opłatę. Wszystkie [wymagania i założenia](docs/opis.md#2-wymagania-i-założenia) są w opisie.

![Diagram przypadków użycia](docs/diagramy/01-przypadki-uzycia.png)

## Diagramy

Nazwa diagramu otwiera obraz, a link obok prowadzi do objaśnienia.

| Nr | Diagram | Objaśnienie |
| --- | --- | --- |
| 01 | [Przypadki użycia](docs/diagramy/01-przypadki-uzycia.png) | [punkt 4.1](docs/opis.md#41-diagram-przypadków-użycia) |
| 02 | [Klasy](docs/diagramy/02-klasy.png) | [punkt 6.1](docs/opis.md#61-diagram-klas) |
| 03 | [Czynności: zamówienie i wydanie](docs/diagramy/03-czynnosci-zamowienie.png) | [punkt 6.2](docs/opis.md#62-czynności-zamówienie-i-wydanie) |
| 03a | [Czynności: weryfikacja konta](docs/diagramy/03a-czynnosci-weryfikacja-konta.png) | [punkt 6.2](docs/opis.md#62-czynności-zamówienie-i-wydanie) |
| 04 | [Czynności: zwrot książki](docs/diagramy/04-czynnosci-zwrot.png) | [punkt 6.3](docs/opis.md#63-czynności-zwrot-książki) |
| 04a | [Czynności: stan egzemplarza](docs/diagramy/04a-czynnosci-stan-egzemplarza.png) | [punkt 6.3](docs/opis.md#63-czynności-zwrot-książki) |
| 05 | [Stany: egzemplarz](docs/diagramy/05-stany-egzemplarz.png) | [punkt 6.4](docs/opis.md#64-stany-egzemplarza) |
| 06 | [Stany: rewers](docs/diagramy/06-stany-rewers.png) | [punkt 6.5](docs/opis.md#65-stany-rewersu) |
| 07 | [Stany: wypożyczenie](docs/diagramy/07-stany-wypozyczenie.png) | [punkt 6.6](docs/opis.md#66-stany-wypożyczenia) |
| 08 | [Sekwencja: zamówienie książki](docs/diagramy/08-sekwencja-zamowienie.png) | [punkt 6.7](docs/opis.md#67-sekwencja-zamówienie-książki) |
| 09 | [Komunikacja: zwrot książki](docs/diagramy/09-komunikacja-zwrot.png) | [punkt 6.8](docs/opis.md#68-komunikacja-zwrot-książki) |
| 10a | [Harmonogramowanie: stany](docs/diagramy/10a-harmonogramowanie.png) | [punkt 6.9](docs/opis.md#69-harmonogramowanie) |
| 10b | [Harmonogramowanie: zapis alternatywny](docs/diagramy/10b-harmonogramowanie-alternatywne.png) | [punkt 6.9](docs/opis.md#69-harmonogramowanie) |
| 11 | [Komponenty](docs/diagramy/11-komponenty.png) | [punkt 6.10](docs/opis.md#610-komponenty) |
| 12 | [Rozlokowanie](docs/diagramy/12-rozlokowanie.png) | [punkt 6.11](docs/opis.md#611-rozlokowanie) |
| 13 | [Obiekty: po złożeniu rewersu](docs/diagramy/13-obiekty.png) | [punkt 6.12](docs/opis.md#612-obiekty) |

<details>
<summary>Pokaż diagram klas</summary>

![Diagram klas](docs/diagramy/02-klasy.png)

</details>

<details>
<summary>Pokaż diagram rozlokowania</summary>

![Diagram rozlokowania](docs/diagramy/12-rozlokowanie.png)

</details>

## Dokumentacja

W [opisie projektu](docs/opis.md) są:

1. [opis systemu](docs/opis.md#1-opis-systemu),
2. [wymagania i założenia](docs/opis.md#2-wymagania-i-założenia),
3. [spis diagramów](docs/opis.md#3-spis-diagramów),
4. [dokumentacja 18 przypadków użycia](docs/opis.md#42-dokumentacja-przypadków-użycia),
5. [rozwinięte scenariusze zamówienia i zwrotu](docs/opis.md#5-rozwinięte-scenariusze),
6. [objaśnienia pozostałych diagramów](docs/opis.md#6-pozostałe-diagramy).

## Implementacja

Aplikacja realizuje wszystkie 18 przypadków użycia. Logika jest w Pythonie (FastAPI), a widok w czystym TypeScripcie bez frameworka.

- Klasy, pola i operacje mają te same nazwy co na diagramie 02, a przejścia stanów sprawdzają maszyny z diagramów 05–07.
- Pliki w `implementacja/app/` odpowiadają komponentom z diagramu 11: `wypozyczalnia.py` (Obsługa wypożyczeń), `katalog.py` (Katalog książek), `konta.py` (Konta użytkowników), `powiadomienia.py` (Powiadomienia), `dane.py` (Baza danych) i `main.py` (Aplikacja WWW).
- Panel prezentacji po prawej pokazuje wywołane operacje z numerami jak na diagramach 08 i 09 oraz bieżące stany obiektów.
- Dane są w pamięci i po restarcie serwera wracają do stanu startowego. E-maile trafiają do skrzynki w aplikacji, a czas przesuwa się przyciskiem.
- Logowanie to wybór użytkownika z listy. Uprawnienia ról sprawdza serwer.

Uruchomienie w PowerShellu (potrzebny Python 3.11 i [uv](https://docs.astral.sh/uv/)):

```powershell
cd implementacja
uv venv .venv --python 3.11
uv pip install --python .venv\Scripts\python.exe -r requirements.txt
.venv\Scripts\python.exe -m uvicorn app.main:app
```

Potem otwórz <http://localhost:8000>. Testy przypadków użycia: `.venv\Scripts\python.exe -m pytest`.

Skompilowany frontend jest w repozytorium (`web/public/js`), więc do uruchomienia nie trzeba Node.js. Po zmianie `web/src/main.ts` skompiluj go ponownie: `cd web`, `npm install`, `npx tsc`.

## Pliki

```text
├── Biblioteka_uczelniana.vpp   projekt z wszystkimi diagramami
├── README.md
├── docs/
│   ├── opis.md                 opis do czytania na GitHubie
│   ├── Opis_projektu.docx      opis w Wordzie
│   └── diagramy/               16 diagramów w PNG
└── implementacja/
    ├── app/                    logika w Pythonie (FastAPI)
    ├── tests/                  testy przypadków użycia (pytest)
    └── web/                    frontend: src/ (TypeScript), public/ (strona)
```

## Jak otworzyć projekt

1. Pobierz repozytorium: **Code → Download ZIP**, a potem rozpakuj archiwum. Możesz też użyć `git clone`.
2. Otwórz `Biblioteka_uczelniana.vpp` w Visual Paradigm 18.0 Enterprise (**Project → Open**).

Do obejrzenia samych diagramów i opisu nie trzeba instalować Visual Paradigm. Jak uruchomić aplikację, opisuje punkt [Implementacja](#implementacja).

## Praca w zespole

- **Plik `.vpp` powinna edytować jedna osoba naraz.** To plik binarny, więc Git nie połączy w nim zmian dwóch osób. Przed pracą pobierz najnowszą wersję, a po pracy od razu wyślij swoją.
- Po zmianie diagramu wyeksportuj go ponownie do `docs/diagramy/` pod tą samą nazwą.
- `opis.md` i `Opis_projektu.docx` nie aktualizują się nawzajem. Każdą zmianę opisu wprowadź w obu plikach, a nowe wersje diagramów wstaw też do Worda.

## Zespół

Grupa projektowa „Sygnatura”:

- Jerzy Czernych
- Amelia Grabowska
- Michał Jaskowski
