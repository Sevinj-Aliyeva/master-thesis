"""
PKO Bank Polski disclosure document downloader

Downloads:
- Group Directors' Reports
- Capital Adequacy / Pillar 3-type Reports

Sustainability / Non-financial:
- PKO Bank Polski sustainability / ESG information is included in the Group Directors' Report.
- Therefore, this script does NOT download a separate sustainability PDF.
- It logs Sustainability_NonFinancial as "integrated_in_Directors_Report".

Folder structure:
    /Users/sevinjali/Desktop/master-thesis/data/inputs/PKO Bank Polski/<year>/

Logs:
    /Users/sevinjali/Desktop/master-thesis/data/logs/pko_bank_polski_download_success_log.csv
    /Users/sevinjali/Desktop/master-thesis/data/logs/pko_bank_polski_download_failed_log.csv
"""

from pathlib import Path
import requests
import hashlib
import csv
import time


# ------------------------------------------------------------
# 1. SETTINGS
# ------------------------------------------------------------

BASE_DIR = Path("/Users/sevinjali/Desktop/master-thesis/data/inputs")
LOG_DIR = Path("/Users/sevinjali/Desktop/master-thesis/data/logs")

SUCCESS_LOG = LOG_DIR / "pko_bank_polski_download_success_log.csv"
FAILED_LOG = LOG_DIR / "pko_bank_polski_download_failed_log.csv"

REQUEST_TIMEOUT = 60
SLEEP_BETWEEN_DOWNLOADS = 1.0

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0 Safari/537.36"
    )
}


# ------------------------------------------------------------
# 2. PKO BANK POLSKI DOCUMENT LINKS
# ------------------------------------------------------------

DOCUMENTS = [
    # 2023
    {
        "bank": "PKO Bank Polski",
        "year": 2023,
        "doc_type": "Annual_Governance_Report",
        "url": "https://www.pkobp.pl/api/default/01f70b02-479e-441a-8281-5d46429f1058.pdf?content-disposition=filename%3DThe_PKO_Bank_Polski_S.A._Group_Directors_Report_for_2023.pdf",
        "filename": "PKO_Bank_Polski_2023_Annual_Governance_Report.pdf",
    },
    {
        "bank": "PKO Bank Polski",
        "year": 2023,
        "doc_type": "Risk_Pillar3_Report",
        "url": "https://www.pkobp.pl/api/public/7b152fad-6656-42d2-8dd3-145dfbd6cbd6.pdf?content-disposition=filename%3DCapital_adequacy_disclosure_on_31.12.2023.pdf",
        "filename": "PKO_Bank_Polski_2023_Risk_Pillar3_Report.pdf",
    },

    # 2024
    {
        "bank": "PKO Bank Polski",
        "year": 2024,
        "doc_type": "Annual_Governance_Report",
        "url": "https://www.pkobp.pl/api/public/355371ef-7334-4dbd-8bbc-ff7eba3af2cd.pdf?content-disposition=filename%3DThe_PKO_Bank_Polski_S.A._Group_Director%E2%80%99s_Report_for_2024_%5B.pdf%5D.pdf",
        "filename": "PKO_Bank_Polski_2024_Annual_Governance_Report.pdf",
    },
    {
        "bank": "PKO Bank Polski",
        "year": 2024,
        "doc_type": "Risk_Pillar3_Report",
        "url": "https://www.pkobp.pl/api/public/06207d08-6880-4a5f-bd1a-fcaa55bc2cf0.pdf?content-disposition=filename%3DCapital_adequacy_disclosure_on_31.12.2024.pdf",
        "filename": "PKO_Bank_Polski_2024_Risk_Pillar3_Report.pdf",
    },

    # 2025
    {
        "bank": "PKO Bank Polski",
        "year": 2025,
        "doc_type": "Annual_Governance_Report",
        "url": "https://www.pkobp.pl/api/public/b87ee713-e22e-4067-8265-a1bc819a860a.pdf?content-disposition=filename%3DThe_PKO_Bank_Polski_S.A._Group_Director%E2%80%99s_Report_for_2025_%5B.pdf%5D.pdf",
        "filename": "PKO_Bank_Polski_2025_Annual_Governance_Report.pdf",
    },
    {
        "bank": "PKO Bank Polski",
        "year": 2025,
        "doc_type": "Risk_Pillar3_Report",
        "url": "https://www.pkobp.pl/api/public/c20eef5a-9552-4671-b9b1-9727f6818418.pdf?content-disposition=filename%3DCapital_adequacy_disclosure_on_31.12.2025.pdf",
        "filename": "PKO_Bank_Polski_2025_Risk_Pillar3_Report.pdf",
    },
]


# ------------------------------------------------------------
# 3. INTEGRATED SUSTAINABILITY SOURCES
# ------------------------------------------------------------

INTEGRATED_SUSTAINABILITY_SOURCES = [
    {
        "bank": "PKO Bank Polski",
        "year": 2023,
        "doc_type": "Sustainability_NonFinancial",
        "source_file": "PKO_Bank_Polski_2023_Annual_Governance_Report.pdf",
        "source_note": "Sustainability / non-financial information integrated in Group Directors' Report 2023",
    },
    {
        "bank": "PKO Bank Polski",
        "year": 2024,
        "doc_type": "Sustainability_NonFinancial",
        "source_file": "PKO_Bank_Polski_2024_Annual_Governance_Report.pdf",
        "source_note": "Sustainability statement / ESG information integrated in Group Director's Report 2024",
    },
    {
        "bank": "PKO Bank Polski",
        "year": 2025,
        "doc_type": "Sustainability_NonFinancial",
        "source_file": "PKO_Bank_Polski_2025_Annual_Governance_Report.pdf",
        "source_note": "Sustainability statement / ESG information integrated in Group Director's Report 2025",
    },
]


