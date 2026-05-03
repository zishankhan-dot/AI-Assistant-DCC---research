import json
import re
from typing import List, Dict
import os

def q_and_a_extraction(pdf_file_path):
    with open(f"./parsed_element/{pdf_file_path.split('/')[-1].replace('.pdf', '')}.json", "r", encoding="utf-8") as f:
        parsed_elements = json.load(f)

    qa_pairs = []  # list to hold question-answer pairs
    current_pair = None
    process = "Searching for Question"  # initial state
    regex_question = re.compile(r"Q\.(\d+)\s+COUNCILLOR\s+(.*)", re.IGNORECASE)

    for element in parsed_elements:
        text = element['text'].strip()
        page = element['page_number']

        # --- Searching for Question ---
        if process == "Searching for Question":
            match = regex_question.match(text)
            if match:
                question_number = match.group(1)
                councillor_name = match.group(2)
                current_pair = {
                    "question_number": question_number,
                    "councillor_name": councillor_name,
                    "question_text": "",
                    "answer_text": "",
                    "page_number": set([page])  # start as a set for unique pages
                }
                process = "Collecting Question"
                continue

        # --- Collecting Question ---
        if process == "Collecting Question":
            if text.upper() == "CHIEF EXECUTIVE’S REPLY:":
                process = "Collecting Answer"
                continue
            else:
                current_pair["question_text"] += text + " "
                current_pair["page_number"].add(page)
                continue

        # --- Collecting Answer ---
        if process == "Collecting Answer":
            next_match = regex_question.match(text)
            if next_match:
                # Save current pair
                current_pair["question_text"] = current_pair["question_text"].strip()
                current_pair["answer_text"] = current_pair["answer_text"].strip()
                current_pair["page_number"] = sorted(list(current_pair["page_number"]))
                qa_pairs.append(current_pair)

                # Start new pair
                question_number = next_match.group(1)
                councillor_name = next_match.group(2)
                current_pair = {
                    "question_number": question_number,
                    "councillor_name": councillor_name,
                    "question_text": "",
                    "answer_text": "",
                    "page_number": set([page])
                }
                process = "Collecting Question"
                continue
            else:
                current_pair["answer_text"] += text + " "
                current_pair["page_number"].add(page)
                continue

    # --- Save the last pair ---
    if current_pair is not None:
        current_pair["question_text"] = current_pair["question_text"].strip()
        current_pair["answer_text"] = current_pair["answer_text"].strip()
        current_pair["page_number"] = sorted(list(current_pair["page_number"]))
        qa_pairs.append(current_pair)


    # Save to JSON   
    os.makedirs("./q&a", exist_ok=True)   
    filename = pdf_file_path.split('/')[-1]
    month_year = '_'.join(filename.split('_')[4:6]).replace('.pdf', '')
    with open(f"./q&a/q&a_{month_year}.json", "w", encoding="utf-8") as f:
        json.dump(qa_pairs, f, indent=2, ensure_ascii=False)

    return qa_pairs; 