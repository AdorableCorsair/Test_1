"""
Buduje od zera dwa szablony .docx:
  - generated/URS.docx              (wymagania uzytkownika)
  - generated/IQ_OQ_Protocol.docx   (protokol kwalifikacji IQ/OQ)

Oba dokumenty wspoldziela TE SAME pola (naglowek + kryteria akceptacji),
powiazane (data-bound) z jednym zewnetrznym zrodlem danych: ../masterdata.xml.

Uruchomienie:
    python3 build_templates.py

Po zbudowaniu szablonow do dalszej pracy sluzy juz tylko ../sync_docs.py -
on aktualizuje dane w istniejacych plikach .docx, nie trzeba ponownie
uruchamiac tego skryptu (chyba ze zmienia sie STRUKTURA dokumentu, a nie
tylko dane).
"""
import sys
from pathlib import Path

import docx

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import qualidoc_lib as ql  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
MASTERDATA = ROOT / "masterdata.xml"
OUT_DIR = ROOT / "generated"
OUT_DIR.mkdir(exist_ok=True)


def add_header_block(document, data):
    document.add_heading("Nagłówek dokumentu", level=1)
    table = document.add_table(rows=0, cols=2)
    table.style = "Light Grid Accent 1"
    labels = {
        "ProjectName": "Nazwa projektu / systemu",
        "SystemName": "System",
        "DocumentNumber": "Numer dokumentu",
        "Version": "Wersja",
        "EffectiveDate": "Data obowiązywania",
        "Author": "Opracował",
    }
    for field in ql.HEADER_FIELDS:
        row = table.add_row().cells
        row[0].text = labels[field]
        ql.set_cell_bound_text(
            row[1], alias=f"Header.{field}", tag=f"Header.{field}",
            xpath=ql.header_xpath(field), initial_text=data["header"][field],
        )
    document.add_paragraph()


def build_urs(data):
    document = docx.Document()
    document.add_heading("Wymagania Użytkownika (URS)", level=0)
    add_header_block(document, data)

    document.add_heading("Kryteria akceptacji", level=1)
    document.add_paragraph(
        "Poniższe kryteria są źródłem prawdy dla testów OQ w protokole "
        "kwalifikacyjnym - zmiana treści kryterium tutaj i uruchomienie "
        "sync_docs.py automatycznie zaktualizuje odpowiadający wiersz testu "
        "w IQ_OQ_Protocol.docx."
    )
    table = document.add_table(rows=1, cols=2)
    table.style = "Light Grid Accent 1"
    hdr = table.rows[0].cells
    hdr[0].text = "ID"
    hdr[1].text = "Kryterium akceptacji"
    for crit in data["criteria"]:
        row = table.add_row().cells
        row[0].text = crit["id"]
        ql.set_cell_bound_text(
            row[1], alias=f"Criterion.{crit['id']}", tag=f"Criterion.{crit['id']}",
            xpath=ql.criterion_xpath(crit["id"]), initial_text=crit["text"],
        )

    document.add_heading("Analiza ryzyka (odniesienie)", level=1)
    for risk in data["risks"]:
        p = document.add_paragraph()
        run = p.add_run(f"{risk['id']} ({risk['severity']}): ")
        run.bold = True
        p.add_run(risk["text"])

    out_path = OUT_DIR / "URS.docx"
    document.save(out_path)
    return out_path


def build_iq_oq(data):
    document = docx.Document()
    document.add_heading("Protokół Kwalifikacji IQ/OQ", level=0)
    add_header_block(document, data)

    document.add_heading("Odniesienie do dokumentacji źródłowej", level=1)
    document.add_paragraph(
        "Niniejszy protokół odwołuje się do kryteriów akceptacji "
        "zdefiniowanych w URS.docx (patrz kolumna 'Kryterium akceptacji "
        "wg URS' poniżej - wartość jest pobierana z tego samego źródła "
        "danych co URS.docx)."
    )

    document.add_heading("Testy OQ", level=1)
    table = document.add_table(rows=1, cols=3)
    table.style = "Light Grid Accent 1"
    hdr = table.rows[0].cells
    hdr[0].text = "ID testu"
    hdr[1].text = "Kryterium akceptacji wg URS"
    hdr[2].text = "Opis testu"
    for tc in data["testcases"]:
        criterion = next(c for c in data["criteria"] if c["id"] == tc["criterion_ref"])
        row = table.add_row().cells
        row[0].text = tc["id"]
        ql.set_cell_bound_text(
            row[1], alias=f"Criterion.{criterion['id']}",
            tag=f"Criterion.{criterion['id']}",
            xpath=ql.criterion_xpath(criterion["id"]), initial_text=criterion["text"],
        )
        row[2].text = tc["description"]

    out_path = OUT_DIR / "IQ_OQ_Protocol.docx"
    document.save(out_path)
    return out_path


def main():
    data = ql.parse_masterdata(MASTERDATA)

    urs_path = build_urs(data)
    iq_oq_path = build_iq_oq(data)

    header_map = ql.build_header_xpath_value_map(data)
    criteria_map = ql.build_criteria_xpath_value_map(data)

    item_xml_bytes = ql.load_masterdata_bytes(MASTERDATA)
    for path in (urs_path, iq_oq_path):
        ql.inject_or_update_custom_xml_part(path, item_xml_bytes)
        ql.refresh_cached_sdt_text(path, {**header_map, **criteria_map})
        print(f"Zbudowano: {path}")


if __name__ == "__main__":
    main()
