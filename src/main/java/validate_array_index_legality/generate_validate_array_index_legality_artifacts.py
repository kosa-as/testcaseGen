import json
from pathlib import Path
from xml.sax.saxutils import escape
import zipfile

FACTORS = {
    "primitive_index_type": [
        "byte_index_without_bound_check",
        "short_index_without_bound_check",
        "int_index_without_bound_check",
        "char_index_without_bound_check",
    ],
    "missing_lower_bound_check": [
        "validate_upper_only_then_access",
    ],
    "missing_upper_bound_check": [
        "validate_lower_only_then_access",
    ],
    "off_by_one_upper_bound": [
        "index_equal_length_access",
    ],
    "check_then_index_mutation": [
        "validate_then_increment_before_access",
    ],
    "mismatched_index_validation_target": [
        "validate_i_access_j",
    ],
}


def write_json(base_dir: Path) -> None:
    output_path = base_dir / "validate_array_index_legality.json"
    output_path.write_text(json.dumps(FACTORS, indent=2), encoding="utf-8")


def col_name(position: int) -> str:
    name = ""
    while position > 0:
        position, remainder = divmod(position - 1, 26)
        name = chr(65 + remainder) + name
    return name


def build_shared_strings(columns, max_rows):
    strings = []
    index_map = {}

    def add_item(text: str) -> int:
        if text not in index_map:
            index_map[text] = len(strings)
            strings.append(text)
        return index_map[text]

    for column in columns:
        add_item(column)

    for row in range(max_rows):
        for column in columns:
            values = FACTORS[column]
            if row < len(values):
                add_item(values[row])

    return strings, index_map


def write_xlsx(base_dir: Path) -> None:
    columns = list(FACTORS.keys())
    max_rows = max(len(values) for values in FACTORS.values())
    total_rows = 1 + max_rows

    strings, string_index = build_shared_strings(columns, max_rows)

    sheet_rows = []
    for row_number in range(1, total_rows + 1):
        cells = []
        for col_pos, factor in enumerate(columns, start=1):
            ref = f"{col_name(col_pos)}{row_number}"
            if row_number == 1:
                cell_value = string_index[factor]
                cells.append(f'<c r="{ref}" t="s"><v>{cell_value}</v></c>')
            else:
                case_pos = row_number - 2
                cases = FACTORS[factor]
                if case_pos < len(cases):
                    cell_value = string_index[cases[case_pos]]
                    cells.append(f'<c r="{ref}" t="s"><v>{cell_value}</v></c>')
        sheet_rows.append(f'<row r="{row_number}">{"".join(cells)}</row>')

    dimension = f"A1:{col_name(len(columns))}{total_rows}"

    worksheet_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
        f'<dimension ref="{dimension}"/>'
        f'<sheetData>{"".join(sheet_rows)}</sheetData>'
        '</worksheet>'
    )

    shared_items = "".join(f"<si><t>{escape(item)}</t></si>" for item in strings)
    shared_strings_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<sst xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
        f'count="{len(strings)}" uniqueCount="{len(strings)}">{shared_items}</sst>'
    )

    workbook_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
        '<sheets><sheet name="factors" sheetId="1" r:id="rId1"/></sheets></workbook>'
    )

    package_rels_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" '
        'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" '
        'Target="xl/workbook.xml"/>'
        '</Relationships>'
    )

    workbook_rels_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" '
        'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" '
        'Target="worksheets/sheet1.xml"/>'
        '<Relationship Id="rId2" '
        'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" '
        'Target="styles.xml"/>'
        '<Relationship Id="rId3" '
        'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/sharedStrings" '
        'Target="sharedStrings.xml"/>'
        '</Relationships>'
    )

    styles_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
        '<fonts count="1"><font><sz val="11"/><name val="Calibri"/></font></fonts>'
        '<fills count="1"><fill><patternFill patternType="none"/></fill></fills>'
        '<borders count="1"><border/></borders>'
        '<cellStyleXfs count="1"><xf/></cellStyleXfs>'
        '<cellXfs count="1"><xf xfId="0"/></cellXfs>'
        '<cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles>'
        '</styleSheet>'
    )

    content_types_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
        '<Override PartName="/xl/workbook.xml" '
        'ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
        '<Override PartName="/xl/worksheets/sheet1.xml" '
        'ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
        '<Override PartName="/xl/styles.xml" '
        'ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>'
        '<Override PartName="/xl/sharedStrings.xml" '
        'ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sharedStrings+xml"/>'
        '</Types>'
    )

    output_path = base_dir / "validate_array_index_legality.xlsx"
    with zipfile.ZipFile(output_path, "w", compression=zipfile.ZIP_DEFLATED) as zip_file:
        zip_file.writestr("[Content_Types].xml", content_types_xml)
        zip_file.writestr("_rels/.rels", package_rels_xml)
        zip_file.writestr("xl/workbook.xml", workbook_xml)
        zip_file.writestr("xl/_rels/workbook.xml.rels", workbook_rels_xml)
        zip_file.writestr("xl/styles.xml", styles_xml)
        zip_file.writestr("xl/sharedStrings.xml", shared_strings_xml)
        zip_file.writestr("xl/worksheets/sheet1.xml", worksheet_xml)


def main() -> None:
    base_dir = Path(__file__).resolve().parent
    write_json(base_dir)
    write_xlsx(base_dir)


if __name__ == "__main__":
    main()

