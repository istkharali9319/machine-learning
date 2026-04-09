# """
# Robust PDF link and email extraction
# Handles:
# - merged words in PDF
# - clickable links
# - emails
# - duplicate removal
# - link in pdf empty if not present in text
# - Excel export
# """

# import re
# import io
# from pathlib import Path

# import pandas as pd
# from pypdf import PdfReader
# from openpyxl import load_workbook
# from openpyxl.styles import PatternFill


# # -------------------------------
# # Regex Patterns
# # -------------------------------

# URL_PATTERN = re.compile(
#     r"\b(?:https?://|www\.)[a-z0-9.-]+\.[a-z]{2,}(?:/[^\s]*)?",
#     re.IGNORECASE
# )

# EMAIL_PATTERN = re.compile(
#     r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"
# )


# # -------------------------------
# # Clean URL
# # -------------------------------

# def clean_url(url: str):

#     match = re.search(
#         r"(https?://|www\.)[A-Za-z0-9.-]+\.[A-Za-z]{2,}(?:/[^\s]*)?",
#         url,
#         re.IGNORECASE
#     )

#     if match:
#         cleaned = match.group(0)
#         cleaned = re.sub(r'\.([a-z]{2,})[A-Z]+', r'.\1', cleaned)
#         return cleaned

#     return url


# # -------------------------------
# # Normalize Link
# # -------------------------------

# def normalize_link(link: str):

#     link = link.strip()

#     if link.startswith("www."):
#         return "http://" + link.lower()

#     if link.startswith("http"):
#         return link.lower()

#     if "@" in link:
#         return "mailto:" + link.lower()

#     return link.lower()


# # -------------------------------
# # Normalize for Comparison
# # -------------------------------

# def normalize_for_compare(url: str):

#     if not url:
#         return ""

#     url = url.strip().lower()

#     url = url.replace("\n", "")
#     url = url.replace("\r", "")
#     url = url.replace("\t", "")

#     url = url.replace("http://", "")
#     url = url.replace("https://", "")
#     url = url.replace("mailto:", "")
#     url = url.replace("www.", "")

#     url = url.rstrip("/")

#     return url


# # -------------------------------
# # Extract Links
# # -------------------------------

# def extract_links_from_pdf(pdf_path: Path):

#     data = []
#     seen_links = set()

#     print("Opening PDF:", pdf_path)

#     reader = PdfReader(str(pdf_path))

#     for page_number, page in enumerate(reader.pages, start=1):

#         print("Processing page:", page_number)

#         try:
#             text = page.extract_text()
#         except Exception:
#             text = ""

#         if text:

#             text = re.sub(r'([a-z]{2,})([A-Z]{3,})', r'\1 \2', text)

#             urls = URL_PATTERN.findall(text)
#             emails = EMAIL_PATTERN.findall(text)

#             for link in urls + emails:

#                 link = clean_url(link)

#                 extracted = normalize_link(link)

#                 pdf_link = normalize_for_compare(link)
#                 ext_link = normalize_for_compare(extracted)

#                 is_matching = "Yes" if (
#                     pdf_link == ext_link
#                     or pdf_link in ext_link
#                     or ext_link in pdf_link
#                 ) else "No"

#                 key = (pdf_link, page_number)

#                 if key not in seen_links:

#                     seen_links.add(key)

#                     data.append({
#                         "link in pdf": link,
#                         "extracted link": extracted,
#                         "page number": page_number,
#                         "is_matching": is_matching
#                     })

#         # -------------------------------
#         # Annotation Links
#         # -------------------------------

#         try:

#             if "/Annots" in page:

#                 for annot in page["/Annots"]:

#                     obj = annot.get_object()

#                     if "/A" in obj and "/URI" in obj["/A"]:

#                         uri = obj["/A"]["/URI"]
#                         uri = clean_url(uri)   

#                         extracted = normalize_link(uri)

#                         pdf_link = normalize_for_compare(uri)
#                         ext_link = normalize_for_compare(extracted)
#                         print("Normalized annotation link:", ext_link,pdf_link)

#                         text_content = normalize_for_compare(text)

#                         if pdf_link in text_content:
#                             link_in_pdf = uri
#                         else:
#                             link_in_pdf = ""

#                         is_matching = "Yes" if (
#                             pdf_link == ext_link
#                             or pdf_link in ext_link
#                             or ext_link in pdf_link
#                         ) else "No"

#                         key = (pdf_link, page_number)

