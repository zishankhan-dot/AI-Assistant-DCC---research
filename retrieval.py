import json
from sentence_transformers import SentenceTransformer
import faiss 

#load the E5 model 
model =SentenceTransformer("intfloat/e5-large-v2"); 
# load the faiss index 
index=faiss.read_index('faiss_index.index'); 
print (f"faiss index has {index.ntotal} vectors"); 
# load the metadata list
with open ('metadata_list.json','r',encoding='utf-8') as f:
    metadata_list=json.load(f); 
print (f"loaded metadata list with {len(metadata_list)} items"); 

#function to perform retrieval for top k similar passages 
def retrieve_similar_passages(query,k):
    querry_embedding=model.encode([f"query: {query}"],normalize_embeddings=True); 
    Score,indices=index.search(querry_embedding,k); 
    results=[]; 
    for i in range(k):
        idx=indices[0][i]; 
        d=Score[0][i]; 
        metadata_list_item=metadata_list[idx]; 
        result={'score':float(d),
                'question_number':metadata_list_item['question_number'],
                'councillor_name':metadata_list_item['councillor_name'],
                'page_number':metadata_list_item['page_number'],
                'question_text':metadata_list_item['question_text'],
                'answer_text':metadata_list_item['answer_text']
                }; 
        results.append(result); 
    return results; 
#example usage
if __name__=="__main__":
    query="what is city council doing to imporve relation with liverpool and manchester?"
    k=2
    results=retrieve_similar_passages(query,k)
    for i,result in enumerate(results):
        print (f"Rank {i+1}:")
        print (f"Score: {result['score']}")
        print (f"Question Number: {result['question_number']}")
        print (f"Councillor Name: {result['councillor_name']}")
        print (f"Page Number: {result['page_number']}")
        print (f"Question Text: {result['question_text']}")
        print (f"Answer Text: {result['answer_text']}")
        print ("-----------------------------------")
        
