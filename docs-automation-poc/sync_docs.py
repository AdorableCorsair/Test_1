"""
Synchronizuje dane z masterdata.xml do wszystkich plikow .docx w katalogu
generated/ (albo w katalogu podanym jako argument).

To jest skrypt, ktory uruchamiasz PO KAZDEJ zmianie w masterdata.xml -
np. po aktualizacji nagłówka albo tresci kryterium akceptacji. Efekt:
kazdy dokument .docx, ktory zawiera pole (Content Control) powiazane z
danym wezlem XML, dostaje nowa wartosc - niezaleznie od tego, czy jest to
URS, protokol IQ/OQ, czy jakikolwiek inny szablon zbudowany wg tego samego
wzorca.

Uzycie:
    python3 sync_docs.py                     # synchronizuje generated/*.docx
    python3 sync_docs.py sciezka/do/plikow    # synchronizuje wskazany katalog
    python3 sync_docs.py plik1.docx plik2.docx

Co robi technicznie, dla kazdego pliku .docx:
  1. podmienia w nim Custom XML Part (customXml/itemN.xml) na aktualna
     zawartosc masterdata.xml,
  2. dla kazdego <w:dataBinding w:xpath="..."> juz obecnego w dokumencie,
     ktorego xpath odpowiada polu z masterdata.xml, podmienia widoczny
     (zcache'owany) tekst w <w:sdtContent>, zeby zmiana byla widoczna od
     razu, bez koniecznosci recznego odswiezania pol w Wordzie.

Nie tworzy nowych pol ani nie zmienia struktury dokumentu - jesli chcesz
dodac NOWE pole do szablonu, edytuj templates/build_templates.py (albo
dodaj wlasny content control w Wordzie i zwiaz go xpath-em z odpowiednim
wezlem w masterdata.xml).
"""
import sys
from pathlib import Path

import qualidoc_lib as ql

ROOT = Path(__file__).resolve().parent
MASTERDATA = ROOT / "masterdata.xml"
DEFAULT_DIR = ROOT / "generated"


def collect_targets(args):
    if not args:
        return sorted(DEFAULT_DIR.glob("*.docx"))
    targets = []
    for arg in args:
        p = Path(arg)
        if p.is_dir():
            targets.extend(sorted(p.glob("*.docx")))
        else:
            targets.append(p)
    return targets


def main():
    targets = collect_targets(sys.argv[1:])
    if not targets:
        print(f"Brak plikow .docx do synchronizacji w {DEFAULT_DIR}. "
              f"Uruchom najpierw templates/build_templates.py.")
        return

    data = ql.parse_masterdata(MASTERDATA)
    item_xml_bytes = ql.load_masterdata_bytes(MASTERDATA)
    xpath_value_map = {
        **ql.build_header_xpath_value_map(data),
        **ql.build_criteria_xpath_value_map(data),
    }

    print(f"Zrodlo danych: {MASTERDATA}")
    print(f"Pol do synchronizacji: {len(xpath_value_map)}")
    print()

    for docx_path in targets:
        if not docx_path.exists():
            print(f"[POMINIETO] {docx_path} nie istnieje")
            continue
        item_idx, was_update = ql.inject_or_update_custom_xml_part(
            docx_path, item_xml_bytes)
        updated_fields = ql.refresh_cached_sdt_text(docx_path, xpath_value_map)
        action = "zaktualizowano dane" if was_update else "wstrzyknieto dane (pierwszy raz)"
        print(f"[OK] {docx_path.name}: {action}, "
              f"odswiezono {updated_fields} pol powiazanych (item{item_idx}.xml)")

    print()
    print("Gotowe. Otworz pliki w Wordzie, aby zweryfikowac wynik "
          "(Word odswiezy pola rowniez samodzielnie po otwarciu / Ctrl+A, F9).")


if __name__ == "__main__":
    main()
