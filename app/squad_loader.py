#!/usr/bin/env python3
import json
import os

def load_squad_dataset(datasetName, split="validation", limit=100):
    """
    Rectified Loader: Ignores Hugging Face cache and reads the 
    local JSON file specified in config.yaml.
    """
    # datasetName here will be the 'datasetFileName' passed from main.py
    file_path = datasetName 
    
    if not os.path.exists(file_path):
        print(f"DEBUG: File not found at {file_path}. Checking relative path...")
        # Fallback in case main.py passes just the filename
        file_path = os.path.join("datasets", os.path.basename(datasetName))

    print(f"--- Loading local SQuAD data from: {file_path} ---")

    try:
        with open(file_path, 'r') as f:
            raw_data = json.load(f)
    except Exception as e:
        raise RuntimeError(f"Failed to read JSON file: {e}")

    data = []
    # SQuAD v2.0 hierarchy: data -> paragraphs -> qas
    for entry in raw_data.get('data', []):
        for paragraph in entry.get('paragraphs', []):
            context = paragraph.get('context', "")
            for qa in paragraph.get('qas', []):
                if len(data) >= limit:
                    return data
                
                # Skip unanswerable questions if any
                if qa.get('is_impossible', False):
                    continue

                question = qa.get('question', "")
                answers = qa.get('answers', [])
                # Get first answer as ground truth
                ground_truth = answers[0]['text'] if answers else ""
                
                prompt = f"""
                Answer the question using the provided context.
                Respond with ONLY the exact answer extracted from the context. Do not use full sentences.
                Context:
                    {context}
                Question:
                    {question}
                """

#                prompt = f"""
#                Answer the question using the provided context.
#                Context:
#                    {context}
#                Question:
#                    {question}
#                """

                data.append({
                    "question": question,
                    "context": context,
                    "prompt": prompt.strip(),
                    "ground_truth": ground_truth
                })
    
    print(f"--- Successfully loaded {len(data)} SQuAD samples ---")
    return data
#!/usr/bin/env python3
#from datasets import load_dataset

#def load_squad_dataset(datasetName, split="validation", limit=100):
#    dataset = load_dataset(datasetName, split=split)
#    data = []
#    for item in dataset.select(range(limit)):
#        question = item["question"]
#        context = item["context"]
#        answers = item["answers"]["text"]
#        ground_truth = answers[0] if answers else ""
#        prompt = f"""
#            Answer the question using the provided context.
#            Context:
#                {context}
#            Question:
#                {question}
#        """
#        data.append({
#            "question": question,
#            "context": context,
#            "prompt": prompt,
#            "ground_truth": ground_truth
#        })
#    return data
