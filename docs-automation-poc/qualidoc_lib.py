"""
Wspolna biblioteka POC: content controls (Structured Document Tags) powiazane
z jednym zewnetrznym zrodlem danych (Custom XML Part) w plikach .docx.

Mechanizm w skrocie (natywny format Word / OOXML, zero VBA i zero dodatkow):
  - kazdy .docx to zip zawierajacy m.in. word/document.xml (tresc) oraz
    (opcjonalnie) customXml/itemN.xml (dowolne dane XML "przypiete" do pliku).
  - pole w dokumencie (Content Control, <w:sdt>) moze miec <w:dataBinding>
    wskazujacy xpath-em konkretny wezel w customXml/itemN.xml.
  - ten sam customXml moze byc wpiety do wielu roznych plikow .docx - jesli
    zaktualizujemy dane i podmienimy customXml w kazdym z nich, wszystkie
    powiazane pola (w URS, IQ/OQ, raportach z testow...) pokazuja te sama,
    aktualna wartosc.

Ten plik dostarcza:
  - budowanie pol powiazanych z danymi (add_bound_paragraph / add_bound_run
    w komorce tabeli),
  - wstrzykniecie/aktualizacje Custom XML Part wewnatrz istniejacego .docx
    (inject_or_update_custom_xml_part),
  - podmiane "cache'owanego" tekstu wewnatrz <w:sdt> na podstawie xpath,
    zeby wartosc byla widoczna natychmiast, bez koniecznosci recznego
    odswiezania pol w Wordzie (Ctrl+A, F9).
"""
import re
import uuid
import zipfile
import shutil
from pathlib import Path

from lxml import etree
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
CT_NS = "http://schemas.openxmlformats.org/package/2006/content-types"
PR_NS = "http://schemas.openxmlformats.org/package/2006/relationships"
DS_NS = "http://schemas.openxmlformats.org/officeDocument/2006/customXml"

CUSTOMXML_REL_TYPE = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/customXml"
CUSTOMXMLPROPS_REL_TYPE = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/customXmlProps"
CUSTOMXMLPROPS_CONTENT_TYPE = "application/vnd.openxmlformats-officedocument.customXmlProperties+xml"

# GUID stale dla tego POC - identyfikuje logicznie "ten sam" zestaw danych
# (QualificationData) we wszystkich dokumentach, ktore go uzywaja.
QUALIDOC_STORE_ITEM_ID = "{9F3D2E10-4B7A-4C2E-8E51-3A7C0B1D5F2A}"
QUALIDOC_PREFIX_MAPPINGS = "xmlns:qd='urn:qualidoc-schema'"


QD_NS = "urn:qualidoc-schema"
HEADER_FIELDS = ["ProjectName", "SystemName", "DocumentNumber", "Version",
                 "EffectiveDate", "Author"]


def header_xpath(field):
    return f"/qd:QualificationData[1]/DocumentHeader[1]/{field}[1]"


def criterion_xpath(criterion_id):
    return (f"/qd:QualificationData[1]/AcceptanceCriteria[1]"
            f"/Criterion[@id='{criterion_id}'][1]")


def load_masterdata_bytes(path):
    """Wczytuje masterdata.xml i serializuje je bez komentarzy - to ta
    wersja trafia jako Custom XML Part do kazdego .docx (komentarze
    sluza tylko do czytania pliku zrodlowego przez czlowieka)."""
    parser = etree.XMLParser(remove_comments=True)
    root = etree.parse(str(path), parser).getroot()
    return etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)


def parse_masterdata(path):
    """Wczytuje masterdata.xml i zwraca proste struktury Pythona uzywane
    zarowno przy budowaniu szablonow, jak i przy synchronizacji."""
    parser = etree.XMLParser(remove_comments=True)
    root = etree.parse(str(path), parser).getroot()
    ns = {"qd": QD_NS}

    header = {}
    header_el = root.find("qd:DocumentHeader", ns)
    for field in HEADER_FIELDS:
        el = header_el.find(f"qd:{field}", ns)
        header[field] = (el.text or "").strip()

    criteria = []
    for crit in root.findall("qd:AcceptanceCriteria/qd:Criterion", ns):
        criteria.append({
            "id": crit.get("id"),
            "text": (crit.text or "").strip(),
        })

    risks = []
    for risk in root.findall("qd:RiskAssessment/qd:Risk", ns):
        risks.append({
            "id": risk.get("id"),
            "severity": risk.get("severity"),
            "text": (risk.text or "").strip(),
        })

    testcases = []
    for tc in root.findall("qd:TestCases/qd:TestCase", ns):
        desc_el = tc.find("qd:TestDescription", ns)
        testcases.append({
            "id": tc.get("id"),
            "criterion_ref": tc.get("criterionRef"),
            "description": (desc_el.text or "").strip() if desc_el is not None else "",
        })

    return {
        "header": header,
        "criteria": criteria,
        "risks": risks,
        "testcases": testcases,
    }


