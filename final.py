from preprocessingQA import q_and_a_extraction
from parsing import parsing_DCC
import json

pdf_file_path = "downloads/monthly_meetings/Dublin_City_Council_Meeting_May_2025.pdf"
parsing_DCC(pdf_file_path); 
q_and_a_extraction(pdf_file_path); 
