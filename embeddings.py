#dependecies 
import glob
from sentence_transformers import SentenceTransformer
import faiss
import numpy as np  
import json
path="./chunks/**/*.jsonl"
files=glob.glob(path,recursive=True); 
print (f"found {len(files)} files")
#retrieve all the chunks from the jsonl files 

all_chunks=[]
metadeta_list=[]
for file in files:
    print(f"processing file {file}")
    with open (file,'r',encoding='utf-8') as f:
        for line in f:
            chunk=json.loads(line)
            all_chunks.append(chunk)
print (f"found {len(all_chunks)} chunks")
# print (all_chunks[0])
text_chunks=[chunk['text_part'] for chunk in all_chunks]; 
metadeta_list=[{'question_number':chunk['question_number'],'councillor_name':chunk['councillor_name'],'page_number':chunk['page_number'],'question_text':chunk['question_text'],'answer_text':chunk['answer_text']} for chunk in all_chunks]; 

#checking if both text_chunks and metadeta_list have same length
print (f"length of text_chunks: {len(text_chunks)}")
print (f"length of metadeta_list: {len(metadeta_list)}"); 
#print (text_chunks[0]); 
print (f"total text chunks {len(text_chunks)}")

#adding passage to text_chunks
text_chunks_passage=[f"passage: {text}" for text in text_chunks]; 
#print (text_chunks_passage[0]); 
#load E5 model 
model =SentenceTransformer("intfloat/e5-large-v2"); 

##generating embeddings for all text_chunks_passage
print ("generating embeddings...")
embeddings = model.encode(text_chunks_passage, batch_size=64, show_progress_bar=True,normalize_embeddings=True); 
print (f"embeddings shape: {embeddings.shape}"); 

#build faiss index 
dimension=embeddings.shape[1]; 
index=faiss.IndexFlatIP(dimension); 
index.add(embeddings); 
print (f"faiss index has {index.ntotal} vectors"); 

#save the faiss index and metadata_list
faiss.write_index(index,"faiss_index.index");   
with open("metadata_list.json",'w',encoding='utf-8') as f:
    json.dump(metadeta_list,f,ensure_ascii=False); 


