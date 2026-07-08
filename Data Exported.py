"""
The following scripts are created to automatically download the disclosure documents 
of the European banks in my sample. 

Final sample:
1. BNP Paribas
2. Crédit Agricole
3. Deutsche Bank
4. Commerzbank
5. Santander
6. CaixaBank
7. Intesa Sanpaolo
8. UniCredit
9. ING Group
10. KBC Group
11. Erste Group
12. Nordea
13. SEB
14. Danske Bank
15. PKO Bank Polski

Disclosure Reports in scope of my research project:
- Annual / Governance reports
- Risk / Pillar 3-type reports 
- Sustainability / Non-financial reports

Integrated documentation notes:
-Some of the banks are integrating  Pillar 3  and/or Sustanability reports to Annual Report. In this case, scripts will export the data once.
-Because some banks stopped separate report publication and moved toward integrated reporting in 2024 or 2025, the document count may be higher in earlier years than in later years.

Folder structure:
    /Users/sevinjali/Desktop/master-thesis/data/inputs/<Bank>/<Year>/

Logs:
    /Users/sevinjali/Desktop/master-thesis/data/logs/all_banks_download_success_log.csv
    /Users/sevinjali/Desktop/master-thesis/data/logs/all_banks_download_failed_log.csv
"""

from pathlib import Path
import requests
import hashlib
import csv
import time


# 1. SETTINGS

BASE_DIR = Path("/Users/sevinjali/Desktop/master-thesis/data/inputs")
LOG_DIR = Path("/Users/sevinjali/Desktop/master-thesis/data/logs")

SUCCESS_LOG = LOG_DIR / "all_banks_download_success_log.csv"
FAILED_LOG = LOG_DIR / "all_banks_download_failed_log.csv"

REQUEST_TIMEOUT = 90
SLEEP_BETWEEN_DOWNLOADS = 1.0

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0 Safari/537.36"
    )
}


# 2. DOCUMENT LINKS

