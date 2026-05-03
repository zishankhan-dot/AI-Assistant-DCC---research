import json
import os
import re
import shutil

# Function to split text into parts conserving meaning
def split_text_into_parts(text, max_words=200):
    sentences = re.split(r'(?<=[.!?])\s+', text.strip())
    parts = []
    current_part = []
    current_word_count = 0
    for sentence in sentences:
        words = sentence.split()
        if current_word_count + len(words) > max_words and current_part:
            parts.append(' '.join(current_part))
            current_part = [sentence]
            current_word_count = len(words)
        else:
            current_part.append(sentence)
            current_word_count += len(words)
    if current_part:
        parts.append(' '.join(current_part))
    return parts

# Function to create a Q&A chunk dict
def create_qa_chunk_dict(item, text_part):
    return {
        "question_number": item.get('question_number', 'N/A'),
        "councillor_name": item.get('councillor_name', 'N/A'),
        "question_text": item.get('question_text', ''),
        "answer_text": item.get('answer_text', ''),
        "page_number": item.get('page_number', []),
        "text_part": text_part
    }

# Directory containing Q&A files
qa_dir = r"c:\Users\Dell\Desktop\DublinCityCouncil\q&a"

# Output directory for chunks
output_dir = r"c:\Users\Dell\Desktop\DublinCityCouncil\chunks"
os.makedirs(output_dir, exist_ok=True)

chunk_counter = 0  # Global counter for chunk files

# Process each Q&A file
for filename in os.listdir(qa_dir):
    if filename.startswith("q&a_") and filename.endswith(".json"):
        month = filename.replace("q&a_", "").replace(".json", "")
        qa_file_path = os.path.join(qa_dir, filename)
        
        # Load Q&A data
        with open(qa_file_path, 'r', encoding='utf-8') as f:
            qa_data = json.load(f)
        
        # Create subfolder for the month
        month_dir = os.path.join(output_dir, month)
        if os.path.exists(month_dir):
            shutil.rmtree(month_dir)
        os.makedirs(month_dir, exist_ok=True)
        
        jsonl_file = os.path.join(month_dir, "chunks.jsonl")
        
        # Process each Q&A item
        for item in qa_data:
            question = item.get('question_text', '').strip()
            answer = item.get('answer_text', '').strip()
            if not question or not answer:
                continue
            full_text = question + " " + answer
            word_count = len(full_text.split())
            
            if word_count <= 300:
                # Single chunk
                chunk_dict = create_qa_chunk_dict(item, full_text)
                with open(jsonl_file, 'a', encoding='utf-8') as f:
                    f.write(json.dumps(chunk_dict) + '\n')
            else:
                # Split into parts
                parts = split_text_into_parts(full_text)
                for part in parts:
                    chunk_dict = create_qa_chunk_dict(item, part)
                    with open(jsonl_file, 'a', encoding='utf-8') as f:
                        f.write(json.dumps(chunk_dict) + '\n')