#                         if key not in seen_links:

#                             seen_links.add(key)

#                             data.append({
#                                 "link in pdf": uri,
#                                 "extracted link": extracted,
#                                 "page number": page_number,
#                                 "is_matching": is_matching
#                             })

#         except Exception:
#             pass

#     print("Total links extracted:", len(data))

#     return data


# # -------------------------------
# # Excel Builder
# # -------------------------------

# def build_excel_bytes(data):

#     if not data:
#         data = [{
#             "link in pdf": "",
#             "extracted link": "",
#             "page number": "",
#             "is_matching": ""
#         }]

#     df = pd.DataFrame(data)

#     buffer = io.BytesIO()

#     df.to_excel(buffer, index=False, engine="openpyxl")

#     buffer.seek(0)


#     wb = load_workbook(buffer)
#     ws = wb.active

#     green = PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")
#     red = PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")

#     headers = [cell.value for cell in ws[1]]
#     col = headers.index("is_matching") + 1

#     for row in ws.iter_rows(min_row=2):

#         cell = row[col - 1]

#         if cell.value == "Yes":
#             cell.fill = green

#         elif cell.value == "No":
#             cell.fill = red

#     output = io.BytesIO()

#     wb.save(output)

#     output.seek(0)

#     return output.getvalue()


# # -------------------------------
# # Run Script
# # -------------------------------

# if __name__ == "__main__":

#     pdf_path = Path("sample.pdf")

#     data = extract_links_from_pdf(pdf_path)

#     excel_bytes = build_excel_bytes(data)

#     with open("links_output.xlsx", "wb") as f:
#         f.write(excel_bytes)

#     print("Excel saved: links_output.xlsx")


"""
Robust PDF link and email extraction
Handles:
- merged words in PDF
- clickable links
- emails
- duplicate removal
- link in pdf empty if not present in text
- Excel export
"""

import re
import io
import csv
from pathlib import Path

import pandas as pd
from pypdf import PdfReader
from openpyxl import load_workbook
from openpyxl.styles import PatternFill


# -------------------------------
# Regex Patterns
# -------------------------------

URL_PATTERN = re.compile(
    r"\b(?:https?://|www\.)[a-z0-9.-]+\.[a-z]{2,}(?:/[^\s]*)?",
    re.IGNORECASE
)

EMAIL_PATTERN = re.compile(
    r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"
)


# -------------------------------
# Clean URL
# -------------------------------

def clean_url(url: str):

    match = re.search(
        r"(https?://|www\.)[A-Za-z0-9.-]+\.[A-Za-z]{2,}(?:/[^\s]*)?",
        url,
        re.IGNORECASE
    )

    if match:
        cleaned = match.group(0)
        cleaned = re.sub(r'\.([a-z]{2,})[A-Z]+', r'.\1', cleaned)
        return cleaned

    return url


# -------------------------------
# Normalize Link
# -------------------------------

def normalize_link(link: str):

    link = link.strip()

    if link.startswith("www."):
        return "http://" + link.lower()

    if link.startswith("http"):
        return link.lower()

    if "@" in link:
        return "mailto:" + link.lower()

    return link.lower()


# -------------------------------
# Normalize for Comparison
# -------------------------------

def normalize_for_compare(url: str):

    if not url:
        return ""

    url = url.strip().lower()

    url = url.replace("\n", "")
    url = url.replace("\r", "")
    url = url.replace("\t", "")

    url = url.replace("http://", "")
    url = url.replace("https://", "")
    url = url.replace("mailto:", "")
    url = url.replace("www.", "")

    url = url.rstrip("/")

    return url



def is_valid_url(url: str) -> bool:
    if not url:
        return False

    # invalid patterns like http:///example.com
    if re.search(r'https?:///+', url):
        return False

    # TLD must be exactly 2 or 3 characters (e.g. .com .org .io .uk .edu .gov)
    pattern = re.compile(
        r'^https?://[a-z0-9.-]+\.[a-z]{2,3}(?:[/?#].*)?$',
        re.IGNORECASE
    )

    return bool(pattern.match(url))

# -------------------------------
# Extract Links
# -------------------------------