def build_header_xpath_value_map(data):
    """xpath -> aktualna wartosc, dla wszystkich pol naglowka (uzywane
    przez sync_docs.py, zeby zaktualizowac cache w KAZDYM dokumencie,
    niezaleznie od tego, ktore konkretnie pola naglowka on wykorzystuje)."""
    return {header_xpath(f): v for f, v in data["header"].items()}


def build_criteria_xpath_value_map(data):
    return {criterion_xpath(c["id"]): c["text"] for c in data["criteria"]}


def make_bound_sdt(alias, tag, xpath, initial_text,
                    store_item_id=QUALIDOC_STORE_ITEM_ID,
                    prefix_mappings=QUALIDOC_PREFIX_MAPPINGS):
    """Buduje <w:sdt> (content control) powiazany xpath-em z Custom XML Part."""
    sdt = OxmlElement('w:sdt')
    sdt_pr = OxmlElement('w:sdtPr')

    alias_el = OxmlElement('w:alias')
    alias_el.set(qn('w:val'), alias)
    sdt_pr.append(alias_el)

    tag_el = OxmlElement('w:tag')
    tag_el.set(qn('w:val'), tag)
    sdt_pr.append(tag_el)

    id_el = OxmlElement('w:id')
    id_el.set(qn('w:val'), str(abs(hash(tag)) % 1000000))
    sdt_pr.append(id_el)

    data_binding = OxmlElement('w:dataBinding')
    data_binding.set(qn('w:prefixMappings'), prefix_mappings)
    data_binding.set(qn('w:xpath'), xpath)
    data_binding.set(qn('w:storeItemID'), store_item_id)
    sdt_pr.append(data_binding)

    sdt_pr.append(OxmlElement('w:text'))
    sdt.append(sdt_pr)

    sdt_content = OxmlElement('w:sdtContent')
    run = OxmlElement('w:r')
    text_el = OxmlElement('w:t')
    text_el.set(qn('xml:space'), 'preserve')
    text_el.text = initial_text
    run.append(text_el)
    sdt_content.append(run)
    sdt.append(sdt_content)

    return sdt


def add_bound_paragraph(document, alias, tag, xpath, initial_text, style=None):
    """Dodaje nowy akapit w dokumencie, ktorego cala tresc jest jednym
    content control powiazanym z danymi (np. naglowek dokumentu)."""
    paragraph = document.add_paragraph(style=style)
    paragraph._p.append(make_bound_sdt(alias, tag, xpath, initial_text))
    return paragraph


def set_cell_bound_text(cell, alias, tag, xpath, initial_text):
    """Czysci komorke tabeli i wstawia w niej content control powiazany
    z danymi (uzywane w tabelach: kryteria akceptacji, testy OQ)."""
    cell.text = ""
    p = cell.paragraphs[0]
    p._p.append(make_bound_sdt(alias, tag, xpath, initial_text))
    return p


def _next_free_item_index(zin: zipfile.ZipFile) -> int:
    used = set()
    for name in zin.namelist():
        m = re.fullmatch(r"customXml/item(\d+)\.xml", name)
        if m:
            used.add(int(m.group(1)))
    idx = 1
    while idx in used:
        idx += 1
    return idx


def _find_qualidoc_item_index(zin: zipfile.ZipFile):
    """Szuka w istniejacym docx customXml/itemN.xml, ktorego korzeniem jest
    nasz schemat urn:qualidoc-schema (czyli plik byl juz raz wstrzykniety
    przez ten skrypt) - zeby przy kolejnej synchronizacji PODMIENIC go,
    zamiast dodawac kolejna, zduplikowana kopie danych."""
    for name in zin.namelist():
        if re.fullmatch(r"customXml/item(\d+)\.xml", name):
            try:
                root = etree.fromstring(zin.read(name))
            except etree.XMLSyntaxError:
                continue
            if root.tag == "{urn:qualidoc-schema}QualificationData":
                return int(re.fullmatch(r"customXml/item(\d+)\.xml", name).group(1))
    return None