# ------------------------------------------------------------
# 4. HELPER FUNCTIONS
# ------------------------------------------------------------

def create_log_files():
    """Create log folder and CSV files if they do not exist."""
    LOG_DIR.mkdir(parents=True, exist_ok=True)

    if not SUCCESS_LOG.exists():
        with SUCCESS_LOG.open("w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow([
                "bank", "year", "doc_type", "url_or_note",
                "saved_path", "sha256", "status"
            ])

    if not FAILED_LOG.exists():
        with FAILED_LOG.open("w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow([
                "bank", "year", "doc_type", "url_or_note", "error"
            ])


def file_hash(path: Path) -> str:
    """Calculate SHA256 hash of a file."""
    sha256 = hashlib.sha256()

    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            sha256.update(chunk)

    return sha256.hexdigest()


def existing_hashes(folder: Path) -> set:
    """Return hashes of already downloaded PDFs in the target folder."""
    hashes = set()

    if not folder.exists():
        return hashes

    for pdf_file in folder.glob("*.pdf"):
        try:
            hashes.add(file_hash(pdf_file))
        except Exception:
            pass

    return hashes


def validate_pdf(path: Path):
    """Check that downloaded file looks like a PDF."""
    with path.open("rb") as file:
        first_bytes = file.read(5)

    if not first_bytes.startswith(b"%PDF"):
        raise ValueError("Downloaded file does not start with %PDF. It may not be a valid PDF.")


def log_success(bank, year, doc_type, url_or_note, saved_path, sha256, status):
    with SUCCESS_LOG.open("a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow([bank, year, doc_type, url_or_note, saved_path, sha256, status])


def log_failure(bank, year, doc_type, url_or_note, error):
    with FAILED_LOG.open("a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow([bank, year, doc_type, url_or_note, error])


def download_document(document: dict):
    """Download one document and save it in the correct bank/year folder."""
    bank = document["bank"]
    year = document["year"]
    doc_type = document["doc_type"]
    url = document["url"]
    filename = document["filename"]

    target_folder = BASE_DIR / bank / str(year)
    target_folder.mkdir(parents=True, exist_ok=True)

    final_path = target_folder / filename
    temp_path = target_folder / f"{filename}.part"

    print(f"\nProcessing: {bank} | {year} | {doc_type}")
    print(f"URL: {url}")

    if final_path.exists():
        existing_file_hash = file_hash(final_path)
        log_success(
            bank, year, doc_type, url,
            str(final_path), existing_file_hash,
            "already_exists"
        )
        print(f"Already exists, skipped: {final_path}")
        return

    try:
        hashes_before_download = existing_hashes(target_folder)

        response = requests.get(
            url,
            headers=HEADERS,
            timeout=REQUEST_TIMEOUT,
            stream=True,
            allow_redirects=True
        )

        response.raise_for_status()

        content_type = response.headers.get("Content-Type", "").lower()

        if "pdf" not in content_type and "octet-stream" not in content_type:
            print(f"Warning: unusual Content-Type: {content_type}")

        with temp_path.open("wb") as file:
            for chunk in response.iter_content(chunk_size=1024 * 256):
                if chunk:
                    file.write(chunk)

        validate_pdf(temp_path)

        downloaded_hash = file_hash(temp_path)

        if downloaded_hash in hashes_before_download:
            temp_path.unlink(missing_ok=True)
            log_success(
                bank, year, doc_type, url,
                str(target_folder), downloaded_hash,
                "duplicate_content_skipped"
            )
            print("Duplicate content found, skipped.")
            return

        temp_path.rename(final_path)

        log_success(
            bank, year, doc_type, url,
            str(final_path), downloaded_hash,
            "downloaded"
        )

        print(f"Downloaded successfully: {final_path}")

    except Exception as error:
        temp_path.unlink(missing_ok=True)

        log_failure(
            bank, year, doc_type, url,
            str(error)
        )

        print(f"Failed: {url}")
        print(f"Error: {error}")


def log_integrated_sustainability_source(source: dict):
    """
    Log PKO Bank Polski sustainability/non-financial source as integrated inside the Group Directors' Report.
    No separate PDF is downloaded.
    """
    bank = source["bank"]
    year = source["year"]
    doc_type = source["doc_type"]
    source_file = source["source_file"]
    source_note = source["source_note"]

    directors_report_path = BASE_DIR / bank / str(year) / source_file

    print(f"\nLogging integrated source: {bank} | {year} | {doc_type}")

    if not directors_report_path.exists():
        log_failure(
            bank, year, doc_type, source_note,
            f"Group Directors' Report not found: {directors_report_path}"
        )
        print(f"Could not log integrated sustainability source. Missing file: {directors_report_path}")
        return

    directors_report_hash = file_hash(directors_report_path)

    log_success(
        bank, year, doc_type, source_note,
        str(directors_report_path), directors_report_hash,
        "integrated_in_Directors_Report"
    )

    print(f"Logged sustainability source as integrated in: {directors_report_path}")


# ------------------------------------------------------------
# 5. RUN SCRIPT
# ------------------------------------------------------------

def main():
    create_log_files()

    for document in DOCUMENTS:
        download_document(document)
        time.sleep(SLEEP_BETWEEN_DOWNLOADS)

    for source in INTEGRATED_SUSTAINABILITY_SOURCES:
        log_integrated_sustainability_source(source)

    print("\nFinished PKO Bank Polski downloads.")
    print(f"Success log: {SUCCESS_LOG}")
    print(f"Failure log: {FAILED_LOG}")


if __name__ == "__main__":
    main()