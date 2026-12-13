# GD Planner

Aplikacja desktopowa dla graczy Geometry Dash (Python, Tkinter, SQLite). Pobiera aktualną listę demonów z API i pozwala zaplanować przejście wybranych poziomów: ustawić status, termin, rekord, notatki oraz własne runy.

Autorzy: Maciej Król, Alicja Pawełas

## Funkcje
- **Demonlist** – lista Main List (1-75) i Extended List (76-150) z miniaturami, wyszukiwaniem, filtrem i sortowaniem; kliknięcie miniatury otwiera film weryfikacji
- **Planer** – karty zaplanowanych poziomów z wyszukiwaniem, filtrem po statusie, sortowaniem (pozycja, nazwa, termin, rekord), usuwaniem i eksportem do CSV
- **Formularz planu** – status, data startu, planowane ukończenie, rekord, najtrudniejsze fragmenty, notatki oraz runy (np. 9-26), które można oznaczać jako ukończone
- **Statystyki** – liczba poziomów wg statusu, średni rekord, postęp runów i historia operacji
- Tryb offline: bez internetu aplikacja używa danych zapisanych w bazie
- Przykładowy plan dodawany przy pierwszym uruchomieniu

## Technologie
Python 3.10+, Tkinter, SQLite, Pillow 

## Uruchomienie
```
pip install -r requirements.txt
python main.py
```
Testy: `python -m unittest -v`

## Baza danych
Plik `planner.db` (tworzy się automatycznie), 4 tabele:
- `levels` – lista poziomów
- `plans` – plan dla jednego poziomu (klucz obcy do `levels`)
- `runs` – runy planu (klucz obcy do `plans`, usuwane razem z planem)
- `history` – historia operacji

## Struktura
- `main.py` – okno główne i menu
- `widgets.py` – wspólne kolory, tło i ładowanie miniatur
- `demonlist_view.py`, `planner_view.py`, `stats_view.py` – widoki
- `form.py` – okno formularza planu
- `db.py` – operacje na bazie
- `logic.py` – walidacja i obliczenia
- `api.py` – pobieranie danych 
- `test_logic.py`, `test_db.py` – testy (12 scenariuszy)

## Podział pracy
**Osoba 1 Maciej Król(Team Leader / Logic):** `api.py`, `db.py`, `demonlist_view.py`, `stats_view.py`, `test_db.py`

**Osoba 2 Alicja Pawełas(UI / Quality):** `main.py`, `widgets.py`, `planner_view.py`, `form.py`, `logic.py`, `test_logic.py`, `README.md`

Zmiany scalamy przez pull requesty na GitHubie, każda osoba pracuje na własnych gałęziach.

## Zrobione i niezrobione
Zrobione: wszystkie funkcje z listy powyżej, eksport CSV, statystyki, historia operacji, 12 testów.

Niezrobione: import CSV, raport PDF, konta użytkowników.