def inject_or_update_custom_xml_part(docx_path: Path, item_xml_bytes: bytes,
                                      store_item_id=QUALIDOC_STORE_ITEM_ID):
    """Wstrzykuje (przy pierwszym uruchomieniu) albo podmienia (przy kolejnych
    uruchomieniach) Custom XML Part z danymi QualificationData w podanym
    pliku .docx. Nie rusza tresci dokumentu (word/document.xml) - jedynie
    dane, na ktore wskazuja juz istniejace w nim <w:dataBinding>."""
    docx_path = Path(docx_path)
    tmp_path = docx_path.with_suffix(".tmp.docx")

    with zipfile.ZipFile(docx_path, "r") as zin:
        names = zin.namelist()
        existing_idx = _find_qualidoc_item_index(zin)
        is_update = existing_idx is not None
        item_idx = existing_idx if is_update else _next_free_item_index(zin)

        item_part = f"customXml/item{item_idx}.xml"
        props_part = f"customXml/itemProps{item_idx}.xml"
        rels_part = f"customXml/_rels/item{item_idx}.xml.rels"

        contents = {name: zin.read(name) for name in names}

        # 1) dane
        contents[item_part] = item_xml_bytes

        if not is_update:
            # 2) itemProps (metadane / GUID)
            props_root = etree.Element(f"{{{DS_NS}}}datastoreItem",
                                        nsmap={"ds": DS_NS})
            props_root.set("{%s}itemID" % DS_NS, store_item_id)
            etree.SubElement(props_root, f"{{{DS_NS}}}schemaRefs")
            contents[props_part] = etree.tostring(
                props_root, xml_declaration=True, encoding="UTF-8", standalone=True)

            # 3) relacja item -> itemProps
            rels_root = etree.Element(f"{{{PR_NS}}}Relationships", nsmap={None: PR_NS})
            rel = etree.SubElement(rels_root, f"{{{PR_NS}}}Relationship")
            rel.set("Id", "rId1")
            rel.set("Type", CUSTOMXMLPROPS_REL_TYPE)
            rel.set("Target", f"itemProps{item_idx}.xml")
            contents[rels_part] = etree.tostring(
                rels_root, xml_declaration=True, encoding="UTF-8", standalone=True)

            # 4) [Content_Types].xml -> override dla itemProps
            ct_root = etree.fromstring(contents["[Content_Types].xml"])
            override = etree.SubElement(ct_root, f"{{{CT_NS}}}Override")
            override.set("PartName", f"/customXml/itemProps{item_idx}.xml")
            override.set("ContentType", CUSTOMXMLPROPS_CONTENT_TYPE)
            contents["[Content_Types].xml"] = etree.tostring(
                ct_root, xml_declaration=True, encoding="UTF-8", standalone=True)

            # 5) word/_rels/document.xml.rels -> relacja document -> item
            drels_path = "word/_rels/document.xml.rels"
            drels_root = etree.fromstring(contents[drels_path])
            existing_ids = [
                el.get("Id") for el in drels_root
                if el.get("Id", "").startswith("rId")
            ]
            next_num = 1
            nums = [int(i[3:]) for i in existing_ids if i[3:].isdigit()]
            if nums:
                next_num = max(nums) + 1
            new_rel = etree.SubElement(drels_root, f"{{{PR_NS}}}Relationship")
            new_rel.set("Id", f"rId{next_num}")
            new_rel.set("Type", CUSTOMXML_REL_TYPE)
            new_rel.set("Target", f"../customXml/item{item_idx}.xml")
            contents[drels_path] = etree.tostring(
                drels_root, xml_declaration=True, encoding="UTF-8", standalone=True)

    with zipfile.ZipFile(tmp_path, "w", zipfile.ZIP_DEFLATED) as zout:
        for name, data in contents.items():
            zout.writestr(name, data)

    shutil.move(str(tmp_path), str(docx_path))
    return item_idx, is_update


def refresh_cached_sdt_text(docx_path: Path, xpath_to_value: dict):
    """Word odswieza widoczna tresc content controls samodzielnie po otwarciu
    pliku / F9. Zeby plik pokazywal aktualne dane od razu (rowniez w
    LibreOffice albo przy podgladzie bez otwierania w Wordzie), ten skrypt
    dodatkowo podmienia 'zcache'owany' tekst wewnatrz <w:sdtContent> w
    word/document.xml, dla kazdego <w:dataBinding w:xpath="..."> zgodnego
    z mapa xpath_to_value."""
    docx_path = Path(docx_path)
    tmp_path = docx_path.with_suffix(".tmp2.docx")

    with zipfile.ZipFile(docx_path, "r") as zin:
        contents = {name: zin.read(name) for name in zin.namelist()}

    doc_xml = contents["word/document.xml"]
    root = etree.fromstring(doc_xml)
    ns = {"w": W_NS}

    updated = 0
    for sdt in root.iter(f"{{{W_NS}}}sdt"):
        sdt_pr = sdt.find("w:sdtPr", ns)
        if sdt_pr is None:
            continue
        data_binding = sdt_pr.find("w:dataBinding", ns)
        if data_binding is None:
            continue
        xpath_attr = data_binding.get(f"{{{W_NS}}}xpath")
        if xpath_attr not in xpath_to_value:
            continue
        sdt_content = sdt.find("w:sdtContent", ns)
        if sdt_content is None:
            continue
        new_value = xpath_to_value[xpath_attr]
        t_elements = sdt_content.findall(".//w:t", ns)
        if not t_elements:
            continue
        t_elements[0].text = new_value
        for extra in t_elements[1:]:
            extra.getparent().remove(extra)
        updated += 1

    contents["word/document.xml"] = etree.tostring(
        root, xml_declaration=True, encoding="UTF-8", standalone=True)

    with zipfile.ZipFile(tmp_path, "w", zipfile.ZIP_DEFLATED) as zout:
        for name, data in contents.items():
            zout.writestr(name, data)

    shutil.move(str(tmp_path), str(docx_path))
    return updated