def extract_links_from_pdf(pdf_path: Path):

    data = []
    seen_links = set()

    print("Opening PDF:", pdf_path)

    reader = PdfReader(str(pdf_path))

    for page_number, page in enumerate(reader.pages, start=1):

        print("Processing page:", page_number)

        try:
            text = page.extract_text()
        except Exception:
            text = ""

        if text:
            # Fix domain TLD merged with next word (uppercase or lowercase)
            text = re.sub(r'(\.(com|org|net|edu|gov|io|co|uk|us|ca|au))([A-Za-z])', r'\1 \3', text)
            # Existing merge fix for other camel-case merges
            text = re.sub(r'([a-z]{2,})([A-Z]{3,})', r'\1 \2', text)

            urls = URL_PATTERN.findall(text)
            emails = EMAIL_PATTERN.findall(text)

            for link in urls:

                link = clean_url(link)
                extracted = normalize_link(link)
                pdf_link = normalize_for_compare(link)
                key = (pdf_link, page_number)

                if key not in seen_links:
                    seen_links.add(key)
                    data.append({
                        "link in pdf": link,
                        "extracted link": extracted,
                        "page number": page_number,
                        "type": "url",
                        "valid": "Yes" if is_valid_url(extracted) else "No"
                    })

            for email in emails:
                extracted = normalize_link(email)
                pdf_link = normalize_for_compare(email)
                key = (pdf_link, page_number)

                if key not in seen_links:
                    seen_links.add(key)
                    data.append({
                        "link in pdf": email,
                        "extracted link": extracted,
                        "page number": page_number,
                        "type": "email",
                        "valid": "Yes"
                    })

        # -------------------------------
        # Annotation Links
        # -------------------------------

        try:

            if "/Annots" in page:

                for annot in page["/Annots"]:

                    obj = annot.get_object()

                    if "/A" in obj and "/URI" in obj["/A"]:

                        uri = obj["/A"]["/URI"]
                        is_email_uri = uri.lower().startswith("mailto:")
                        raw = uri[7:] if is_email_uri else clean_url(uri)

                        extracted = normalize_link(raw)
                        pdf_link = normalize_for_compare(raw)
                        text_content = normalize_for_compare(text)
                        link_in_pdf = raw if pdf_link in text_content else ""

                        key = (pdf_link, page_number)

                        if key not in seen_links:
                            seen_links.add(key)
                            data.append({
                                "link in pdf": link_in_pdf,
                                "extracted link": extracted,
                                "page number": page_number,
                                "type": "email" if is_email_uri else "url",
                                "valid": "Yes" if (is_email_uri or is_valid_url(extracted)) else "No"
                            })

        except Exception:
            pass

    print("Total links extracted:", len(data))

    return data


# -------------------------------
# Excel Builder
# -------------------------------

def build_excel_bytes(data):

    if not data:
        data = [{
            "link in pdf": "",
            "extracted link": "",
            "page number": "",
            "type": "",
            "valid": ""
        }]

    df = pd.DataFrame(data, columns=["link in pdf", "extracted link", "page number", "type", "valid"])

    buffer = io.BytesIO()

    df.to_excel(buffer, index=False, engine="openpyxl")

    buffer.seek(0)


    wb = load_workbook(buffer)
    ws = wb.active

    green = PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")
    red = PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")

    headers = [cell.value for cell in ws[1]]
    col = headers.index("valid") + 1

    for row in ws.iter_rows(min_row=2):

        cell = row[col - 1]

        if cell.value == "Yes":
            cell.fill = green

        elif cell.value == "No":
            cell.fill = red

    output = io.BytesIO()

    wb.save(output)

    output.seek(0)

    return output.getvalue()


def store_csv_file(data, output_path: Path):
    """Persist extracted link rows to CSV without affecting response behavior."""
    output_path.parent.mkdir(parents=True, exist_ok=True)

    rows = data if data else [{
        "link in pdf": "",
        "extracted link": "",
        "page number": "",
        "type": "",
        "valid": "",
    }]

    fieldnames = ["link in pdf", "extracted link", "page number", "type", "valid"]
    with output_path.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow({
                "link in pdf": row.get("link in pdf", ""),
                "extracted link": row.get("extracted link", ""),
                "page number": row.get("page number", ""),
                "type": row.get("type", ""),
                "valid": row.get("valid", ""),
            })


# -------------------------------
# Run Script
# -------------------------------

if __name__ == "__main__":

    pdf_path = Path("sample.pdf")

    data = extract_links_from_pdf(pdf_path)

    excel_bytes = build_excel_bytes(data)

    with open("links_output.xlsx", "wb") as f:
        f.write(excel_bytes)

    print("Excel saved: links_output.xlsx")