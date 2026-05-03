import json
import os
import time
from retrieval import retrieve_similar_passages
from sentence_transformers import SentenceTransformer
from transformers import AutoTokenizer, AutoModelForCausalLM
import torch
from transformers import BitsAndBytesConfig
from bert_score import score
from rank_bm25 import BM25Okapi
import nltk
nltk.download('punkt')
from nltk.tokenize import word_tokenize
import sys

# Load models
model = SentenceTransformer("intfloat/e5-large-v2", device='cpu')

model_name = "meta-llama/Llama-3.2-1B-Instruct"
tokenizer = AutoTokenizer.from_pretrained(model_name)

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
Rag_model.eval()

# Load historical archives
qna_files = [f for f in os.listdir('q&a') if f.endswith('.json')]
historical_data = []
for file in qna_files:
    with open(os.path.join('q&a', file), 'r', encoding='utf-8') as f:
        data = json.load(f)
        historical_data.extend(data)

print(f"Loaded {len(historical_data)} historical Q&A pairs")

# Function to generate response
def generate_response(query):
    # Retrieve top 30 passages
    retrieved_passages = retrieve_similar_passages(query, 30)

    # Prepare documents for BM25
    documents = [passage.get('question_text', '') + ' ' + passage.get('answer_text', '') for passage in retrieved_passages]
    tokenized_docs = [word_tokenize(doc.lower()) for doc in documents]
    bm25 = BM25Okapi(tokenized_docs)

    # Tokenize query
    tokenized_query = word_tokenize(query.lower())

    # Get BM25 scores
    scores = bm25.get_scores(tokenized_query)

    # Get top 3 indices
    top_indices = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)[:3]
    top_passages = [retrieved_passages[i] for i in top_indices]

    context = ""
    for i, passage in enumerate(top_passages):
        context += f"### SOURCE {i+1} ###\n"
        context += f"question_number: {passage.get('question_number', 'N/A')}\n"
        context += f"councillor_name: {passage.get('councillor_name', 'N/A')}\n"
        context += f"page_number: {passage.get('page_number', 'N/A')}\n"
        context += f"question_text: {passage.get('question_text', 'N/A')}\n"
        context += f"answer_text: {passage.get('answer_text', 'N/A')}\n\n"

    system_content = (
        "You are a Dublin City Council researcher. Use ONLY the provided records to answer the query. "
        "Provide a direct, concise answer to the query based on the context. "
        "Use exact information from the sources. Do not add extra information. "
        "If the answer is in the context, quote it directly. "
        "Output only the answer text, without any additional formatting or labels."
    )

    messages = [
        {"role": "system", "content": system_content},
        {"role": "user", "content": f"Query: {query}\n\nContext:\n{context}"}
    ]

    input = tokenizer.apply_chat_template(
        messages,
        add_generation_prompt=True,
        return_tensors="pt",
        return_dict=True
    ).to(Rag_model.device)

    with torch.no_grad():
        output_ids = Rag_model.generate(
            **input,
            max_new_tokens=128,
            do_sample=False,
            temperature=0.0,
            repetition_penalty=1.2,
            top_p=0.9,
            pad_token_id=tokenizer.eos_token_id,
        )

    response = tokenizer.decode(output_ids[0][input['input_ids'].shape[-1]:], skip_special_tokens=True)
    return response.strip()

# Evaluation metrics
def evaluate_response(generated, expected):
    # Simple metrics: length, overlap, etc.
    gen_words = set(generated.lower().split())
    exp_words = set(expected.lower().split())
    overlap = len(gen_words & exp_words)
    precision = overlap / len(gen_words) if gen_words else 0
    recall = overlap / len(exp_words) if exp_words else 0
    f1 = 2 * precision * recall / (precision + recall) if (precision + recall) else 0

    # BERTScore
    P, R, F1 = score([generated], [expected], lang='en', model_type='bert-base-uncased')
    bert_precision = P.item()
    bert_recall = R.item()
    bert_f1 = F1.item()

    return {
        'precision': precision,
        'recall': recall,
        'f1': f1,
        'bert_precision': bert_precision,
        'bert_recall': bert_recall,
        'bert_f1': bert_f1,
        'length_generated': len(generated),
        'length_expected': len(expected)
    }

# Simulated real-time feedback
def simulate_realtime_feedback(num_queries=10):
    results = []
    total_time = 0

    for i in range(min(num_queries, len(historical_data))):
        item = historical_data[i]
        query = item['question_text']
        expected = item['answer_text']

        start_time = time.time()
        generated = generate_response(query)
        end_time = time.time()

        response_time = end_time - start_time
        total_time += response_time

        metrics = evaluate_response(generated, expected)

        results.append({
            'query': query,
            'generated': generated,
            'expected': expected,
            'response_time': response_time,
            'metrics': metrics
        })

        print(f"Query {i+1}: {query[:50]}...")
        print(f"Response time: {response_time:.2f}s")
        print(f"F1: {metrics['f1']:.2f}")
        print(f"BERT F1: {metrics['bert_f1']:.2f}")
        print("-" * 50)

    avg_time = total_time / len(results)
    avg_f1 = sum(r['metrics']['f1'] for r in results) / len(results)
    avg_bert_f1 = sum(r['metrics']['bert_f1'] for r in results) / len(results)

    print("Overall Performance:")
    print(f"Average Response Time: {avg_time:.2f}s")
    print(f"Average F1 Score: {avg_f1:.2f}")
    print(f"Average BERT F1 Score: {avg_bert_f1:.2f}")

    return results

if __name__ == "__main__":
    simulate_realtime_feedback()