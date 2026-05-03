from sentence_transformers import SentenceTransformer
from transformers import AutoTokenizer, AutoModelForCausalLM
import torch
import faiss 
from retrieval import retrieve_similar_passages
from transformers import BitsAndBytesConfig


import sys

try:
    #load the E5 model 
    model =SentenceTransformer("intfloat/e5-large-v2",device='cpu'); 

    if len(sys.argv) > 1:
        query = sys.argv[1]
    else:
        print ("enter your query: "); 
        query=input(); 

    #embedding the query and retrieving similar passages
    retrieved_passages=retrieve_similar_passages(query,5); 

    #passing the retrieved passages to the Rag Model for generating answer 

    model_name="meta-llama/Llama-3.2-1B-Instruct";
    tokenizer=AutoTokenizer.from_pretrained(model_name); 

    device = "cuda" if torch.cuda.is_available() else "cpu"

    bnb_config = BitsAndBytesConfig(
       load_in_4bit=True,
        bnb_4bit_quant_type="nf4",
        bnb_4bit_use_double_quant=True,
        bnb_4bit_compute_dtype=torch.float16 
    )

    Rag_model = AutoModelForCausalLM.from_pretrained(
        model_name,
        quantization_config=bnb_config,
        device_map="auto",
        offload_folder="offload",
        low_cpu_mem_usage=True,    
        trust_remote_code=True      
    )

    tokenizer.pad_token = tokenizer.eos_token
    Rag_model.config.pad_token_id = tokenizer.eos_token_id
    Rag_model.eval();
    #prepare the input prompt for the Rag model
    context="";
    #loop through the retrieved passages and add them to the context 
    for i, passage in enumerate(retrieved_passages):
        context += f"### SOURCE {i+1} ###\n"
        context += f"question_number: {passage.get('question_number', 'N/A')}\n"
        context += f"councillor_name: {passage.get('councillor_name', 'N/A')}\n"
        context += f"page_number: {passage.get('page_number', 'N/A')}\n"
        context += f"question_text: {passage.get('question_text', 'N/A')}\n"
        context += f"answer_text: {passage.get('answer_text', 'N/A')}\n\n"
# print ("Context for RAG Model: ");
# print (context);
    # creating message prompt 
    system_content = (
        "You are a Dublin City Council researcher. Use ONLY the provided records to answer. "
        "Create a summary using all the sources provided. "
        "Output only the summary text, without any additional formatting or labels."
    )

    messages = [
        {"role": "system", "content": system_content},
        {"role": "user", "content": f"Query: {query}\n\nContext:\n{context}"}
    ] 

    #tokenize the message prompt 
    input = tokenizer.apply_chat_template(
        messages, 
        add_generation_prompt=True, 
        return_tensors="pt",
        return_dict=True
    ).to(Rag_model.device)

    #
    with torch.no_grad():
        output_ids = Rag_model.generate(
            **input,
            max_new_tokens=1024,
            do_sample=False,
            repetition_penalty=1.2,
            top_p=0.9,
            pad_token_id=tokenizer.eos_token_id,
        )

    response = tokenizer.decode(output_ids[0][input['input_ids'].shape[-1]:], skip_special_tokens=True)

    print ("SUMMARY:");
    print (response);
    print ("\nDETAILS:");
    for i, passage in enumerate(retrieved_passages):
        print(f"- [Source {i+1}]")
        print(f"  * Councillor: {passage.get('councillor_name', 'N/A')}")
        print(f"  * Page Number: {passage.get('page_number', 'N/A')}")
        print(f"  * Question Number: {passage.get('question_number', 'N/A')}")
        print(f"  * Question: {passage.get('question_text', 'N/A')}")
        print(f"  * Answer: {passage.get('answer_text', 'N/A')}")
        print()
except Exception as e:
    print(f"Error: {e}", file=sys.stderr)
    sys.exit(1)