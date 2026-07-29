# Automatyzacja workflow dokumentacji kwalifikacyjnej (URS → IQ/OQ)

Prototyp pokazujący, jak zbudować **jedno źródło prawdy** dla danych
współdzielonych między dokumentami walidacyjnymi w Wordzie (URS, DQ,
protokoły IQ/OQ, raporty z testów, CAPA, analiza ryzyka), tak żeby:

- zmiana **nagłówka** dokumentu (nazwa projektu, numer dokumentu, wersja...)
  propagowała się automatycznie do wszystkich powiązanych dokumentów,
- zmiana **kryterium akceptacji** w URS propagowała się automatycznie do
  odpowiadającego testu w protokole IQ/OQ.

Copilot **nie jest** mechanizmem, który to zapewnia (patrz sekcja
["Gdzie w tym wszystkim jest Copilot"](#gdzie-w-tym-wszystkim-jest-copilot)
poniżej) — to natywny mechanizm Worda: **Content Controls + Custom XML
Parts (data binding)**. Ten katalog jest działającym dowodem koncepcji tego
mechanizmu, w wersji sterowanej skryptem Python zamiast interfejsu Worda.

## Jak to działa (mechanizm)

Plik `.docx` to zip zawierający m.in.:
- `word/document.xml` — treść dokumentu,
- `customXml/itemN.xml` — dowolne dane XML "przypięte" do pliku (niewidoczne
  dla czytelnika, widoczne tylko dla pól, które się do nich odwołują).

Pole w dokumencie (Content Control, czyli `<w:sdt>`) może mieć
`<w:dataBinding w:xpath="...">`, które wskazuje konkretny węzeł w
`customXml/itemN.xml`. **Ten sam zestaw danych można "wpiąć" do wielu
różnych plików .docx** — jeśli zaktualizujesz dane źródłowe i podmienisz
customXml w każdym pliku, wszystkie powiązane pola (w URS, w IQ/OQ, w
raportach z testów) pokazują tę samą, aktualną wartość.

```
masterdata.xml  (jedyne miejsce edycji danych wspólnych)
      │
      │  sync_docs.py
      ▼
┌─────────────┐        ┌────────────────────┐
│  URS.docx   │        │ IQ_OQ_Protocol.docx │
│ (naglówek,  │        │ (naglówek + tabela  │
│  kryteria)  │        │  testów wg kryteriów)│
└─────────────┘        └────────────────────┘
```

## Struktura katalogu

```
docs-automation-poc/
├── masterdata.xml              # jedyne miejsce edycji danych wspólnych
├── qualidoc_lib.py              # biblioteka: budowanie i synchronizacja pól
├── templates/
│   └── build_templates.py       # buduje URS.docx i IQ_OQ_Protocol.docx od zera
├── sync_docs.py                 # propaguje zmiany z masterdata.xml do .docx
├── generated/                   # wygenerowane dokumenty (przykładowy wynik)
│   ├── URS.docx
│   └── IQ_OQ_Protocol.docx
└── requirements.txt
```

## Użycie

```bash
pip install -r requirements.txt

# 1) zbuduj szablony od zera (uruchamiasz raz, albo gdy zmieniasz STRUKTURĘ
#    dokumentu, np. dodajesz nową sekcję)
python3 templates/build_templates.py

# 2) edytuj masterdata.xml (np. zmień kryterium akceptacji AC-02)

# 3) zsynchronizuj wszystkie dokumenty w generated/
python3 sync_docs.py
```

Otwórz wynikowe pliki w Wordzie i sprawdź:
- sekcję "Nagłówek dokumentu" — te same wartości w obu plikach,
- w URS.docx tabelę "Kryteria akceptacji" i w IQ_OQ_Protocol.docx tabelę
  "Testy OQ" — kolumna z kryterium akceptacji ma identyczną treść w obu
  dokumentach, bo pochodzi z tego samego węzła `masterdata.xml`.

Word po otwarciu pliku automatycznie odświeża pola powiązane z danymi;
`sync_docs.py` dodatkowo z góry aktualizuje "zcache'owaną" treść pól, więc
zmiana jest widoczna natychmiast, bez ręcznego Ctrl+A → F9.

**Uwaga dot. środowiska tej sesji:** poprawność wygenerowanych plików
zweryfikowałem przez parsowanie struktury ZIP/XML wg specyfikacji OOXML
(zgodność z konwencjami rzeczywistych plików Worda) — w tym środowisku
LibreOffice headless nie renderuje żadnych plików .docx (nawet zupełnie
pustego dokumentu wygenerowanego samym python-docx), więc nie mogłem
zrobić wizualnego renderu. **Otwórz pliki z `generated/` w prawdziwym
Wordzie, żeby to potwierdzić wizualnie** — to jest jedyny krok, którego
nie mogłem wykonać za Ciebie.

## Gdzie w tym wszystkim jest Copilot

Ten mechanizm (content controls + custom XML) działa **niezależnie od
Copilota** — to czysty Word/OOXML. Copilot ma tu inną, uzupełniającą rolę:

- **Generowanie narracji na podstawie danych** — Copilot w Wordzie (i
  Copilot Chat z załączonymi plikami z OneDrive/SharePoint) potrafi
  odwołać się do treści innego dokumentu (np. `@CHC.docx`, `@URS.docx`) i
  zaproponować tekst: uzasadnienie testu, opis ryzyka, streszczenie CAPA.
  To dobre miejsce na Copilota — **szkic tekstu, nie dane krytyczne**.
- **Nie używaj Copilota jako jedynego mechanizmu przenoszenia kryteriów
  akceptacji / numerów referencyjnych między dokumentami.** Wygenerowany
  tekst nie ma gwarancji spójności słowo-w-słowo i nie zostawia śladu
  "to pole pochodzi z tamtego dokumentu" — a to jest kluczowe w audycie.
  Do tego służą pola powiązane danymi (ten POC).
- Praktyczny podział pracy: **dane liczbowe/kryteria/numery → content
  controls + masterdata.xml (albo Excel/SharePoint/Dataverga, patrz niżej)
  Copilot → tekst opisowy wokół tych danych**, który QA i tak przegląda.

## Skalowanie poza ten POC: Power Automate + centralne źródło danych

`masterdata.xml` w tym POC to uproszczenie na potrzeby demonstracji. W
realnym środowisku pracy z wieloma projektami/systemami sensowniej jest
trzymać dane w **Excelu, liście SharePoint albo Dataverse** (żeby QA mogła
edytować dane w znanym interfejsie, a nie w pliku XML), a propagację
zautomatyzować przez **Power Automate** zamiast lokalnego skryptu:

1. **Lista SharePoint** `Kwalifikacje` z kolumnami: `NumerDokumentu`,
   `NazwaProjektu`, `Wersja`, `KryteriumAC01`, `KryteriumAC02`, ...
2. Szablony `.docx` w bibliotece SharePoint, z Content Controls (tak jak w
   `templates/build_templates.py`), otagowanymi tymi samymi nazwami co
   kolumny listy.
3. Flow w Power Automate:
   - **Trigger**: "When an item is created or modified" (na liście
     `Kwalifikacje`),
   - **Akcja**: "Populate a Microsoft Word Template" (Word Online
     (Business)) — mapujesz kolumny listy na pola szablonu,
   - **Akcja**: "Create file" (SharePoint) — zapisuje wygenerowany/
     zaktualizowany dokument do biblioteki docelowej (URS, IQ/OQ...),
   - opcjonalnie: "Send an email notification" do QA o wygenerowaniu nowej
     wersji dokumentu do przeglądu.
4. Dla wielu dokumentów pochodnych (URS → IQ → OQ → raport z testów)
   powtarzasz akcję "Populate a Microsoft Word Template" per szablon w tym
   samym flow, więc jedna zmiana w liście aktualizuje wszystkie na raz.

To dokładnie ten sam mechanizm co w tym POC (content controls + dane
źródłowe), tylko "silnikiem propagacji" jest Power Automate zamiast
lokalnego skryptu Python — wybierz to, co lepiej pasuje do Twojego
środowiska (Python, jeśli chcesz pracować lokalnie i mieć pełną kontrolę
nad strukturą; Power Automate, jeśli chcesz, żeby działało "w chmurze" bez
uruchamiania czegokolwiek ręcznie).

## Ograniczenia i uwagi regulacyjne (GMP / Part 11 / Annex 11)

- To repozytorium to **prototyp koncepcyjny**, nie zwalidowane narzędzie
  QMS. Zanim użyjesz podobnego mechanizmu do dokumentów podlegających
  zatwierdzeniu (URS, IQ/OQ, raporty), przeprowadź ocenę ryzyka i (w
  zależności od krytyczności) lekką walidację samego narzędzia/procesu
  jako systemu skomputeryzowanego.
- Automatyczne uzupełnianie pól **nie zastępuje przeglądu i zatwierdzenia**
  przez QA — traktuj wygenerowaną treść jako projekt do weryfikacji, nie
  jako gotowy, zatwierdzony dokument.
- Zadbaj o **ślad audytowy zmian w źródle danych** (kto, kiedy, co
  zmienił) — lista SharePoint/Dataverse ma to wbudowane (historia wersji),
  plik `masterdata.xml` w repozytorium git też (git log), ale trzeba to
  świadomie zaprojektować, jeśli przejdziesz na inne źródło danych.
- Treści generowane przez Copilota w dokumentach GxP powinny być wyraźnie
  oznaczone do przeglądu przez człowieka przed zatwierdzeniem.

## Rozszerzanie POC

- Nowe pole współdzielone: dodaj węzeł w `masterdata.xml`, dodaj
  odpowiednią funkcję `xpath` w `qualidoc_lib.py` (wzorem `header_xpath` /
  `criterion_xpath`), użyj `add_bound_paragraph` / `set_cell_bound_text` w
  `templates/build_templates.py`.
- Nowy typ dokumentu (np. `CAPA.docx`, raport z testów): dodaj funkcję
  `build_xxx(data)` w `templates/build_templates.py`, wywołującą te same
  helpery — automatycznie skorzysta z tego samego `masterdata.xml` i
  będzie obsługiwana przez `sync_docs.py` bez zmian.
