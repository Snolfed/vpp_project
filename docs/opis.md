# Biblioteka uczelniana – opis projektu

Projekt zaliczeniowy z przedmiotu Inżynieria oprogramowania (ćwiczenia)

Grupa projektowa: Sygnatura

Katolicki Uniwersytet Lubelski Jana Pawła II, kierunek Sztuczna Inteligencja (studia stacjonarne I stopnia)

Prowadząca: dr inż. Magdalena Wilkołazka

Rok akademicki 2026/2027

[← README](../README.md)

**Spis treści**

- [Zespół](#zespół)
- [1. Opis systemu](#1-opis-systemu)
- [2. Wymagania i założenia](#2-wymagania-i-założenia)
- [3. Spis diagramów](#3-spis-diagramów)
- [4. Przypadki użycia](#4-przypadki-użycia)
- [5. Rozwinięte scenariusze](#5-rozwinięte-scenariusze)
- [6. Pozostałe diagramy](#6-pozostałe-diagramy)

## Zespół

Projekt przygotowuje trzyosobowa grupa projektowa „Sygnatura”. Wkład każdej osoby jest równy.

| Osoba | Obowiązki w projekcie | Wkład (%) |
| --- | --- | --- |
| Jerzy Czernych | DO UZUPEŁNIENIA | 33,3 |
| Amelia Grabowska | DO UZUPEŁNIENIA | 33,3 |
| Michał Jaskowski | DO UZUPEŁNIENIA | 33,3 |

## 1. Opis systemu

System obsługuje bibliotekę uczelnianą: od wyszukania książki w katalogu, przez jej zamówienie i wydanie, aż do zwrotu. Biblioteka przechowuje egzemplarze w magazynach. Student nie bierze więc książki sam z półki. Składa na nią rewers, czyli zamówienie, a bibliotekarz przygotowuje ją do odbioru.

Każdy użytkownik może przeglądać katalog. Opis książki zawiera ISBN, tytuł, autora i rok wydania. Jedna książka może mieć wiele egzemplarzy. Każdy egzemplarz ma własną sygnaturę i stan, dlatego system wie, który z nich można zarezerwować.

Student wybiera książkę i składa zamówienie. System najpierw sprawdza, czy konto studenta jest aktywne i ważne oraz czy limit książek nie został osiągnięty. Potem szuka dostępnego egzemplarza. Jeśli go znajdzie, rezerwuje egzemplarz i zapisuje rewers. W przeciwnym razie informuje studenta, dlaczego nie przyjął zamówienia. Jeśli brakuje egzemplarza, student może poprosić o e-mail, gdy książka znów będzie dostępna. Może też sprawdzić swoje zamówienia i wypożyczenia oraz przedłużyć termin odbioru lub zwrotu, zanim minie.

Bibliotekarz przegląda rewersy i szuka zamówionych egzemplarzy w magazynie. Gdy znajdzie egzemplarz, oznacza rewers jako gotowy do odbioru, a student dostaje wiadomość e-mail. Jeśli go nie znajdzie, system oznacza egzemplarz jako nieodnaleziony i anuluje rewers, a student również dostaje wiadomość. Gdy student zgłosi się po książkę, bibliotekarz ją wydaje, a system zapisuje wypożyczenie i termin zwrotu. Jeśli student nie odbierze książki w terminie, rewers zostaje anulowany, a egzemplarz znów jest dostępny.

Przy zwrocie bibliotekarz odszukuje wypożyczenie i ocenia stan egzemplarza. Nieuszkodzony egzemplarz znów jest dostępny, a system wysyła e-mail osobom, które czekają na tę książkę. Uszkodzony trzeba naprawić albo wycofać. Jeśli student oddał książkę po terminie, system nalicza opłatę. Wypożyczenie kończy się dopiero po jej rozliczeniu.

Bibliotekarz dodaje też nowe książki do katalogu oraz wycofuje egzemplarze zużyte lub zniszczone. Administrator tworzy konta, ustala ich ważność i limit książek studenta oraz blokuje konta studentów. Wiadomości e-mail wysyła zewnętrzny system poczty.

Z systemu korzysta się przez przeglądarkę. Dane znajdują się w bazie na osobnym serwerze.

## 2. Wymagania i założenia

### Wymagania funkcjonalne

| Nr | System umożliwia | Przypadki użycia | Źródło |
| --- | --- | --- | --- |
| F1 | przeglądanie katalogu | UC-01 | temat |
| F2 | zamówienie książki z magazynu | UC-02, UC-13, UC-14 | temat; weryfikacja uprawnień: założenie |
| F3 | sprawdzenie własnych zamówień i wypożyczeń | UC-03 | założenie |
| F4 | przeglądanie rewersów | UC-04 | temat |
| F5 | przygotowanie książki i powiadomienie studenta | UC-05 | założenie |
| F6 | wydanie zamówionej książki | UC-06 | temat |
| F7 | przyjęcie zwrotu | UC-07 | temat |
| F8 | naliczenie opłaty i zgłoszenie uszkodzenia przy zwrocie | UC-15, UC-16 | założenie |
| F9 | dodanie książki do katalogu | UC-08 | temat |
| F10 | wycofanie egzemplarza zużytego lub zniszczonego | UC-09, UC-10, UC-11 | temat |
| F11 | tworzenie kont, ustalanie ich ważności i limitu książek oraz blokowanie kont studentów | UC-12 | założenie |
| F12 | przedłużenie terminu odbioru lub zwrotu | UC-17 | założenie |
| F13 | powiadomienie, że książka znów jest dostępna | UC-04, UC-07, UC-08, UC-18 | założenie |

### Wymagania niefunkcjonalne

Te wymagania są założeniami zespołu. Podane wartości to cele dla przyszłego systemu, a nie wyniki testów:

- System działa w aktualnych wersjach przeglądarek Chrome, Edge i Firefox, bez instalowania dodatkowych programów. Gdy korzysta z niego jednocześnie 100 osób, co najmniej 95% wyszukiwań w katalogu trwa najwyżej 2 sekundy.
- Komputer użytkownika łączy się z serwerem aplikacji tylko przez HTTPS.
- Dane są przechowywane w bazie na osobnym serwerze, z którym aplikacja łączy się przez TCP/IP.
- Wiadomości są przekazywane do serwera poczty przez SMTP najpóźniej minutę po zdarzeniu, którego dotyczą, jeśli ten serwer działa.
- Użytkownik ma dostęp tylko do funkcji przewidzianych dla jego roli. Próbę użycia innej funkcji system odrzuca i nie zmienia danych.

### Założenia zespołu

- Bibliotekarz ma 1 dzień na przygotowanie książki. Student ma potem 3 dni na jej odbiór, jeśli nie przedłuży terminu.
- Rewers dotyczy jednego egzemplarza. Na jego podstawie powstaje najwyżej jedno wypożyczenie.
- Złożony rewers może anulować bibliotekarz podczas przeglądania rewersów (UC-04). Nieodebrany rewers anuluje system po terminie odbioru.
- Gdy nie uda się znaleźć egzemplarza, system anuluje rewers, a egzemplarz dostaje stan „Nieodnaleziony”. Nie można go wtedy zamówić. Jeśli się znajdzie, znów jest dostępny. Jeśli nie, bibliotekarz go wycofuje (UC-09).
- Student może zamawiać, gdy konto jest aktywne i ważne, a limit książek nie jest osiągnięty. Do limitu liczą się rewersy ze stanem „Złożony” lub „Gotowy do odbioru” oraz wypożyczenia „Aktywne” i „Przetrzymane”. Model nie ustala wysokości limitu.
- Opłatę nalicza się za zwrot po terminie. Model nie określa jej stawki ani długości wypożyczenia. Wpłatę potwierdza bibliotekarz, od razu przy zwrocie albo później. System nie obsługuje płatności internetowych.
- Przypadki użycia zakładają, że użytkownik jest zalogowany. Logowanie nie jest osobnym przypadkiem użycia.
- Termin odbioru lub zwrotu można przedłużyć tylko przed jego upływem. Model nie określa, ile razy ani na jak długo.
- Gdy egzemplarz wchodzi w stan „Dostępny”, system (klasa Wypozyczalnia) wysyła e-mail do wszystkich oczekujących na tę książkę i usuwa ich z listy. Dotyczy to zwrotu, naprawy, odnalezienia, anulowania rezerwacji i dodania egzemplarza. Wiadomość niczego nie rezerwuje. Naprawę i odnalezienie zaznacza bibliotekarz. Pokazuje je diagram 05, ale nie mają osobnych przypadków użycia.

## 3. Spis diagramów

Projekt zawiera 16 diagramów. Wszystkie są w pliku `Biblioteka_uczelniana.vpp`.

| Nr | Diagram | Co przedstawia |
| --- | --- | --- |
| 01 | Przypadki użycia | aktorów i funkcje systemu |
| 02 | Klasy | strukturę danych i operacje |
| 03 | Czynności: zamówienie i wydanie | drogę od wyszukania do wydania książki |
| 03a | Czynności: weryfikacja konta | rozwinięcie czynności „Zweryfikuj konto czytelnika” z diagramu 03 |
| 04 | Czynności: zwrot książki | zapis stanu egzemplarza, zwrot, powiadomienie oczekujących i opłatę |
| 04a | Czynności: stan egzemplarza | rozwinięcie czynności „Wprowadź stan egzemplarza” z diagramu 04 |
| 05 | Stany: egzemplarz | zmiany stanu klasy Egzemplarz |
| 06 | Stany: rewers | zmiany stanu klasy Rewers |
| 07 | Stany: wypożyczenie | zmiany stanu klasy Wypozyczenie |
| 08 | Sekwencja: zamówienie książki | kolejność komunikatów w UC-02 |
| 09 | Komunikacja: zwrot książki | współpracę obiektów w UC-07 |
| 10a | Harmonogramowanie: stany | stany rewersu i egzemplarza na osi dni |
| 10b | Harmonogramowanie: zapis alternatywny | te same dane w zapisie alternatywnym |
| 11 | Komponenty | części systemu i interfejsy |
| 12 | Rozlokowanie | rozmieszczenie komponentów na węzłach |
| 13 | Obiekty: po złożeniu rewersu | przykładowe obiekty (część opcjonalna) |

W pliku VP model jest podzielony na pakiety: Przypadki użycia, Model dziedziny, Zachowanie i Architektura. Każdy diagram jest podpięty pod element, który opisuje: 01 pod pakiet Przypadki użycia, 02 i 13 pod pakiet Model dziedziny, 03 i 08 pod UC-02, 04 i 09 pod UC-07, 03a i 04a pod rozwijane czynności, 05–07 pod klasy Egzemplarz, Rewers i Wypozyczenie, 10a i 10b pod pakiet Zachowanie, a 11 i 12 pod pakiet Architektura. Dzięki temu z drzewa modelu można przejść od elementu do jego diagramów.

## 4. Przypadki użycia

### 4.1. Diagram przypadków użycia

Diagram 01 zawiera 5 aktorów i 18 przypadków użycia. Przy każdym przypadku widać jego numer. Warunki i przepływy z tabel w punkcie 4.2 są też w modelu VP, w specyfikacji każdego przypadku.

[![Diagram 01: przypadki użycia](diagramy/01-przypadki-uzycia.png)](diagramy/01-przypadki-uzycia.png)

*Diagram 01: przypadki użycia*

- **Uogólnienie aktorów:** Student, Bibliotekarz i Administrator dziedziczą po Użytkowniku. Każdy z nich może więc przeglądać katalog.
- **Include:** UC-02 zawsze korzysta z UC-14. Jeśli student ma uprawnienia, korzysta też z UC-13. Strzałki prowadzą do włączanych przypadków, bo bez nich nie da się poprawnie złożyć zamówienia. UC-17 też włącza UC-14, ale korzysta tylko z części o koncie: przed przedłużeniem terminu system sprawdza, czy konto jest aktywne i ważne.
- **Extend:** UC-15 i UC-16 rozszerzają UC-07 tylko w określonych sytuacjach: przy zwrocie po terminie i przy uszkodzeniu. UC-17 rozszerza UC-03, gdy student chce zmienić termin, a UC-18 rozszerza UC-02, gdy brakuje egzemplarza. Strzałki prowadzą do przypadków bazowych.
- **Uogólnienie przypadków:** UC-10 i UC-11 to odmiany UC-09. Różnią się warunkiem wstępnym i powodem wycofania. UC-10 dotyczy egzemplarza dostępnego, ale zużytego, a powód wpisuje bibliotekarz. UC-11 dotyczy egzemplarza uszkodzonego, którego nie da się naprawić, a jako powód system podaje opis uszkodzenia zapisany przy zwrocie (UC-16).
- **System poczty** jest aktorem zewnętrznym. Przekazuje wiadomości z UC-05 oraz te, o które student poprosił w UC-18.

### 4.2. Dokumentacja przypadków użycia

Poziomy ważności zaproponowano na podstawie tematu i założeń.

#### UC-01 Przeglądaj katalog

| Pole | Opis |
| --- | --- |
| Nazwa i numer | Przeglądaj katalog, UC-01 |
| Twórca | Cały zespół |
| Poziom ważności | Wysoki |
| Typ przypadku użycia | Podstawowy |
| Aktorzy | Użytkownik (Student, Bibliotekarz, Administrator) |
| Krótki opis | Użytkownik wyszukuje książki i sprawdza ich dane. |
| Warunki wstępne | Użytkownik jest zalogowany. |
| Warunki końcowe | System pokazuje wyniki. Dane się nie zmieniają. |
| Główny przepływ zdarzeń | 1. Użytkownik wpisuje szukany tekst.<br>2. System przeszukuje katalog.<br>3. System pokazuje listę książek.<br>4. Użytkownik wybiera książkę.<br>5. System pokazuje jej dane. |
| Alternatywne przepływy/wyjątki | 3a. Nie ma pasujących książek: system informuje o tym, a użytkownik może zmienić szukany tekst. |
| Specjalne wymagania | Brak |
| Notatki i kwestie | Operacja: Katalog.wyszukaj(fraza). |

#### UC-02 Zamów książkę

| Pole | Opis |
| --- | --- |
| Nazwa i numer | Zamów książkę, UC-02 |
| Twórca | Cały zespół |
| Poziom ważności | Wysoki |
| Typ przypadku użycia | Podstawowy, zawiera UC-13 i UC-14, rozszerzany przez UC-18 |
| Aktorzy | Student |
| Krótki opis | Student składa rewers na książkę z magazynu. |
| Warunki wstępne | Student jest zalogowany. Książka jest w katalogu. |
| Warunki końcowe | Rewers ma stan „Złożony”, a egzemplarz „Zarezerwowany”. Jeśli system odrzuci zamówienie, nie tworzy rewersu ani rezerwacji. |
| Główny przepływ zdarzeń | 1. Student wybiera książkę i składa zamówienie.<br>2. System sprawdza uprawnienia (UC-14).<br>3. System szuka dostępnego egzemplarza (UC-13).<br>4. System rezerwuje egzemplarz i zapisuje rewers.<br>5. System potwierdza zamówienie. |
| Alternatywne przepływy/wyjątki | 2a. Brak uprawnień: system odmawia przyjęcia zamówienia.<br>3a. Brak egzemplarza: system informuje o tym studenta, a student może poprosić o powiadomienie (UC-18). |
| Specjalne wymagania | Rewers i rezerwacja muszą zostać zapisane razem. |
| Notatki i kwestie | Rozwinięty scenariusz jest w punkcie 5.1. Diagramy: 03 i 08. |

#### UC-03 Sprawdź zamówienia i wypożyczenia

| Pole | Opis |
| --- | --- |
| Nazwa i numer | Sprawdź zamówienia i wypożyczenia, UC-03 |
| Twórca | Cały zespół |
| Poziom ważności | Średni |
| Typ przypadku użycia | Podstawowy, rozszerzany przez UC-17 |
| Aktorzy | Student |
| Krótki opis | Student sprawdza stan swoich rewersów i wypożyczeń. |
| Warunki wstępne | Student jest zalogowany. |
| Warunki końcowe | System pokazuje dane studenta. Zmienia się tylko termin, jeśli student go przedłuży (UC-17). |
| Główny przepływ zdarzeń | 1. Student otwiera listę zamówień i wypożyczeń.<br>2. System odczytuje dane studenta.<br>3. System pokazuje stan rewersów oraz terminy odbioru i zwrotu. |
| Alternatywne przepływy/wyjątki | 2a. Student nie ma zamówień ani wypożyczeń: system pokazuje pustą listę i informację.<br>3a. Student chce zmienić termin: UC-17. |
| Specjalne wymagania | Student widzi tylko swoje dane. |
| Notatki i kwestie | Założenie zespołu. Operacje: pobierzRewersy i pobierzWypozyczenia. |

#### UC-04 Przeglądaj rewersy

| Pole | Opis |
| --- | --- |
| Nazwa i numer | Przeglądaj rewersy, UC-04 |
| Twórca | Cały zespół |
| Poziom ważności | Wysoki |
| Typ przypadku użycia | Podstawowy |
| Aktorzy | Bibliotekarz |
| Krótki opis | Bibliotekarz przegląda zamówienia studentów. |
| Warunki wstępne | Bibliotekarz jest zalogowany. |
| Warunki końcowe | System pokazuje rewersy. Ich stan zmienia się tylko w przepływie alternatywnym 4a. |
| Główny przepływ zdarzeń | 1. Bibliotekarz otwiera listę rewersów.<br>2. System pokazuje rewersy i ich stan.<br>3. Bibliotekarz wybiera rewers.<br>4. System pokazuje studenta i egzemplarz. |
| Alternatywne przepływy/wyjątki | 2a. Nie ma rewersów: system informuje o tym.<br>4a. Bibliotekarz anuluje złożony rewers: system anuluje też rezerwację egzemplarza i powiadamia oczekujących, jeśli ktoś czeka (UC-18). |
| Specjalne wymagania | Dostęp ma tylko bibliotekarz. |
| Notatki i kwestie | Możliwość anulowania rewersu to założenie zespołu. Operacje: przegladajRewersy i anulujRewers. |

#### UC-05 Przygotuj książkę do odbioru

| Pole | Opis |
| --- | --- |
| Nazwa i numer | Przygotuj książkę do odbioru, UC-05 |
| Twórca | Cały zespół |
| Poziom ważności | Wysoki |
| Typ przypadku użycia | Podstawowy |
| Aktorzy | Bibliotekarz, System poczty |
| Krótki opis | Bibliotekarz szuka egzemplarza w magazynie i oznacza rewers jako gotowy. |
| Warunki wstępne | Bibliotekarz jest zalogowany. Rewers ma stan „Złożony”. |
| Warunki końcowe | Rewers ma stan „Gotowy do odbioru”, a egzemplarz „Zarezerwowany”. Jeśli egzemplarza nie znaleziono, rewers ma stan „Anulowany”, a egzemplarz „Nieodnaleziony”. Wiadomość do studenta została przekazana Systemowi poczty. |
| Główny przepływ zdarzeń | 1. Bibliotekarz wybiera rewers.<br>2. System pokazuje sygnaturę zamówionego egzemplarza.<br>3. Bibliotekarz potwierdza w systemie, że znalazł egzemplarz.<br>4. System oznacza rewers jako gotowy i ustala termin odbioru.<br>5. System przekazuje wiadomość do Systemu poczty. |
| Alternatywne przepływy/wyjątki | 3a. Bibliotekarz zaznacza w systemie, że nie znalazł egzemplarza: system oznacza go jako nieodnaleziony, anuluje rewers i przekazuje wiadomość do Systemu poczty. Jeśli egzemplarz się nie znajdzie, bibliotekarz go wycofuje (UC-09). |
| Specjalne wymagania | Przygotowanie trwa najwyżej 1 dzień, a termin odbioru to 3 dni. |
| Notatki i kwestie | Założenie zespołu. Operacje: przygotujRewers, przygotuj, oznaczNieodnaleziony i wyslij. |

#### UC-06 Wydaj książkę

| Pole | Opis |
| --- | --- |
| Nazwa i numer | Wydaj książkę, UC-06 |
| Twórca | Cały zespół |
| Poziom ważności | Wysoki |
| Typ przypadku użycia | Podstawowy |
| Aktorzy | Bibliotekarz |
| Krótki opis | Bibliotekarz wydaje studentowi przygotowany egzemplarz. |
| Warunki wstępne | Bibliotekarz jest zalogowany. Rewers ma stan „Gotowy do odbioru”. |
| Warunki końcowe | Rewers ma stan „Zrealizowany”, egzemplarz „Wypożyczony”, a wypożyczenie „Aktywne”. |
| Główny przepływ zdarzeń | 1. Bibliotekarz wybiera w systemie wydanie książki.<br>2. Bibliotekarz odszukuje rewers studenta.<br>3. Bibliotekarz potwierdza wydanie w systemie.<br>4. System zapisuje wypożyczenie i termin zwrotu.<br>5. System zmienia stan rewersu i egzemplarza. |
| Alternatywne przepływy/wyjątki | 2a. Termin odbioru minął: rewers jest anulowany i system nie pozwala wydać na niego książki. |
| Specjalne wymagania | Wypożyczenie i zmiany stanu muszą zostać zapisane razem. |
| Notatki i kwestie | Operacje: wydajKsiazke, zrealizuj i wydaj. Wypozyczalnia.wydajKsiazke wywołuje rewers.zrealizuj(), a rewers wywołuje egzemplarz.wydaj() przez asocjację „rezerwuje”. Uprawnienia sprawdzono przy zamówieniu. |

#### UC-07 Przyjmij zwrot

| Pole | Opis |
| --- | --- |
| Nazwa i numer | Przyjmij zwrot, UC-07 |
| Twórca | Cały zespół |
| Poziom ważności | Wysoki |
| Typ przypadku użycia | Podstawowy, rozszerzany przez UC-15 i UC-16 |
| Aktorzy | Bibliotekarz |
| Krótki opis | Bibliotekarz przyjmuje zwrot i kończy wypożyczenie. |
| Warunki wstępne | Bibliotekarz jest zalogowany. Wypożyczenie ma stan „Aktywne” albo „Przetrzymane”. |
| Warunki końcowe | Data zwrotu jest zapisana. Egzemplarz ma stan „Dostępny” albo „Uszkodzony”. Wypożyczenie ma stan „Zakończone”, a w razie opłaty dopiero po jej rozliczeniu. |
| Główny przepływ zdarzeń | 1. Bibliotekarz wybiera w systemie przyjęcie zwrotu.<br>2. Bibliotekarz odszukuje wypożyczenie.<br>3. Bibliotekarz wprowadza stan egzemplarza i potwierdza zwrot.<br>4. System zapisuje datę zwrotu i zmienia stan egzemplarza.<br>5. Jeśli egzemplarz jest dostępny, a ktoś czeka na tę książkę, system powiadamia oczekujących (UC-18).<br>6. System sprawdza termin.<br>7. Wypożyczenie zostaje zakończone. |
| Alternatywne przepływy/wyjątki | 3a. Egzemplarz jest uszkodzony: UC-16.<br>6a. Termin minął: UC-15. Jeśli student płaci od razu, bibliotekarz potwierdza wpłatę i wypożyczenie się kończy.<br>6b. Student zapłaci później: wypożyczenie zostaje w stanie „Oczekuje na opłatę”, a bibliotekarz potwierdza wpłatę przy następnej wizycie studenta. |
| Specjalne wymagania | Zwrot można przyjąć tylko raz. |
| Notatki i kwestie | Rozwinięty scenariusz jest w punkcie 5.2. Diagramy: 04 i 09. Operacje: przyjmijZwrot i potwierdzWplate. |

#### UC-08 Dodaj książkę do katalogu

| Pole | Opis |
| --- | --- |
| Nazwa i numer | Dodaj książkę do katalogu, UC-08 |
| Twórca | Cały zespół |
| Poziom ważności | Wysoki |
| Typ przypadku użycia | Podstawowy |
| Aktorzy | Bibliotekarz |
| Krótki opis | Bibliotekarz dodaje nową książkę i jej egzemplarze. |
| Warunki wstępne | Bibliotekarz jest zalogowany. |
| Warunki końcowe | Książka jest w katalogu. Nowe egzemplarze są w magazynie i mają stan „Dostępny”. |
| Główny przepływ zdarzeń | 1. Bibliotekarz podaje ISBN, tytuł, autora i rok wydania.<br>2. System sprawdza dane.<br>3. System dodaje książkę.<br>4. Bibliotekarz podaje sygnatury egzemplarzy i magazyn.<br>5. System dodaje egzemplarze i powiadamia oczekujących, jeśli ktoś czeka (UC-18). |
| Alternatywne przepływy/wyjątki | 2a. Dane są niepoprawne: system prosi o poprawienie.<br>2b. Książka jest już w katalogu: bibliotekarz dodaje tylko egzemplarze. |
| Specjalne wymagania | ISBN książki i sygnatura egzemplarza nie mogą się powtarzać. |
| Notatki i kwestie | Operacje: dodajKsiazke i dodajEgzemplarz. |

#### UC-09 Wycofaj egzemplarz

| Pole | Opis |
| --- | --- |
| Nazwa i numer | Wycofaj egzemplarz, UC-09 |
| Twórca | Cały zespół |
| Poziom ważności | Średni |
| Typ przypadku użycia | Podstawowy, uogólnia UC-10 i UC-11 |
| Aktorzy | Bibliotekarz |
| Krótki opis | Bibliotekarz usuwa egzemplarz z magazynu i podaje powód. |
| Warunki wstępne | Bibliotekarz jest zalogowany. Egzemplarz ma stan „Dostępny”, „Uszkodzony” albo „Nieodnaleziony”. |
| Warunki końcowe | Egzemplarz ma stan „Wycofany”, ma zapisany powód wycofania i nie można go zamówić. |
| Główny przepływ zdarzeń | 1. Bibliotekarz odszukuje egzemplarz.<br>2. Bibliotekarz podaje powód.<br>3. Bibliotekarz potwierdza wycofanie.<br>4. System zmienia stan egzemplarza i usuwa go z magazynu. |
| Alternatywne przepływy/wyjątki | 1a. Egzemplarz jest zarezerwowany albo wypożyczony: system nie pozwala go wycofać.<br>3a. Bibliotekarz rezygnuje: dane się nie zmieniają. |
| Specjalne wymagania | Trzeba podać powód. |
| Notatki i kwestie | Dotyczy też nieodnalezionego egzemplarza. Operacje: wycofaj(powod) i usunEgzemplarz. Powód zapisuje się w atrybucie powodWycofania. |

#### UC-10 Wycofaj zużyty egzemplarz

| Pole | Opis |
| --- | --- |
| Nazwa i numer | Wycofaj zużyty egzemplarz, UC-10 |
| Twórca | Cały zespół |
| Poziom ważności | Średni |
| Typ przypadku użycia | Specjalizacja UC-09 |
| Aktorzy | Bibliotekarz |
| Krótki opis | Bibliotekarz wycofuje egzemplarz z powodu zużycia. |
| Warunki wstępne | Bibliotekarz jest zalogowany. Egzemplarz ma stan „Dostępny”, ale jest zużyty. |
| Warunki końcowe | Takie jak w UC-09. Powodem wycofania jest zużycie. |
| Główny przepływ zdarzeń | 1. Bibliotekarz odszukuje egzemplarz.<br>2. Bibliotekarz wpisuje powód: zużycie i jego opis.<br>3. Bibliotekarz potwierdza wycofanie.<br>4. System zmienia stan egzemplarza i usuwa go z magazynu. |
| Alternatywne przepływy/wyjątki | 3a. Bibliotekarz rezygnuje: dane się nie zmieniają. |
| Specjalne wymagania | Takie jak w UC-09. |
| Notatki i kwestie | Ocena zużycia należy do bibliotekarza. |

#### UC-11 Wycofaj zniszczony egzemplarz

| Pole | Opis |
| --- | --- |
| Nazwa i numer | Wycofaj zniszczony egzemplarz, UC-11 |
| Twórca | Cały zespół |
| Poziom ważności | Średni |
| Typ przypadku użycia | Specjalizacja UC-09 |
| Aktorzy | Bibliotekarz |
| Krótki opis | Bibliotekarz wycofuje egzemplarz z powodu zniszczenia. |
| Warunki wstępne | Bibliotekarz jest zalogowany. Egzemplarz ma stan „Uszkodzony” po zgłoszeniu uszkodzenia (UC-16) i nie da się go naprawić. |
| Warunki końcowe | Takie jak w UC-09. Powodem wycofania jest zniszczenie. |
| Główny przepływ zdarzeń | 1. Bibliotekarz odszukuje egzemplarz.<br>2. System podaje jako powód opis uszkodzenia zapisany przy zwrocie.<br>3. Bibliotekarz potwierdza wycofanie.<br>4. System zmienia stan egzemplarza i usuwa go z magazynu. |
| Alternatywne przepływy/wyjątki | 3a. Bibliotekarz rezygnuje: dane się nie zmieniają. |
| Specjalne wymagania | Takie jak w UC-09. |
| Notatki i kwestie | Uszkodzony egzemplarz można też naprawić. Wtedy znów jest dostępny. |

#### UC-12 Zarządzaj kontami

| Pole | Opis |
| --- | --- |
| Nazwa i numer | Zarządzaj kontami, UC-12 |
| Twórca | Cały zespół |
| Poziom ważności | Średni |
| Typ przypadku użycia | Podstawowy |
| Aktorzy | Administrator |
| Krótki opis | Administrator tworzy konta użytkowników, ustala ich ważność i limit książek studenta oraz blokuje konta studentów. |
| Warunki wstępne | Administrator jest zalogowany. |
| Warunki końcowe | Nowe konto jest zapisane albo konto studenta jest zablokowane. |
| Główny przepływ zdarzeń | 1. Administrator wybiera tworzenie konta.<br>2. Administrator podaje dane, rolę i ważność konta, a dla studenta także limit książek.<br>3. System sprawdza dane.<br>4. System zapisuje konto. |
| Alternatywne przepływy/wyjątki | 1a. Administrator blokuje konto studenta: wybiera konto i potwierdza, a system je blokuje.<br>3a. Dane są niepoprawne: system prosi o poprawienie. |
| Specjalne wymagania | Dostęp ma tylko administrator. |
| Notatki i kwestie | Założenie zespołu. Operacje: utworzKonto i zablokujKonto. |

#### UC-13 Sprawdź dostępność egzemplarza

| Pole | Opis |
| --- | --- |
| Nazwa i numer | Sprawdź dostępność egzemplarza, UC-13 |
| Twórca | Cały zespół |
| Poziom ważności | Wysoki |
| Typ przypadku użycia | Włączany do UC-02 (include) |
| Aktorzy | Student (pośrednio, przez UC-02) |
| Krótki opis | System szuka dostępnego egzemplarza. |
| Warunki wstępne | Student wybrał książkę i ma uprawnienia. |
| Warunki końcowe | System zna dostępny egzemplarz albo wie, że go nie ma. Stany się nie zmieniają. |
| Główny przepływ zdarzeń | 1. System odczytuje egzemplarze książki.<br>2. System sprawdza je po kolei.<br>3. System zwraca pierwszy dostępny egzemplarz. |
| Alternatywne przepływy/wyjątki | 1a. Książka nie ma egzemplarzy albo 2a. żaden nie jest dostępny: system zwraca informację o braku. |
| Specjalne wymagania | Brak |
| Notatki i kwestie | Operacje: znajdzDostepnyEgzemplarz i czyDostepny. |

#### UC-14 Zweryfikuj uprawnienia czytelnika

| Pole | Opis |
| --- | --- |
| Nazwa i numer | Zweryfikuj uprawnienia czytelnika, UC-14 |
| Twórca | Cały zespół |
| Poziom ważności | Wysoki |
| Typ przypadku użycia | Włączany do UC-02 i UC-17 (include) |
| Aktorzy | Student (pośrednio, przez UC-02 albo UC-17) |
| Krótki opis | System sprawdza, czy konto jest aktywne i ważne oraz czy student nie osiągnął limitu książek. |
| Warunki wstępne | Student złożył zamówienie albo prosi o przedłużenie terminu. |
| Warunki końcowe | System wie, czy student ma uprawnienia. Dane się nie zmieniają. |
| Główny przepływ zdarzeń | 1. System odczytuje konto studenta.<br>2. System sprawdza, czy konto jest aktywne i ważne.<br>3. System sprawdza limit książek.<br>4. System potwierdza uprawnienia. |
| Alternatywne przepływy/wyjątki | 2a. Konto jest nieaktywne lub nieważne: system informuje o braku uprawnień.<br>3a. Limit książek jest osiągnięty: system informuje o tym studenta. |
| Specjalne wymagania | Trzeba to sprawdzić przed rezerwacją egzemplarza. |
| Notatki i kwestie | Założenie zespołu. Operacje: czyMozeWypozyczac, czyKontoWazne i czyOsiagnietoLimit. Model nie ustala wysokości limitu. Weryfikację konta pokazuje diagram 03a. UC-17 korzysta tylko z części o koncie (kroki 1–2), bez limitu książek. Student nadpisuje czyKontoWazne(): sprawdza aktywność konta i datę ważności. |

#### UC-15 Nalicz opłatę za przetrzymanie

| Pole | Opis |
| --- | --- |
| Nazwa i numer | Nalicz opłatę za przetrzymanie, UC-15 |
| Twórca | Cały zespół |
| Poziom ważności | Średni |
| Typ przypadku użycia | Rozszerza UC-07 (extend) |
| Aktorzy | Bibliotekarz (pośrednio, przez UC-07) |
| Krótki opis | System nalicza opłatę przy zwrocie po terminie. |
| Warunki wstępne | Bibliotekarz potwierdził zwrot, a termin minął. |
| Warunki końcowe | Opłata jest zapisana, a wypożyczenie ma stan „Oczekuje na opłatę”. |
| Główny przepływ zdarzeń | 1. System oblicza opłatę.<br>2. System tworzy ją i przypisuje do wypożyczenia.<br>3. System pokazuje kwotę. |
| Alternatywne przepływy/wyjątki | 3a. Student płaci od razu: bibliotekarz potwierdza wpłatę, a wypożyczenie ma stan „Zakończone”.<br>3b. Student zapłaci później: wypożyczenie zostaje w stanie „Oczekuje na opłatę”. |
| Specjalne wymagania | Wypożyczenie może mieć najwyżej jedną taką opłatę. |
| Notatki i kwestie | Założenie zespołu. Punkt rozszerzenia: „zwrot po terminie”. Stawka nie jest ustalona. Operacje: naliczOplate, potwierdzWplate, rozlicz i oplac. |

#### UC-16 Zgłoś uszkodzenie egzemplarza

| Pole | Opis |
| --- | --- |
| Nazwa i numer | Zgłoś uszkodzenie egzemplarza, UC-16 |
| Twórca | Cały zespół |
| Poziom ważności | Średni |
| Typ przypadku użycia | Rozszerza UC-07 (extend) |
| Aktorzy | Bibliotekarz (pośrednio, przez UC-07) |
| Krótki opis | Bibliotekarz zgłasza uszkodzenie oddanego egzemplarza. |
| Warunki wstępne | Bibliotekarz przyjmuje zwrot (UC-07), a oddany egzemplarz jest uszkodzony. |
| Warunki końcowe | Uszkodzenie jest zaznaczone. Po przyjęciu zwrotu egzemplarz ma stan „Uszkodzony”. |
| Główny przepływ zdarzeń | 1. Bibliotekarz zaznacza, że egzemplarz jest uszkodzony.<br>2. System zapisuje tę informację.<br>3. Bibliotekarz wraca do przyjmowania zwrotu. |
| Alternatywne przepływy/wyjątki | Brak. Gdy egzemplarz jest nieuszkodzony, ten przypadek nie występuje. |
| Specjalne wymagania | Uszkodzonego egzemplarza nie można zamówić. |
| Notatki i kwestie | Założenie zespołu. Punkt rozszerzenia: „uszkodzenie”. W modelu odpowiada mu parametr „uszkodzony” operacji przyjmijZwrot. Wprowadzanie stanu egzemplarza pokazuje diagram 04a. |

#### UC-17 Przedłuż termin

| Pole | Opis |
| --- | --- |
| Nazwa i numer | Przedłuż termin, UC-17 |
| Twórca | Cały zespół |
| Poziom ważności | Średni |
| Typ przypadku użycia | Rozszerza UC-03 (extend), zawiera UC-14 |
| Aktorzy | Student (pośrednio, przez UC-03) |
| Krótki opis | Student przedłuża termin odbioru książki albo termin zwrotu wypożyczenia. |
| Warunki wstępne | Student wybrał rewers ze stanem „Gotowy do odbioru” albo wypożyczenie ze stanem „Aktywne”. |
| Warunki końcowe | System zapisał nowy termin. Jeśli odmówił, termin się nie zmienia. |
| Główny przepływ zdarzeń | 1. Student prosi o przedłużenie terminu.<br>2. System sprawdza konto studenta (UC-14, tylko aktywność i ważność konta).<br>3. System sprawdza, czy termin nie minął.<br>4. System zapisuje nowy termin.<br>5. System pokazuje nowy termin. |
| Alternatywne przepływy/wyjątki | 2a. Konto jest nieaktywne lub nieważne: system odmawia przedłużenia.<br>3a. Termin minął: system odmawia przedłużenia. |
| Specjalne wymagania | Student może przedłużyć tylko własny termin. |
| Notatki i kwestie | Założenie zespołu. Punkt rozszerzenia: „zmiana terminu”. Operacje: przedluzTermin i przedluz. Model nie określa, ile razy ani na jak długo można przedłużyć termin. |

#### UC-18 Poproś o powiadomienie

| Pole | Opis |
| --- | --- |
| Nazwa i numer | Poproś o powiadomienie, UC-18 |
| Twórca | Cały zespół |
| Poziom ważności | Niski |
| Typ przypadku użycia | Rozszerza UC-02 (extend) |
| Aktorzy | Student (pośrednio, przez UC-02), System poczty |
| Krótki opis | Student prosi o e-mail, gdy książka znów będzie dostępna. |
| Warunki wstępne | Student ma uprawnienia, ale żaden egzemplarz książki nie jest dostępny. |
| Warunki końcowe | Student jest na liście oczekujących na książkę. |
| Główny przepływ zdarzeń | 1. Student prosi o powiadomienie.<br>2. System zapisuje go na liście oczekujących.<br>3. System potwierdza zapis. |
| Alternatywne przepływy/wyjątki | 1a. Student nie chce powiadomienia: system nie zapisuje go na liście.<br>2a. Student jest już na liście: system nie zapisuje go drugi raz. |
| Specjalne wymagania | Wiadomość nie rezerwuje egzemplarza. Student musi złożyć nowe zamówienie. |
| Notatki i kwestie | Założenie zespołu. Punkt rozszerzenia: „brak egzemplarza”. Wiadomość wysyła się później, gdy egzemplarz staje się dostępny: po anulowaniu rewersu (UC-04), zwrocie (UC-07) albo dodaniu egzemplarzy (UC-08). Wtedy system przekazuje ją do Systemu poczty i usuwa studenta z listy. Operacje: zapiszOczekujacego, dodajOczekujacego, pobierzOczekujacych, wyslij i usunOczekujacych. |

## 5. Rozwinięte scenariusze

### 5.1. UC-02 Zamów książkę

**Scenariusz główny**

1. Student wyszukuje książkę i otwiera jej dane.
2. Student wybiera zamówienie.
3. Aplikacja wywołuje `zamowKsiazke(student, ksiazka)`.
4. Wypozyczalnia wywołuje `czyMozeWypozyczac()`. Student sprawdza swoje dane przez `czyKontoWazne()` i `czyOsiagnietoLimit()`. Ma uprawnienia.
5. Wypozyczalnia wywołuje `znajdzDostepnyEgzemplarz()` dla wybranej książki.
6. Ksiazka wywołuje `czyDostepny()` dla kolejnych egzemplarzy, aż znajdzie dostępny.
7. Wypozyczalnia wywołuje `zarezerwuj()`. Egzemplarz ma teraz stan „Zarezerwowany”.
8. Wypozyczalnia tworzy rewers komunikatem «create». Rewers ma stan „Złożony” i dostaje numer.
9. System pokazuje studentowi potwierdzenie z numerem rewersu.

**Scenariusze alternatywne**

- **4a. Brak uprawnień.** Konto jest nieaktywne lub nieważne albo limit książek jest osiągnięty. System pokazuje odmowę. Nie szuka egzemplarza i nie tworzy rewersu.
- **6a. Brak dostępnego egzemplarza.** Po sprawdzeniu wszystkich system informuje o braku. Nie tworzy rewersu. Jeśli student poprosi o powiadomienie (UC-18), `zapiszOczekujacego(student, ksiazka)` wywołuje `dodajOczekujacego(student)`.

**Wynik:** po udanym zamówieniu rewers jest gotowy do obsługi przez bibliotekarza. Jeśli zamówienie się nie uda, nie ma rewersu ani rezerwacji. Przy braku egzemplarza student może trafić na listę oczekujących.

### 5.2. UC-07 Przyjmij zwrot

**Scenariusz główny**

1. Bibliotekarz wybiera w systemie przyjęcie zwrotu.
2. Bibliotekarz odszukuje wypożyczenie ze stanem „Aktywne”.
3. Bibliotekarz zaznacza w systemie, że egzemplarz nie jest uszkodzony.
4. Bibliotekarz potwierdza zwrot. Aplikacja wywołuje `przyjmijZwrot(wypozyczenie, uszkodzony)` z wartością `false`.
5. Wypozyczalnia wywołuje `zakoncz(data)`. Wypozyczenie zapisuje datę zwrotu.
6. Wypozyczenie wywołuje `czyPoTerminie(data)`. Zwrot jest w terminie, więc wypożyczenie ma stan „Zakończone”.
7. Wypozyczalnia wywołuje `przyjmijZwrot(uszkodzony)` dla egzemplarza. Egzemplarz ma stan „Dostępny”.
8. Egzemplarz jest dostępny, więc Wypozyczalnia wywołuje `pobierzOczekujacych()` dla książki. Nikt nie czeka, więc nie wysyła wiadomości. Na koniec wywołuje `usunOczekujacych()`.
9. System potwierdza przyjęcie zwrotu.

**Scenariusze alternatywne**

- **3a. Egzemplarz jest uszkodzony (UC-16).** Bibliotekarz zaznacza uszkodzenie, a parametr `uszkodzony` ma wartość `true`. W kroku 7 egzemplarz dostaje stan „Uszkodzony”, a krok 8 jest pomijany.
- **6a. Zwrot jest po terminie (UC-15).** Przed zwrotem wypożyczenie ma stan „Przetrzymane”, a nie „Aktywne”. Wypozyczenie wywołuje `naliczOplate(data)`, tworzy opłatę i ma stan „Oczekuje na opłatę”. Kolejne kroki odbywają się normalnie. Gdy student zapłaci, od razu albo później, bibliotekarz potwierdza wpłatę przez `potwierdzWplate(wypozyczenie)`. Opłata zostaje oznaczona jako opłacona przez `oplac()`, a `rozlicz()` zmienia stan wypożyczenia na „Zakończone”.
- **3a i 6a mogą wystąpić razem.** System zapisuje wtedy uszkodzenie i nalicza opłatę za przetrzymanie. Model nie przewiduje opłaty za samo uszkodzenie.
- **8a. Ktoś czeka na książkę.** System wysyła e-mail do każdej oczekującej osoby przez `wyslij(adres, tresc)`. Potem czyści listę przez `usunOczekujacych()`.

**Wynik:** zwrot jest zapisany. Egzemplarz ma stan „Dostępny” albo „Uszkodzony”, a wypożyczenie „Zakończone” albo „Oczekuje na opłatę”.

`zakoncz(data)` rejestruje zwrot, ale nie zawsze od razu kończy wypożyczenie. Po terminie stan „Zakończone” pojawia się dopiero po `rozlicz()`.

## 6. Pozostałe diagramy

### 6.1. Diagram klas

Diagram 02 zawiera 15 klas, 3 interfejsy i 2 enumeracje. Znak `-` oznacza element prywatny, a `+` publiczny. Grot na końcu asocjacji pokazuje kierunek nawigacji: obiekt z drugiego końca zna obiekty, na które wskazuje grot, ale one jego nie. Na przykład Katalog zna swoje książki, a Ksiazka nie ma odwołania do katalogu. Krzyżyk na końcu asocjacji oznacza, że ten koniec nie jest nawigowalny. Asocjacja bez grotów jest dwukierunkowa. Przy końcach asocjacji są role i liczebności.

[![Diagram 02: klasy](diagramy/02-klasy.png)](diagramy/02-klasy.png)

*Diagram 02: klasy*

| Relacja | Przykłady | Uzasadnienie |
| --- | --- | --- |
| Uogólnienie | Student, Bibliotekarz i Administrator dziedziczą po Uzytkownik | Mają wspólne dane. Klasa Uzytkownik jest abstrakcyjna. |
| Kompozycja | Biblioteka–Katalog, Biblioteka–Magazyn, Biblioteka–Wypozyczalnia, Wypozyczenie–Oplata | Części w tym modelu nie istnieją bez całości. |
| Agregacja | Katalog–Ksiazka, Magazyn–Egzemplarz | Części mogą istnieć także poza daną całością, dlatego krotność całości to 0..1. Na przykład egzemplarz wycofany z magazynu nadal istnieje w ewidencji z zapisanym powodem, ale nie należy do żadnego magazynu. |
| Realizacja | Wypozyczalnia realizuje IObslugaWypozyczen, PowiadomieniaEmail realizuje IPowiadomienia, a Rewers i Wypozyczenie realizują IPrzedluzanie | Klasa udostępnia operacje z interfejsu. Dzięki IPrzedluzanie jedna operacja usługi przedłuża termin odbioru i termin zwrotu. |
| Zależność | Wypozyczalnia zależy od IPowiadomienia | Używa interfejsu do wysyłania wiadomości, ale nie przechowuje go jako pola. |

Ksiazka opisuje wydanie, a Egzemplarz konkretną sztukę. Dzięki temu jedna książka może mieć wiele egzemplarzy o różnych stanach. Stany rewersu i egzemplarza są w polach `status` i `stan`. Typy tych pól to enumeracje StatusRewersu i StanEgzemplarza. Ich wartości odpowiadają stanom z diagramów 05 i 06. Stan wypożyczenia, także „Przetrzymane”, wynika z terminu i daty zwrotu oraz rozliczenia opłaty, więc nie ma osobnego pola. Klasa Oczekiwanie to zapis jednego studenta na listę oczekujących na jedną książkę. Student może czekać na wiele książek, a na jedną książkę może czekać wielu studentów. Każdy taki zapis jest osobnym obiektem z datą zapisu, więc na diagramie nie ma asocjacji wiele-do-wielu. Wypozyczalnia to dział biblioteki, który przyjmuje rewersy i rejestruje wypożyczenia. Pola `dniNaPrzygotowanie` i `dniNaOdbior` przechowują terminy z założeń: 1 dzień na przygotowanie i 3 dni na odbiór. Wypozyczalnia ma te same operacje co interfejs IObslugaWypozyczen, bo go realizuje.

Student nadpisuje operację `czyKontoWazne()` z klasy Uzytkownik: oprócz daty ważności sprawdza, czy konto jest aktywne. Pole `powodWycofania` w klasie Egzemplarz przechowuje powód podany w UC-09. Wypozyczalnia jest częścią biblioteki, więc łączy je kompozycja 1–1. Operacje `anulujRewers`, `potwierdzWplate`, `przegladajRewersy`, `pobierzRewersy` i `pobierzWypozyczenia` obsługują UC-04, UC-07, UC-15 i UC-03. Przeglądanie rewersów jest operacją Wypozyczalni, a nie klasy Bibliotekarz, bo klasy aktorów przechowują tylko ich dane. Interfejs IObslugaWypozyczen obejmuje tylko rewersy, wypożyczenia i oczekujących. Wyszukiwanie w katalogu i konta użytkowników mają osobne interfejsy (punkt 6.10).

### 6.2. Czynności: zamówienie i wydanie

Diagram 03 ma tory Studenta, Systemu i Bibliotekarza. Pokazuje UC-02, UC-05 i UC-06 w typowym przebiegu oraz zapis na listę oczekujących z UC-18. Nie obejmuje nieodnalezionego egzemplarza, przedłużenia ani upływu terminu odbioru. Pokazuje je diagram 06. Diagram pokazuje tylko działania wykonywane w systemie. Szukanie egzemplarza w magazynie i przyjście studenta po książkę dzieją się poza systemem, więc nie są osobnymi akcjami.

[![Diagram 03: czynności, zamówienie i wydanie](diagramy/03-czynnosci-zamowienie.png)](diagramy/03-czynnosci-zamowienie.png)

*Diagram 03: czynności, zamówienie i wydanie*

- „Zweryfikuj konto czytelnika” to czynność rozwinięta na diagramie 03a. Konto jest tu ważne, gdy jest aktywne i nie minęła data jego ważności. UC-14 obejmuje tę weryfikację i sprawdzenie limitu. Diagram 08 łączy oba wyniki odmowne w „brak uprawnień”.
- Decyzje dotyczą kolejno konta, limitu, dostępności egzemplarza i prośby o powiadomienie. Ścieżki bez zamówienia łączą się przed końcem.
- Rozwidlenie i scalenie oznaczają, że zapis rewersu i rezerwacja nie zależą od siebie i muszą się zakończyć przed wysłaniem sygnału. Diagram 08 pokazuje jedną z możliwych kolejności.
- Sygnał „Nowy rewers” wysyła System, a odbiera Bibliotekarz. Gdy rewers jest gotowy, System wysyła sygnał „Powiadomienie o odbiorze”, a akcja odbiorcza w torze Studenta oznacza, że student dostaje wiadomość. Potem bibliotekarz wyszukuje jego rewers i rejestruje wydanie. Oba sygnały są w modelu elementami Signal, a akcja wysłania i akcja odbioru wskazują ten sam sygnał. Przepływ między nimi zostaje, bo pokazuje kolejność kroków.

Diagram 03a rozwija czynność „Zweryfikuj konto czytelnika”. System odczytuje konto i sprawdza, czy nie jest zablokowane i czy nie minęła data jego ważności. Wynik, konto ważne albo nieważne, trafia do pierwszej decyzji na diagramie 03.

[![Diagram 03a: czynności, weryfikacja konta](diagramy/03a-czynnosci-weryfikacja-konta.png)](diagramy/03a-czynnosci-weryfikacja-konta.png)

*Diagram 03a: czynności, weryfikacja konta*

### 6.3. Czynności: zwrot książki

Diagram 04 pokazuje UC-07 razem z UC-15 i UC-16 oraz powiadomienie oczekujących z UC-18. Ma tory Bibliotekarza i Systemu, bo w UC-07 z systemem pracuje tylko bibliotekarz. Student oddaje książkę i płaci poza systemem.

[![Diagram 04: czynności, zwrot książki](diagramy/04-czynnosci-zwrot.png)](diagramy/04-czynnosci-zwrot.png)

*Diagram 04: czynności, zwrot książki*

- „Wprowadź stan egzemplarza” to czynność rozwinięta na diagramie 04a. Decyzja po niej uruchamia zapis uszkodzenia tylko wtedy, gdy jest potrzebny.
- Sygnał „Zwrot przyjęty” wysyła Bibliotekarz, a odbiera System. Obie akcje wskazują ten sam element Signal.
- Data zwrotu i stan egzemplarza mogą być zapisane równolegle. Potem system powiadamia oczekujących, jeśli egzemplarz jest dostępny i ktoś czeka. Na końcu sprawdza termin. Diagram 04 pokazuje kroki procesu, a 09 wywołania operacji. Na diagramie 09 `zakoncz(data)` od razu sprawdza termin. Sprawdzenie terminu i powiadomienie nie zależą od siebie, więc wynik jest taki sam.
- Przy zwrocie po terminie system nalicza opłatę. Jeśli student płaci od razu, bibliotekarz potwierdza wpłatę i system kończy wypożyczenie. Jeśli zapłaci później, przepływ kończy się węzłem końca przepływu, a wypożyczenie zostaje w stanie „Oczekuje na opłatę” (UC-07, przepływ 6b).
- Akcja „Zakończ wypożyczenie” jest w torze Systemu i oznacza wejście w stan „Zakończone” z diagramu 07: przy zwrocie w terminie przez `zakoncz`, a po terminie przez `rozlicz`. Operacja `zakoncz(data)` działa wcześniej i rejestruje zwrot.

Diagram 04a rozwija czynność „Wprowadź stan egzemplarza”. Bibliotekarz otwiera kartę oddanego egzemplarza i zaznacza jego stan. Jeśli egzemplarz jest uszkodzony, opisuje uszkodzenie. Na końcu zatwierdza stan, a wynik trafia do decyzji na diagramie 04. Decyzja o uszkodzeniu jest więc na obu diagramach: na 04a bibliotekarz opisuje uszkodzenie, a na 04 system je zapisuje.

[![Diagram 04a: czynności, stan egzemplarza](diagramy/04a-czynnosci-stan-egzemplarza.png)](diagramy/04a-czynnosci-stan-egzemplarza.png)

*Diagram 04a: czynności, stan egzemplarza*

### 6.4. Stany egzemplarza

Diagram 05 pokazuje stany egzemplarza od dodania do wycofania. Gdy egzemplarz wraca do stanu „Dostępny”, oczekujących powiadamia Wypozyczalnia, a nie sam egzemplarz. Robi to po operacji, która zmieniła stan, tak jak w komunikatach 1.3–1.5 na diagramie 09. Dlatego stan „Dostępny” nie ma akcji wejścia. Egzemplarza w stanie „Nieodnaleziony” nie można zamówić.

[![Diagram 05: stany egzemplarza](diagramy/05-stany-egzemplarz.png)](diagramy/05-stany-egzemplarz.png)

*Diagram 05: stany egzemplarza*

| Z | Do | Przejście | Opis |
| --- | --- | --- | --- |
| początek | Dostępny | bez nazwy | Obiekt powstaje w UC-08, a dodajEgzemplarz w klasie Magazyn dodaje go do magazynu. |
| Dostępny | Zarezerwowany | zarezerwuj | Student złożył rewers. |
| Zarezerwowany | Dostępny | anulujRezerwacje | Rewers został anulowany. |
| Zarezerwowany | Nieodnaleziony | oznaczNieodnaleziony | Bibliotekarz nie znalazł egzemplarza. |
| Nieodnaleziony | Dostępny | odnajdz | Egzemplarz się znalazł i można go znów zamówić. |
| Zarezerwowany | Wypożyczony | wydaj | Bibliotekarz wydał książkę. |
| Wypożyczony | decyzja | przyjmijZwrot | Bibliotekarz przyjął zwrot. |
| decyzja | Dostępny | [nieuszkodzony] | Egzemplarz można znów zamówić. |
| decyzja | Uszkodzony | [uszkodzony] | Egzemplarza nie można zamówić. |
| Uszkodzony | Dostępny | napraw | Egzemplarz został naprawiony. |
| Dostępny, Uszkodzony lub Nieodnaleziony | Wycofany | wycofaj | Bibliotekarz wycofał egzemplarz i podał powód (pole powodWycofania). |
| Wycofany | koniec | bez nazwy | Egzemplarza nie ma już w magazynie. |

### 6.5. Stany rewersu

Diagram 06 pokazuje, jak rewers zostaje zrealizowany lub anulowany.

[![Diagram 06: stany rewersu](diagramy/06-stany-rewers.png)](diagramy/06-stany-rewers.png)

*Diagram 06: stany rewersu*

| Z | Do | Przejście | Opis |
| --- | --- | --- | --- |
| początek | Złożony | bez nazwy | Obiekt tworzy zamowKsiazke (komunikat 1.4 «create» na diagramie 08). Przy wejściu system nadaje numer. |
| Złożony | decyzja | przygotuj / zapisz wynik szukania | Bibliotekarz podaje wynik szukania, a system go zapisuje. Przy wyjściu ze stanu rewers znika z listy do przygotowania. |
| decyzja | Gotowy do odbioru | [odnaleziony] / wyslij | System ustala termin i wysyła wiadomość. |
| decyzja | Anulowany | [nieodnaleziony] / oznaczNieodnaleziony, wyslij | System oznacza egzemplarz jako nieodnaleziony i wysyła wiadomość. |
| Złożony | Anulowany | anuluj / anulujRezerwacje | Bibliotekarz anuluje rewers w UC-04. |
| Gotowy do odbioru | Anulowany | at(terminOdbioru) / anulujRezerwacje | Minął termin odbioru, a student nie odebrał książki. |
| Gotowy do odbioru | Gotowy do odbioru | przedluz [przed terminem odbioru] | System ustala nowy termin odbioru. |
| Gotowy do odbioru | Zrealizowany | zrealizuj | Książka została wydana. |
| Zrealizowany lub Anulowany | koniec | bez nazwy | Obsługa rewersu jest zakończona. |

Przy przejściu `anuluj` i po upływie terminu odbioru system wykonuje `anulujRezerwacje`, więc egzemplarz znów jest dostępny. Jeśli egzemplarza nie znaleziono, system wykonuje `oznaczNieodnaleziony`, więc nie można go zamówić. Przejście `przedluz` prowadzi do tego samego stanu, więc system ponownie wykonuje „ustal termin odbioru”. Dozór [przed terminem odbioru] dopuszcza je tylko przed upływem terminu. Zapis `at(terminOdbioru)` to zdarzenie czasowe: zachodzi w chwili, gdy mija termin odbioru. Tekst po znaku `/` to akcja wykonywana podczas przejścia. Tekst w nawiasach kwadratowych to dozór, czyli warunek przejścia. W modelu jest zapisany jako ograniczenie przejścia, a nie jako część jego nazwy.

### 6.6. Stany wypożyczenia

Diagram 07 uwzględnia przedłużenie oraz zwrot w terminie i po terminie. Termin można przedłużyć tylko w stanie „Aktywne”. Stan wynika z dat i rozliczenia opłaty, więc nie jest zapisywany w osobnym polu. Po `zakoncz` nie ma decyzji, bo stan przed zwrotem już pokazuje, czy termin minął. Zapis `at(terminZwrotu)` to zdarzenie czasowe.

[![Diagram 07: stany wypożyczenia](diagramy/07-stany-wypozyczenie.png)](diagramy/07-stany-wypozyczenie.png)

*Diagram 07: stany wypożyczenia*

| Z | Do | Przejście | Opis |
| --- | --- | --- | --- |
| początek | Aktywne | bez nazwy | Obiekt tworzy wydajKsiazke. Przy wejściu system ustala termin zwrotu. |
| Aktywne | Aktywne | przedluz | System ustala nowy termin zwrotu. |
| Aktywne | Przetrzymane | at(terminZwrotu) | Termin minął, a student nie oddał książki. |
| Aktywne | Zakończone | zakoncz | Zwrot w terminie, bez opłaty. |
| Przetrzymane | Oczekuje na opłatę | zakoncz / naliczOplate | Zwrot po terminie: system nalicza opłatę. |
| Oczekuje na opłatę | Zakończone | rozlicz / oplac | Bibliotekarz potwierdza wpłatę, a opłata zostaje oznaczona jako opłacona. |
| Zakończone | koniec | bez nazwy | Przy wejściu system zamyka wypożyczenie. Wypożyczenie jest rozliczone. |

### 6.7. Sekwencja: zamówienie książki

Diagram 08 pokazuje UC-02. Oprócz aktora ma 5 klasyfikatorów: Wypozyczalnia, Student, Ksiazka, Egzemplarz i Rewers. Aktor Student oznacza osobę, a obiekt `student : Student` jej dane w systemie.

[![Diagram 08: sekwencja, zamówienie książki](diagramy/08-sekwencja-zamowienie.png)](diagramy/08-sekwencja-zamowienie.png)

*Diagram 08: sekwencja, zamówienie książki*

| Komunikaty | Rodzaj |
| --- | --- |
| 1, 1.1, 1.1.1, 1.1.2, 1.2, 1.2.1, 1.3 | synchroniczne, każdy jest powiązany z operacją z diagramu klas, więc pokazuje jej sygnaturę |
| uprawniony, dostępny, egzemplarz, rewers, brak egzemplarza, brak uprawnień | zwrotne, bez numeru: numerowane są tylko wywołania, a odpowiedź należy do wywołania, na które odpowiada |
| 1.4 «create» | tworzący: linia przerywana z grotem do nagłówka obiektu Rewers, którego linia życia zaczyna się dopiero tutaj |

Komunikaty 1.1.1 i 1.1.2 to wywołania własne obiektu Student. Sprawdzają ważność konta i limit książek. Komunikat 1.1.1 wywołuje wersję `czyKontoWazne()` z klasy Student. Zewnętrzny operator `alt` wybiera wariant zależnie od uprawnień, a wewnętrzny od dostępności egzemplarza. Operator `loop` działa, dopóki nie znaleziono dostępnego egzemplarza i są kolejne do sprawdzenia. Paski na liniach życia to ośrodki sterowania. Wywołania własne mają własne, zagnieżdżone paski. Cała interakcja jest w ramce `sd` z nazwą diagramu. Numery pokazują kolejność i zagnieżdżenie komunikatów. Odpowiedzi „rewers”, „brak egzemplarza” i „brak uprawnień” należą do różnych wariantów, więc w jednym przebiegu pojawia się tylko jedna z nich. Zapis na listę oczekujących (UC-18) pokazuje diagram 03.

Nadawca może wysłać komunikat tylko do obiektu, który zna. Tabela podaje, skąd zna każdego odbiorcę.

| Komunikaty | Odbiorca | Skąd zna go nadawca |
| --- | --- | --- |
| 1 | wypozyczalnia : Wypozyczalnia | aplikacja wywołuje operację usługi przez interfejs IObslugaWypozyczen |
| 1.1 | student : Student | parametr student operacji zamowKsiazke |
| 1.1.1, 1.1.2 | student : Student | wywołania własne tego samego obiektu |
| 1.2 | ksiazka : Ksiazka | parametr ksiazka operacji zamowKsiazke |
| 1.2.1 | egzemplarz : Egzemplarz | asocjacja „ma” między Ksiazka i Egzemplarz (rola egzemplarze) |
| 1.3 | egzemplarz : Egzemplarz | wartość zwrócona przez 1.2 znajdzDostepnyEgzemplarz() |
| 1.4 | rewers : Rewers | obiekt powstaje w tym komunikacie, potem łączy go asocjacja „przyjmuje” |

### 6.8. Komunikacja: zwrot książki

Diagram 09 pokazuje współpracę 7 klasyfikatorów w UC-07. Komunikat 1.1.2.1 tworzy obiekt Oplata, a pozostałe są synchroniczne. Każdy z nich jest powiązany z operacją z diagramu klas, więc na diagramie widać pełną sygnaturę, np. 1.1: zakoncz(data : Date) : void. Tabela podaje komunikaty krócej, z argumentami wywołania.

[![Diagram 09: komunikacja, zwrot książki](diagramy/09-komunikacja-zwrot.png)](diagramy/09-komunikacja-zwrot.png)

*Diagram 09: komunikacja, zwrot książki*

| Nr | Komunikat | Odbiorca (skąd zna go nadawca) |
| --- | --- | --- |
| 1 | przyjmijZwrot(wypozyczenie, uszkodzony) | Wypozyczalnia (aplikacja wywołuje operację usługi przez interfejs IObslugaWypozyczen) |
| 1.1 | zakoncz(data) | Wypozyczenie (parametr wypozyczenie) |
| 1.1.1 | czyPoTerminie(data) | Wypozyczenie (wywołanie własne) |
| 1.1.2 | [po terminie] naliczOplate(data) | Wypozyczenie (wywołanie własne) |
| 1.1.2.1 | «create» | Oplata (powstaje w tym komunikacie, potem łączy ją kompozycja „powoduje”) |
| 1.2 | przyjmijZwrot(uszkodzony) | Egzemplarz (przez wypożyczenie: asocjacja „dotyczy”) |
| 1.3 | [dostępny] pobierzOczekujacych() | Ksiazka (przez egzemplarz: asocjacja „ma”, rola ksiazka) |
| 1.4 | \*[oczekujący] wyslij(adres, tresc) | IPowiadomienia (zależność Wypozyczalni od IPowiadomienia) |
| 1.5 | [dostępny] usunOczekujacych() | Ksiazka (jak w 1.3) |

Komunikat 1.1.2 pojawia się tylko przy zwrocie po terminie. Komunikat 1.1.2.1 jest jego częścią: naliczOplate tworzy obiekt Oplata. Dozór jest zapisany w polu numeru komunikatu, dlatego na diagramie stoi przed nazwą, np. 1.3 [dostępny]. Linia `powiadomienia` ma typ IPowiadomienia, bo Wypozyczalnia zna tylko interfejs, a nie klasę PowiadomieniaEmail. Komunikaty 1.3 i 1.5 pojawiają się tylko wtedy, gdy egzemplarz jest dostępny. Gwiazdka przy 1.4 oznacza powtórzenie dla każdej oczekującej osoby.

### 6.9. Harmonogramowanie

Diagramy 10a i 10b przedstawiają ten sam przykład: rewers jest przygotowany po 1 dniu, a student odbiera książkę 2 dni później. Pierwszy pokazuje stany jako poziomy na osi dni, a drugi w zapisie alternatywnym.

[![Diagram 10a: harmonogramowanie, stany](diagramy/10a-harmonogramowanie.png)](diagramy/10a-harmonogramowanie.png)

*Diagram 10a: harmonogramowanie, stany*

[![Diagram 10b: harmonogramowanie, zapis alternatywny](diagramy/10b-harmonogramowanie-alternatywne.png)](diagramy/10b-harmonogramowanie-alternatywne.png)

*Diagram 10b: harmonogramowanie, zapis alternatywny*

- Rewers przechodzi przez stany: Nieutworzony, Złożony, Gotowy do odbioru i Zrealizowany. „Nieutworzony” oznacza tylko czas przed powstaniem obiektu, dlatego nie ma go na diagramie 06.
- Egzemplarz przechodzi przez stany: Dostępny, Zarezerwowany i Wypożyczony.
- Przygotowanie może trwać najwyżej 1 dzień, a czekanie na odbiór bez przedłużenia najwyżej 3 dni. W przykładzie trwa to 1 i 2 dni, więc oba limity są spełnione.
- Komunikat `wydaj` w dniu 4 łączy realizację rewersu z wydaniem egzemplarza. W modelu odpowiada mu łańcuch: `Wypozyczalnia.wydajKsiazke` wywołuje `rewers.zrealizuj()`, a rewers wywołuje `egzemplarz.wydaj()` przez asocjację „rezerwuje”.

### 6.10. Komponenty

Diagram 11 zawiera 6 komponentów i 5 interfejsów. Komponent udostępnia interfejs oznaczony kółkiem, a pozyskuje interfejs oznaczony półokręgiem.

[![Diagram 11: komponenty](diagramy/11-komponenty.png)](diagramy/11-komponenty.png)

*Diagram 11: komponenty*

| Komponent | Rodzaj | Udostępnia | Pozyskuje |
| --- | --- | --- | --- |
| Aplikacja WWW | subsystem | – | IObslugaWypozyczen, IKatalog, IKonta |
| Obsługa wypożyczeń | service | IObslugaWypozyczen | IPowiadomienia, IDaneBiblioteki |
| Katalog książek | service | IKatalog | IDaneBiblioteki |
| Konta użytkowników | service | IKonta | IDaneBiblioteki |
| Powiadomienia | service | IPowiadomienia | – |
| Baza danych | database | IDaneBiblioteki | – |

`subsystem` to duża część systemu, a `service` udostępnia funkcje innym komponentom. `database` to rodzaj dodany w projekcie dla komponentu, który przechowuje dane.

Interfejsy IObslugaWypozyczen i IPowiadomienia są też na diagramie klas. IPrzedluzanie jest tylko na diagramie klas, bo nie opisuje granicy między komponentami. IKatalog, IKonta i IDaneBiblioteki są tylko na diagramach komponentów i rozlokowania, bo opisują granice między częściami systemu.

Aplikacja WWW to strony WWW i obsługa żądań z przeglądarki. Nie zawiera logiki biblioteki, tylko wywołuje ją przez interfejsy komponentów «service». Konta użytkowników przechowują konta, role i uprawnienia (UC-12) i sprawdzają, czy użytkownik ma dostęp do funkcji swojej roli. IObslugaWypozyczen obejmuje tylko rewersy, wypożyczenia i oczekujących.

### 6.11. Rozlokowanie

Diagram 12 pokazuje te same 6 komponentów rozmieszczone na węzłach. W modelu komponenty są elementami podrzędnymi węzłów, a artefakt Przeglądarka należy do węzła Komputer użytkownika. Rozmieszczenie widać więc także w drzewie modelu.

[![Diagram 12: rozlokowanie](diagramy/12-rozlokowanie.png)](diagramy/12-rozlokowanie.png)

*Diagram 12: rozlokowanie*

| Węzeł | Zawartość | Połączenie |
| --- | --- | --- |
| Komputer użytkownika | artefakt Przeglądarka | HTTPS z serwerem aplikacji |
| Serwer aplikacji | Aplikacja WWW, Obsługa wypożyczeń, Katalog książek, Konta użytkowników, Powiadomienia | HTTPS, TCP/IP i SMTP z pozostałymi węzłami |
| Serwer bazy danych | Baza danych | TCP/IP z serwerem aplikacji |
| Serwer poczty | zewnętrzny serwer, bez komponentów projektu | SMTP z serwerem aplikacji |

### 6.12. Obiekty

Diagram 13 to część opcjonalna. Przedstawia przykładowe dane po udanym UC-02: rewers ma stan „Złożony”, a jego egzemplarz „Zarezerwowany”. Egzemplarz jest powiązany z książką i magazynem. Pokazano tylko wybrane pola. Pola `status` i `stan` mają wartości nazwane tak jak literały enumeracji z diagramu 02, a łącza między obiektami są wystąpieniami asocjacji z diagramu klas. Limit 5 książek to przykład, a nie ustalona wartość.

[![Diagram 13: obiekty po złożeniu rewersu](diagramy/13-obiekty.png)](diagramy/13-obiekty.png)

*Diagram 13: obiekty po złożeniu rewersu*