DOCUMENTS = [

    # 1.BNP PARIBAS
    # Notes: BNP Paribas is publishing a universal document where all the reports are included in one universal document.

    {
        "bank": "BNP Paribas",
        "year": 2023,
        "doc_type": "Annual_Governance_Report",
        "url": "https://invest.bnpparibas/document/universal-registration-document-and-annual-financial-report-2023",
        "filename": "BNP_Paribas_2023_Annual_Report.pdf",
    },
    {
        "bank": "BNP Paribas",
        "year": 2024,
        "doc_type": "Annual_Governance_Report",
        "url": "https://invest.bnpparibas/document/universal-registration-document-and-annual-financial-report-2024",
        "filename": "BNP_Paribas_2024_Annual_Report.pdf",
    },
    {
        "bank": "BNP Paribas",
        "year": 2025,
        "doc_type": "Annual_Governance_Report",
        "url": "https://invest.bnpparibas/document/universal-registration-document-and-annual-financial-report-2025",
        "filename": "BNP_Paribas_2025_Annual_Report.pdf",
    },

    # 2. CREDIT AGRICOLE

    {
        "bank": "Credit Agricole",
        "year": 2023,
        "doc_type": "Annual_Governance_Report",
        "url": "https://www.credit-agricole.com/en/content/download/203042/file/CASA_URD_2023_EN.pdf",
        "filename": "Credit_Agricole_2023_Annual_Report.pdf",
    },
    {
        "bank": "Credit Agricole",
        "year": 2023,
        "doc_type": "Sustainability_NonFinancial",
        "url": "https://www.credit-agricole.com/en/content/download/203051/file/CASA_DPEF_2023_EN.pdf",
        "filename": "Credit_Agricole_2023_Sustainability_NonFinancial.pdf",
    },

    # Add/fix direct links here if your downloaded Credit Agricole 2024/2025 links differ.
    {
        "bank": "Credit Agricole",
        "year": 2024,
        "doc_type": "Annual_Governance_Report",
        "url": "https://www.credit-agricole.com/en/finance/financial-publications",
        "filename": "Credit_Agricole_2024_Annual_Report.pdf",
    },
    {
        "bank": "Credit Agricole",
        "year": 2025,
        "doc_type": "Annual_Governance_Report",
        "url": "https://www.credit-agricole.com/en/finance/financial-publications",
        "filename": "Credit_Agricole_2025_Annual_Report.pdf",
    },

    # ========================================================
    # DEUTSCHE BANK
    # ========================================================

    {
        "bank": "Deutsche Bank",
        "year": 2023,
        "doc_type": "Annual_Governance_Report",
        "url": "https://investor-relations.db.com/files/documents/annual-reports/2024/Annual-Report-2023.pdf",
        "filename": "Deutsche_Bank_2023_Annual_Report.pdf",
    },
    {
        "bank": "Deutsche Bank",
        "year": 2023,
        "doc_type": "Risk_Pillar3_Report",
        "url": "https://investor-relations.db.com/files/documents/regulatory-reporting/2024/Pillar-3-Report-as-of-December-31-2023.pdf",
        "filename": "Deutsche_Bank_2023_Risk_Pillar3_Report.pdf",
    },
    {
        "bank": "Deutsche Bank",
        "year": 2023,
        "doc_type": "Sustainability_NonFinancial",
        "url": "https://investor-relations.db.com/files/documents/annual-reports/2024/Non-Financial-Report-2023.pdf",
        "filename": "Deutsche_Bank_2023_Sustainability_NonFinancial.pdf",
    },
    {
        "bank": "Deutsche Bank",
        "year": 2024,
        "doc_type": "Annual_Governance_Report",
        "url": "https://investor-relations.db.com/files/documents/annual-reports/2025/Annual-Report-2024.pdf",
        "filename": "Deutsche_Bank_2024_Annual_Report.pdf",
    },
    {
        "bank": "Deutsche Bank",
        "year": 2024,
        "doc_type": "Risk_Pillar3_Report",
        "url": "https://investor-relations.db.com/files/documents/regulatory-reporting/2025/Pillar-3-Report-as-of-December-31-2024.pdf",
        "filename": "Deutsche_Bank_2024_Risk_Pillar3_Report.pdf",
    },
    {
        "bank": "Deutsche Bank",
        "year": 2025,
        "doc_type": "Annual_Governance_Report",
        "url": "https://investor-relations.db.com/files/documents/annual-reports/2026/Annual-Report-2025.pdf",
        "filename": "Deutsche_Bank_2025_Annual_Report.pdf",
    },
    {
        "bank": "Deutsche Bank",
        "year": 2025,
        "doc_type": "Risk_Pillar3_Report",
        "url": "https://investor-relations.db.com/files/documents/regulatory-reporting/2026/Pillar-3-Report-as-of-December-31-2025.pdf",
        "filename": "Deutsche_Bank_2025_Risk_Pillar3_Report.pdf",
    },

    # ========================================================
    # COMMERZBANK
    # ========================================================

    {
        "bank": "Commerzbank",
        "year": 2023,
        "doc_type": "Annual_Governance_Report",
        "url": "https://investor-relations.commerzbank.com/media/document/a4a0289b-8864-4714-8fd7-09f345e0f9fe/assets/2023_Annual_Report.pdf",
        "filename": "Commerzbank_2023_Annual_Report.pdf",
    },
    {
        "bank": "Commerzbank",
        "year": 2024,
        "doc_type": "Annual_Governance_Report",
        "url": "https://investor-relations.commerzbank.com/media/document/annual-report-2024.pdf",
        "filename": "Commerzbank_2024_Annual_Report.pdf",
    },
    {
        "bank": "Commerzbank",
        "year": 2025,
        "doc_type": "Annual_Governance_Report",
        "url": "https://investor-relations.commerzbank.com/financial-reports",
        "filename": "Commerzbank_2025_Annual_Report.pdf",
    },

    # ========================================================
    # SANTANDER
    # ========================================================

    {
        "bank": "Santander",
        "year": 2023,
        "doc_type": "Annual_Governance_Report",
        "url": "https://www.santander.com/en/shareholders-and-investors/financial-and-economic-information/annual-report",
        "filename": "Santander_2023_Annual_Report.pdf",
    },
    {
        "bank": "Santander",
        "year": 2023,
        "doc_type": "Risk_Pillar3_Report",
        "url": "https://www.santander.com/content/dam/santander-com/en/documentos/otra-informacion-relevante/2024/02/hr-2024-02-19-2023-pillar-3-disclosures-report-en.pdf",
        "filename": "Santander_2023_Risk_Pillar3_Report.pdf",
    },
    {
        "bank": "Santander",
        "year": 2024,
        "doc_type": "Risk_Pillar3_Report",
        "url": "https://www.santander.com/content/dam/santander-com/en/documentos/informe-con-relevancia-prudencial/2024/irp-2024-irp-2024-en.pdf",
        "filename": "Santander_2024_Risk_Pillar3_Report.pdf",
    },
    {
        "bank": "Santander",
        "year": 2025,
        "doc_type": "Risk_Pillar3_Report",
        "url": "https://www.santander.com/content/dam/santander-com/en/documentos/otra-informacion-relevante/2026/02/hr-2026-02-25-2025-pillar-3-disclosures-report-en.pdf",
        "filename": "Santander_2025_Risk_Pillar3_Report.pdf",
    },

    # ========================================================
    # CAIXABANK
    # ========================================================

    {
        "bank": "CaixaBank",
        "year": 2023,
        "doc_type": "Annual_Governance_Report",
        "url": "https://www.caixabank.com/deployedfiles/caixabank_com/Estaticos/PDFs/Accionistasinversores/Informacion_economico_financiera/CAIXABANK_2023_CAC_ING.pdf",
        "filename": "CaixaBank_2023_Annual_Report.pdf",
    },
    {
        "bank": "CaixaBank",
        "year": 2023,
        "doc_type": "Risk_Pillar3_Report",
        "url": "https://www.caixabank.com/deployedfiles/caixabank_com/Estaticos/PDFs/Accionistasinversores/Pillar_3_2023_Report.pdf",
        "filename": "CaixaBank_2023_Risk_Pillar3_Report.pdf",
    },
    {
        "bank": "CaixaBank",
        "year": 2023,
        "doc_type": "Sustainability_NonFinancial",
        "url": "https://www.caixabank.com/deployedfiles/caixabank_com/Estaticos/PDFs/Accionistasinversores/Informacion_economico_financiera/IGC_2023_ENG.pdf",
        "filename": "CaixaBank_2023_Sustainability_NonFinancial.pdf",
    },
    {
        "bank": "CaixaBank",
        "year": 2024,
        "doc_type": "Annual_Governance_Report",
        "url": "https://www.caixabank.com/deployedfiles/caixabank_com/Estaticos/PDFs/Accionistasinversores/Informacion_economico_financiera/Informe_Anual_Consolidado_2024_ENG.pdf",
        "filename": "CaixaBank_2024_Annual_Report.pdf",
    },
    {
        "bank": "CaixaBank",
        "year": 2024,
        "doc_type": "Risk_Pillar3_Report",
        "url": "https://www.caixabank.com/deployedfiles/caixabank_com/Estaticos/PDFs/Accionistasinversores/Informacion_economico_financiera/Pillar_3_2024_Report.pdf",
        "filename": "CaixaBank_2024_Risk_Pillar3_Report.pdf",
    },
    {
        "bank": "CaixaBank",
        "year": 2024,
        "doc_type": "Sustainability_NonFinancial",
        "url": "https://www.caixabank.com/deployedfiles/caixabank_com/Estaticos/PDFs/Sostenibilidad/Informe_de_Gestion_Consolidado_2024_Maquetado_2_ENG.pdf",
        "filename": "CaixaBank_2024_Sustainability_NonFinancial.pdf",
    },
    {
        "bank": "CaixaBank",
        "year": 2025,
        "doc_type": "Annual_Governance_Report",
        "url": "https://www.caixabank.com/deployedfiles/caixabank_com/Estaticos/PDFs/Accionistasinversores/Informacion_economico_financiera/Consolidated-Annual-Financial-Report.pdf",
        "filename": "CaixaBank_2025_Annual_Report.pdf",
    },
    {
        "bank": "CaixaBank",
        "year": 2025,
        "doc_type": "Risk_Pillar3_Report",
        "url": "https://www.caixabank.com/deployedfiles/caixabank_com/Estaticos/PDFs/Accionistasinversores/Informacion_economico_financiera/Pillar_3_Report_2025.pdf",
        "filename": "CaixaBank_2025_Risk_Pillar3_Report.pdf",
    },
    {
        "bank": "CaixaBank",
        "year": 2025,
        "doc_type": "Sustainability_NonFinancial",
        "url": "https://www.caixabank.com/deployedfiles/caixabank_com/Estaticos/PDFs/Accionistasinversores/Informacion_economico_financiera/ENG-Informe-de-Gestion-2025.pdf",
        "filename": "CaixaBank_2025_Sustainability_NonFinancial.pdf",
    },

    # ========================================================
    # INTESA SANPAOLO
    # ========================================================

    {
        "bank": "Intesa Sanpaolo",
        "year": 2023,
        "doc_type": "Annual_Governance_Report",
        "url": "https://group.intesasanpaolo.com/content/dam/portalgroup/repository-documenti/investor-relations/Contenuti/RISORSE/Documenti%20PDF/en_assemblea_2024/2023_Annual_report.pdf",
        "filename": "Intesa_Sanpaolo_2023_Annual_Report.pdf",
    },
    {
        "bank": "Intesa Sanpaolo",
        "year": 2023,
        "doc_type": "Risk_Pillar3_Report",
        "url": "https://group.intesasanpaolo.com/content/dam/portalgroup/repository-documenti/investor-relations/Contenuti/RISORSE/Documenti%20PDF/Pillar3/31122023_Pillar3.pdf",
        "filename": "Intesa_Sanpaolo_2023_Risk_Pillar3_Report.pdf",
    },
    {
        "bank": "Intesa Sanpaolo",
        "year": 2023,
        "doc_type": "Sustainability_NonFinancial",
        "url": "https://group.intesasanpaolo.com/content/dam/portalgroup/repository-documenti/sostenibilt%C3%A0/dcnf/dcnf-2023/eng/CNFS_2023.pdf",
        "filename": "Intesa_Sanpaolo_2023_Sustainability_NonFinancial.pdf",
    },
    {
        "bank": "Intesa Sanpaolo",
        "year": 2024,
        "doc_type": "Annual_Governance_Report",
        "url": "https://group.intesasanpaolo.com/content/dam/portalgroup/repository-documenti/investor-relations/bilanci-relazioni-en/2024/2024_Annual_report.pdf",
        "filename": "Intesa_Sanpaolo_2024_Annual_Report.pdf",
    },
    {
        "bank": "Intesa Sanpaolo",
        "year": 2024,
        "doc_type": "Risk_Pillar3_Report",
        "url": "https://group.intesasanpaolo.com/content/dam/portalgroup/repository-documenti/investor-relations/Contenuti/RISORSE/Documenti%20PDF/en_governance/31122024_Pillar3.pdf",
        "filename": "Intesa_Sanpaolo_2024_Risk_Pillar3_Report.pdf",
    },
    {
        "bank": "Intesa Sanpaolo",
        "year": 2025,
        "doc_type": "Annual_Governance_Report",
        "url": "https://group.intesasanpaolo.com/content/dam/portalgroup/repository-documenti/investor-relations/bilanci-relazioni-en/2025/2025_Annual_Report.pdf",
        "filename": "Intesa_Sanpaolo_2025_Annual_Report.pdf",
    },
    {
        "bank": "Intesa Sanpaolo",
        "year": 2025,
        "doc_type": "Risk_Pillar3_Report",
        "url": "https://group.intesasanpaolo.com/content/dam/portalgroup/repository-documenti/investor-relations/Contenuti/RISORSE/Documenti%20PDF/en_governance/31122025_Pillar3.pdf",
        "filename": "Intesa_Sanpaolo_2025_Risk_Pillar3_Report.pdf",
    },

    # ========================================================
    # UNICREDIT
    # ========================================================

    {
        "bank": "UniCredit",
        "year": 2023,
        "doc_type": "Annual_Governance_Report",
        "url": "https://www.unicreditgroup.eu/content/dam/unicreditgroup-eu/documents/en/investors/financial-reports/2023/4Q23/2023-Annual-Reports-and-Accounts.pdf",
        "filename": "UniCredit_2023_Annual_Report.pdf",
    },
    {
        "bank": "UniCredit",
        "year": 2023,
        "doc_type": "Risk_Pillar3_Report",
        "url": "https://www.unicreditgroup.eu/content/dam/unicreditgroup-eu/documents/en/investors/third-pillar-basel/2023/UniCredit-Group-Disclosure-Pillar-III-as-at-31-December-2023.pdf",
        "filename": "UniCredit_2023_Risk_Pillar3_Report.pdf",
    },
    {
        "bank": "UniCredit",
        "year": 2023,
        "doc_type": "Sustainability_NonFinancial",
        "url": "https://www.unicreditgroup.eu/content/dam/unicreditgroup-eu/documents/en/sustainability/sustainability-reports/2023/UniCredit_Integrated_Report_2023.pdf",
        "filename": "UniCredit_2023_Sustainability_NonFinancial.pdf",
    },
    {
        "bank": "UniCredit",
        "year": 2024,
        "doc_type": "Annual_Governance_Report",
        "url": "https://www.unicreditgroup.eu/content/dam/unicreditgroup-eu/documents/en/investors/financial-reports/2024/4Q24/2024-Annual-Reports-and-Accounts.pdf",
        "filename": "UniCredit_2024_Annual_Report.pdf",
    },
    {
        "bank": "UniCredit",
        "year": 2024,
        "doc_type": "Risk_Pillar3_Report",
        "url": "https://www.unicreditgroup.eu/content/dam/unicreditgroup-eu/documents/en/investors/third-pillar-basel/2024/UniCredit-Group-Disclosure-Pillar-III-as-at-31-December-2024.pdf",
        "filename": "UniCredit_2024_Risk_Pillar3_Report.pdf",
    },
    {
        "bank": "UniCredit",
        "year": 2025,
        "doc_type": "Annual_Governance_Report",
        "url": "https://www.unicreditgroup.eu/content/dam/unicreditgroup-eu/documents/en/investors/financial-reports/2025/4q25/2025-Annual-Reports-and-Accounts.pdf",
        "filename": "UniCredit_2025_Annual_Report.pdf",
    },
    {
        "bank": "UniCredit",
        "year": 2025,
        "doc_type": "Risk_Pillar3_Report",
        "url": "https://www.unicreditgroup.eu/content/dam/unicreditgroup-eu/documents/it/investors/terzo-pilastro-basilea-2-3/2025/UniCredit-Group-Disclosure-Pillar-III-as-at-31-December-2025.pdf",
        "filename": "UniCredit_2025_Risk_Pillar3_Report.pdf",
    },

    # ========================================================
    # ING GROUP
    # ========================================================

    {
        "bank": "ING Group",
        "year": 2023,
        "doc_type": "Annual_Governance_Report",
        "url": "https://ing.com/binaries/content/assets/documents/files/2023-ing-groep-nv-annual-report.pdf",
        "filename": "ING_2023_Annual_Report.pdf",
    },
    {
        "bank": "ING Group",
        "year": 2023,
        "doc_type": "Risk_Pillar3_Report",
        "url": "https://ing.com/binaries/content/assets/documents/files/2023-ing-groep-n.v.-additional-pillar-iii-report.pdf",
        "filename": "ING_2023_Risk_Pillar3_Report.pdf",
    },
    {
        "bank": "ING Group",
        "year": 2024,
        "doc_type": "Annual_Governance_Report",
        "url": "https://ing.com/binaries/content/assets/documents/files/2024-ing-groep-nv-annual-report.pdf",
        "filename": "ING_2024_Annual_Report.pdf",
    },
    {
        "bank": "ING Group",
        "year": 2024,
        "doc_type": "Risk_Pillar3_Report",
        "url": "https://ing.com/binaries/content/assets/documents/annual-reports/2024-ing-groep-nv-additional-pillar-iii-report.pdf",
        "filename": "ING_2024_Risk_Pillar3_Report.pdf",
    },
    {
        "bank": "ING Group",
        "year": 2025,
        "doc_type": "Annual_Governance_Report",
        "url": "https://ing.com/binaries/content/assets/documents/annual-reports/2025-ing-groep-nv-annual-report.pdf",
        "filename": "ING_2025_Annual_Report.pdf",
    },
    {
        "bank": "ING Group",
        "year": 2025,
        "doc_type": "Risk_Pillar3_Report",
        "url": "https://ing.com/binaries/content/assets/documents/annual-reports/2025-ing-groep-nv-additional-pillar-iii-report.pdf",
        "filename": "ING_2025_Risk_Pillar3_Report.pdf",
    },

    # ========================================================
    # KBC GROUP
    # ========================================================

    {
        "bank": "KBC Group",
        "year": 2023,
        "doc_type": "Annual_Governance_Report",
        "url": "https://www.kbc.com/content/dam/kbccom/doc/investor-relations/Results/jvs-2023/jvs-2023-grp-en.pdf",
        "filename": "KBC_Group_2023_Annual_Report.pdf",
    },
    {
        "bank": "KBC Group",
        "year": 2023,
        "doc_type": "Risk_Pillar3_Report",
        "url": "https://www.kbc.com/content/dam/kbccom/doc/investor-relations/Results/jvs-2023/risk-report-2023.pdf",
        "filename": "KBC_Group_2023_Risk_Pillar3_Report.pdf",
    },
    {
        "bank": "KBC Group",
        "year": 2023,
        "doc_type": "Sustainability_NonFinancial",
        "url": "https://www.kbc.com/content/dam/kbccom/doc/investor-relations/Results/jvs-2023/csr-sr-2023.pdf",
        "filename": "KBC_Group_2023_Sustainability_NonFinancial.pdf",
    },
    {
        "bank": "KBC Group",
        "year": 2024,
        "doc_type": "Annual_Governance_Report",
        "url": "https://www.kbc.com/content/dam/kbccom/doc/investor-relations/Results/jvs-2024/jvs-2024-grp-en.pdf",
        "filename": "KBC_Group_2024_Annual_Report.pdf",
    },
    {
        "bank": "KBC Group",
        "year": 2024,
        "doc_type": "Risk_Pillar3_Report",
        "url": "https://www.kbc.com/content/dam/kbccom/doc/investor-relations/Results/jvs-2024/risk-report-2024.pdf",
        "filename": "KBC_Group_2024_Risk_Pillar3_Report.pdf",
    },
    {
        "bank": "KBC Group",
        "year": 2024,
        "doc_type": "Sustainability_NonFinancial",
        "url": "https://www.kbc.com/content/dam/kbccom/doc/investor-relations/Results/jvs-2024/csr-sr-2024.pdf",
        "filename": "KBC_Group_2024_Sustainability_NonFinancial.pdf",
    },
    {
        "bank": "KBC Group",
        "year": 2025,
        "doc_type": "Annual_Governance_Report",
        "url": "https://www.kbc.com/content/dam/kbccom/doc/investor-relations/Results/jvs-2025/jvs-2025-grp-en.pdf",
        "filename": "KBC_Group_2025_Annual_Report.pdf",
    },
    {
        "bank": "KBC Group",
        "year": 2025,
        "doc_type": "Risk_Pillar3_Report",
        "url": "https://www.kbc.com/content/dam/kbccom/doc/investor-relations/Results/jvs-2025/risk-report-2025.pdf",
        "filename": "KBC_Group_2025_Risk_Pillar3_Report.pdf",
    },
    {
        "bank": "KBC Group",
        "year": 2025,
        "doc_type": "Sustainability_NonFinancial",
        "url": "https://www.kbc.com/content/dam/kbccom/doc/investor-relations/Results/jvs-2025/csr-sr-2025.pdf",
        "filename": "KBC_Group_2025_Sustainability_NonFinancial.pdf",
    },

    # ========================================================
    # ERSTE GROUP
    # ========================================================

    {
        "bank": "Erste Group",
        "year": 2023,
        "doc_type": "Annual_Governance_Report",
        "url": "https://www.erstegroup.com/en/investors/annualreport2023/downloads",
        "filename": "Erste_Group_2023_Annual_Report.pdf",
    },
    {
        "bank": "Erste Group",
        "year": 2024,
        "doc_type": "Annual_Governance_Report",
        "url": "https://www.erstegroup.com/en/investors/annualreport2024/downloads",
        "filename": "Erste_Group_2024_Annual_Report.pdf",
    },
    {
        "bank": "Erste Group",
        "year": 2025,
        "doc_type": "Annual_Governance_Report",
        "url": "https://www.erstegroup.com/en/investors/annualreport2025/downloads",
        "filename": "Erste_Group_2025_Annual_Report.pdf",
    },

    # ========================================================
    # NORDEA
    # ========================================================

    {
        "bank": "Nordea",
        "year": 2023,
        "doc_type": "Annual_Governance_Report",
        "url": "https://www.nordea.com/en/doc/annual-report-nordea-bank-abp-2023.pdf",
        "filename": "Nordea_2023_Annual_Report.pdf",
    },
    {
        "bank": "Nordea",
        "year": 2023,
        "doc_type": "Risk_Pillar3_Report",
        "url": "https://www.nordea.com/en/doc/nordea-capital-and-risk-management-report-2023.pdf",
        "filename": "Nordea_2023_Risk_Pillar3_Report.pdf",
    },
    {
        "bank": "Nordea",
        "year": 2024,
        "doc_type": "Annual_Governance_Report",
        "url": "https://www.nordea.com/en/doc/annual-report-nordea-bank-abp-2024-0.pdf",
        "filename": "Nordea_2024_Annual_Report.pdf",
    },
    {
        "bank": "Nordea",
        "year": 2024,
        "doc_type": "Risk_Pillar3_Report",
        "url": "https://www.nordea.com/en/doc/nordea-group-capital-and-risk-management-report-2024.pdf",
        "filename": "Nordea_2024_Risk_Pillar3_Report.pdf",
    },
    {
        "bank": "Nordea",
        "year": 2025,
        "doc_type": "Annual_Governance_Report",
        "url": "https://www.nordea.com/en/doc/nordea-annual-report-2025.pdf",
        "filename": "Nordea_2025_Annual_Report.pdf",
    },
    {
        "bank": "Nordea",
        "year": 2025,
        "doc_type": "Risk_Pillar3_Report",
        "url": "https://www.nordea.com/en/doc/nordea-group-capital-and-risk-management-report-2025.pdf",
        "filename": "Nordea_2025_Risk_Pillar3_Report.pdf",
    },

    # ========================================================
    # SEB
    # ========================================================

    {
        "bank": "SEB",
        "year": 2023,
        "doc_type": "Annual_Governance_Report",
        "url": "https://webapp.sebgroup.com/mb/mblib.nsf/alldocsbyunid/A1CE72241F6CDEC7C1258AD0003E9FE2/%24FILE/SEB_AR23_Utskrift_ENG.pdf",
        "filename": "SEB_2023_Annual_Report.pdf",
    },
    {
        "bank": "SEB",
        "year": 2023,
        "doc_type": "Risk_Pillar3_Report",
        "url": "https://webapp.sebgroup.com/mb/mblib.nsf/alldocsbyunid/E9C5CC4859BBEDEBC1258AD0003A8B47/%24FILE/cap_adequacy_seb_pillar3_2023.pdf",
        "filename": "SEB_2023_Risk_Pillar3_Report.pdf",
    },
    {
        "bank": "SEB",
        "year": 2024,
        "doc_type": "Annual_Governance_Report",
        "url": "https://webapp.sebgroup.com/mb/mblib.nsf/alldocsbyunid/0C76B7571DFB23F5C1258C4900320544/%24FILE/SEB_Annual_Report_2024_ENG.pdf",
        "filename": "SEB_2024_Annual_Report.pdf",
    },
    {
        "bank": "SEB",
        "year": 2024,
        "doc_type": "Risk_Pillar3_Report",
        "url": "https://webapp.sebgroup.com/mb/mblib.nsf/alldocsbyunid/B45D3671B8E00C66C1258C490040ABB1/%24FILE/cap_adequacy_seb_pillar3_2024.pdf",
        "filename": "SEB_2024_Risk_Pillar3_Report.pdf",
    },
    {
        "bank": "SEB",
        "year": 2025,
        "doc_type": "Annual_Governance_Report",
        "url": "https://webapp.sebgroup.com/mb/mblib.nsf/alldocsbyunid/1C740093062958DDC1258DAE003DFAF7/%24FILE/SEB_Annual_Report_2025_ENG.pdf",
        "filename": "SEB_2025_Annual_Report.pdf",
    },
    {
        "bank": "SEB",
        "year": 2025,
        "doc_type": "Risk_Pillar3_Report",
        "url": "https://webapp.sebgroup.com/mb/mblib.nsf/alldocsbyunid/823997216F4EE08EC1258DBD002B9B86/%24FILE/Pillar_3_tables_2025_Q4.pdf",
        "filename": "SEB_2025_Risk_Pillar3_Report.pdf",
    },

    # ========================================================
    # DANSKE BANK
    # ========================================================

    {
        "bank": "Danske Bank",
        "year": 2023,
        "doc_type": "Annual_Governance_Report",
        "url": "https://danskebank.com/-/media/danske-bank-com/file-cloud/2024/2/danske-bank---annual-report-2023.pdf",
        "filename": "Danske_Bank_2023_Annual_Report.pdf",
    },
    {
        "bank": "Danske Bank",
        "year": 2023,
        "doc_type": "Risk_Pillar3_Report",
        "url": "https://danskebank.com/-/media/danske-bank-com/file-cloud/2024/2/risk-management-2023.pdf?rev=7a329629a3474106ae563f626ea17120",
        "filename": "Danske_Bank_2023_Risk_Pillar3_Report.pdf",
    },
    {
        "bank": "Danske Bank",
        "year": 2024,
        "doc_type": "Annual_Governance_Report",
        "url": "https://danskebank.com/-/media/danske-bank-com/file-cloud/2025/2/danske-bank---annual-report-2024.pdf?hash=8BE0BD3769A129A2FB5178760620A691&rev=dc46e3e0262549d1a68df588c735530d",
        "filename": "Danske_Bank_2024_Annual_Report.pdf",
    },
    {
        "bank": "Danske Bank",
        "year": 2024,
        "doc_type": "Risk_Pillar3_Report",
        "url": "https://danskebank.com/-/media/danske-bank-com/file-cloud/2025/2/risk-management-2024.pdf?rev=fb248f4674324e55b87df7aa41f09ee5&sc_lang=da",
        "filename": "Danske_Bank_2024_Risk_Pillar3_Report.pdf",
    },
    {
        "bank": "Danske Bank",
        "year": 2025,
        "doc_type": "Annual_Governance_Report",
        "url": "https://danskebank.com/-/media/danske-bank-com/file-cloud/2026/2/annual-report-2025.pdf?rev=16af459cfa094b8ab365a911a324f7f2",
        "filename": "Danske_Bank_2025_Annual_Report.pdf",
    },
    {
        "bank": "Danske Bank",
        "year": 2025,
        "doc_type": "Risk_Pillar3_Report",
        "url": "https://danskebank.com/-/media/danske-bank-com/file-cloud/2026/2/risk-management-2025.pdf?rev=d803f349b39f43f58c7b3d4aef1455a3",
        "filename": "Danske_Bank_2025_Risk_Pillar3_Report.pdf",
    },

    # ========================================================
    # PKO BANK POLSKI
    # ========================================================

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

    # BNP Paribas: sustainability is inside URD / annual report
    {
        "bank": "BNP Paribas",
        "year": 2023,
        "doc_type": "Sustainability_NonFinancial",
        "source_file": "BNP_Paribas_2023_Annual_Report.pdf",
        "source_note": "Sustainability / CSR information integrated in URD / Annual Financial Report 2023",
    },
    {
        "bank": "BNP Paribas",
        "year": 2024,
        "doc_type": "Sustainability_NonFinancial",
        "source_file": "BNP_Paribas_2024_Annual_Report.pdf",
        "source_note": "CSR / sustainability information integrated in URD / Annual Financial Report 2024",
    },
    {
        "bank": "BNP Paribas",
        "year": 2025,
        "doc_type": "Sustainability_NonFinancial",
        "source_file": "BNP_Paribas_2025_Annual_Report.pdf",
        "source_note": "Sustainability information integrated in URD / Annual Financial Report 2025",
    },

    # Deutsche Bank: 2024/2025 sustainability inside annual report
    {
        "bank": "Deutsche Bank",
        "year": 2024,
        "doc_type": "Sustainability_NonFinancial",
        "source_file": "Deutsche_Bank_2024_Annual_Report.pdf",
        "source_note": "Sustainability Statement integrated in Annual Report 2024",
    },
    {
        "bank": "Deutsche Bank",
        "year": 2025,
        "doc_type": "Sustainability_NonFinancial",
        "source_file": "Deutsche_Bank_2025_Annual_Report.pdf",
        "source_note": "Sustainability Statement integrated in Annual Report 2025",
    },

    # Santander
    {
        "bank": "Santander",
        "year": 2023,
        "doc_type": "Sustainability_NonFinancial",
        "source_file": "Santander_2023_Annual_Report.pdf",
        "source_note": "Sustainability / Responsible Banking information integrated in Annual Report 2023",
    },
    {
        "bank": "Santander",
        "year": 2024,
        "doc_type": "Sustainability_NonFinancial",
        "source_file": "Santander_2024_Annual_Report.pdf",
        "source_note": "Sustainability / Responsible Banking information integrated in Annual Report 2024",
    },
    {
        "bank": "Santander",
        "year": 2025,
        "doc_type": "Sustainability_NonFinancial",
        "source_file": "Santander_2025_Annual_Report.pdf",
        "source_note": "Sustainability / Responsible Banking information integrated in Annual Report 2025",
    },

    # Intesa Sanpaolo
    {
        "bank": "Intesa Sanpaolo",
        "year": 2024,
        "doc_type": "Sustainability_NonFinancial",
        "source_file": "Intesa_Sanpaolo_2024_Annual_Report.pdf",
        "source_note": "Consolidated Sustainability Statement integrated in Annual Report 2024",
    },
    {
        "bank": "Intesa Sanpaolo",
        "year": 2025,
        "doc_type": "Sustainability_NonFinancial",
        "source_file": "Intesa_Sanpaolo_2025_Annual_Report.pdf",
        "source_note": "Consolidated Sustainability Statement integrated in Annual Report 2025",
    },

    # UniCredit
    {
        "bank": "UniCredit",
        "year": 2024,
        "doc_type": "Sustainability_NonFinancial",
        "source_file": "UniCredit_2024_Annual_Report.pdf",
        "source_note": "Sustainability Statement integrated in Annual Report 2024",
    },
    {
        "bank": "UniCredit",
        "year": 2025,
        "doc_type": "Sustainability_NonFinancial",
        "source_file": "UniCredit_2025_Annual_Report.pdf",
        "source_note": "Sustainability Statement integrated in Annual Report 2025",
    },

    # ING Group
    {
        "bank": "ING Group",
        "year": 2023,
        "doc_type": "Sustainability_NonFinancial",
        "source_file": "ING_2023_Annual_Report.pdf",
        "source_note": "Sustainability information integrated in Annual Report 2023",
    },
    {
        "bank": "ING Group",
        "year": 2024,
        "doc_type": "Sustainability_NonFinancial",
        "source_file": "ING_2024_Annual_Report.pdf",
        "source_note": "Sustainability Statement integrated in Annual Report 2024",
    },
    {
        "bank": "ING Group",
        "year": 2025,
        "doc_type": "Sustainability_NonFinancial",
        "source_file": "ING_2025_Annual_Report.pdf",
        "source_note": "Sustainability Statement integrated in Annual Report 2025",
    },

    # Nordea
    {
        "bank": "Nordea",
        "year": 2023,
        "doc_type": "Sustainability_NonFinancial",
        "source_file": "Nordea_2023_Annual_Report.pdf",
        "source_note": "Sustainability / non-financial information integrated in Annual Report 2023",
    },
    {
        "bank": "Nordea",
        "year": 2024,
        "doc_type": "Sustainability_NonFinancial",
        "source_file": "Nordea_2024_Annual_Report.pdf",
        "source_note": "Sustainability Statement integrated in Annual Report 2024",
    },
    {
        "bank": "Nordea",
        "year": 2025,
        "doc_type": "Sustainability_NonFinancial",
        "source_file": "Nordea_2025_Annual_Report.pdf",
        "source_note": "Sustainability Statement integrated in Annual Report 2025",
    },

    # SEB
    {
        "bank": "SEB",
        "year": 2023,
        "doc_type": "Sustainability_NonFinancial",
        "source_file": "SEB_2023_Annual_Report.pdf",
        "source_note": "Sustainability / non-financial information integrated in Annual and Sustainability Report 2023",
    },
    {
        "bank": "SEB",
        "year": 2024,
        "doc_type": "Sustainability_NonFinancial",
        "source_file": "SEB_2024_Annual_Report.pdf",
        "source_note": "Sustainability Statement integrated in Annual Report 2024",
    },
    {
        "bank": "SEB",
        "year": 2025,
        "doc_type": "Sustainability_NonFinancial",
        "source_file": "SEB_2025_Annual_Report.pdf",
        "source_note": "Sustainability Statement integrated in Annual Report 2025",
    },

    # Danske Bank
    {
        "bank": "Danske Bank",
        "year": 2023,
        "doc_type": "Sustainability_NonFinancial",
        "source_file": "Danske_Bank_2023_Annual_Report.pdf",
        "source_note": "Sustainability / non-financial information integrated in Annual Report 2023",
    },
    {
        "bank": "Danske Bank",
        "year": 2024,
        "doc_type": "Sustainability_NonFinancial",
        "source_file": "Danske_Bank_2024_Annual_Report.pdf",
        "source_note": "Statutory Sustainability Statement integrated in Annual Report 2024",
    },
    {
        "bank": "Danske Bank",
        "year": 2025,
        "doc_type": "Sustainability_NonFinancial",
        "source_file": "Danske_Bank_2025_Annual_Report.pdf",
        "source_note": "Statutory Sustainability Statement integrated in Annual Report 2025",
    },

    # PKO Bank Polski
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

        print(f"Failed: {bank} | {year} | {doc_type}")
        print(f"Error: {error}")


def log_integrated_sustainability_source(source: dict):
    """
    Log sustainability/non-financial source as integrated inside another report.
    No separate PDF is downloaded.
    """
    bank = source["bank"]
    year = source["year"]
    doc_type = source["doc_type"]
    source_file = source["source_file"]
    source_note = source["source_note"]

    source_path = BASE_DIR / bank / str(year) / source_file

    print(f"\nLogging integrated source: {bank} | {year} | {doc_type}")

    if not source_path.exists():
        log_failure(
            bank, year, doc_type, source_note,
            f"Source file not found: {source_path}"
        )
        print(f"Could not log integrated sustainability source. Missing file: {source_path}")
        return

    source_hash = file_hash(source_path)

    log_success(
        bank, year, doc_type, source_note,
        str(source_path), source_hash,
        "integrated_in_existing_report"
    )

    print(f"Logged sustainability source as integrated in: {source_path}")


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

    print("\nFinished all bank downloads.")
    print(f"Success log: {SUCCESS_LOG}")
    print(f"Failure log: {FAILED_LOG}")


if __name__ == "__main__":
    main()