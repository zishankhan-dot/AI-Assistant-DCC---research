import unstructured, layoutparser,pytesseract;
from unstructured.partition.pdf import partition_pdf
from unstructured.staging.base import elements_to_json
import json

def parsing_DCC(file_path):
    elements = partition_pdf(
        filename=file_path,
        strategy="hi_res",
        extract_images_in_pdf=False
        )
    serializable_elements = []

    for el in elements:
        serializable_elements.append({
            "text": el.text,
            "category": el.category,
            "page_number": el.metadata.page_number if el.metadata else None
        })

    with open(f"./parsed_element/{file_path.split('/')[-1].replace('.pdf', '')}.json", "w", encoding="utf-8") as f:
        json.dump(serializable_elements, f, indent=2, ensure_ascii=False)
    return serializable_elements; 