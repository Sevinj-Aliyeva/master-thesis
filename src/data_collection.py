from pathlib import Path
from pypdf import PdfReader, PdfWriter

project_root = Path(__file__).resolve().parents[1]


def add_pdf_page_range(writer, reader, start_pdf_page, end_pdf_page):
    """Add an inclusive 1-based PDF page range to writer."""
    for page_num in range(start_pdf_page - 1, end_pdf_page):
        writer.add_page(reader.pages[page_num])


def printed_page_to_pdf_page(printed_page):
    """
    Convert the BNP printed page number into the real PDF page number.

    In BNP_Full_2024.pdf, the printed page number shown on the page is
    2 pages behind the actual PDF position. For example:
    printed page 168 is PDF page 170.
    """
    return printed_page + 2


def write_pdf_from_printed_pages(folder, reader, output_name, printed_page_ranges):
    writer = PdfWriter()

    pdf_page_ranges = []

    for start_printed_page, end_printed_page in printed_page_ranges:
        start_pdf_page = printed_page_to_pdf_page(start_printed_page)
        end_pdf_page = printed_page_to_pdf_page(end_printed_page)
        pdf_page_ranges.append((start_pdf_page, end_pdf_page))
        add_pdf_page_range(writer, reader, start_pdf_page, end_pdf_page)

    output_path = folder / output_name

    with open(output_path, "wb") as f:
        writer.write(f)

    saved_reader = PdfReader(output_path)
    print(
        f"{output_name}: wrote {len(saved_reader.pages)} pages "
        f"from printed pages {printed_page_ranges} "
        f"(PDF pages {pdf_page_ranges})"
    )


def write_pdf_from_pdf_pages(folder, reader, output_name, pdf_page_ranges):
    writer = PdfWriter()

    for start_pdf_page, end_pdf_page in pdf_page_ranges:
        add_pdf_page_range(writer, reader, start_pdf_page, end_pdf_page)

    output_path = folder / output_name

    with open(output_path, "wb") as f:
        writer.write(f)

    saved_reader = PdfReader(output_path)
    print(f"{output_name}: wrote {len(saved_reader.pages)} pages from PDF pages {pdf_page_ranges}")


BNP_PAGE_CONFIG = {
    "2024": {
        "ar_printed_pages": [(3, 161), (168, 186)],
        "p3_pdf_pages": [(333, 636)],
        "csr_printed_pages": [(162, 167), (681, 908)],
    },
    "2025": {
        "ar_pdf_pages": [(5, 172), (179, 199)],
        "p3_pdf_pages": [(345, 654)],
        "csr_pdf_pages": [(172, 178), (701, 896)],
    },
}


def split_bnp_year(year, page_config):
    folder = project_root / "data" / "inputs" / "BNP PARIBAS" / year
    source_pdf = folder / f"BNP_Full_{year}.pdf"
    reader = PdfReader(source_pdf)

    print(f"\nSource: {source_pdf}")
    print(f"Source pages: {len(reader.pages)}")

    if "ar_printed_pages" in page_config:
        write_pdf_from_printed_pages(
            folder,
            reader,
            f"BNP_AR_{year}.pdf",
            page_config["ar_printed_pages"],
        )
    else:
        write_pdf_from_pdf_pages(
            folder,
            reader,
            f"BNP_AR_{year}.pdf",
            page_config["ar_pdf_pages"],
        )

    write_pdf_from_pdf_pages(
        folder,
        reader,
        f"BNP_P3_{year}.pdf",
        page_config["p3_pdf_pages"],
    )

    if "csr_printed_pages" in page_config:
        write_pdf_from_printed_pages(
            folder,
            reader,
            f"BNP_CSR_{year}.pdf",
            page_config["csr_printed_pages"],
        )
    else:
        write_pdf_from_pdf_pages(
            folder,
            reader,
            f"BNP_CSR_{year}.pdf",
            page_config["csr_pdf_pages"],
        )


for year, page_config in BNP_PAGE_CONFIG.items():
    split_bnp_year(year, page_config)
