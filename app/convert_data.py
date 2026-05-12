import json
import uuid

# Load your Alpaca dataset
with open('datasets/alpaca_data.json', 'r', encoding='utf-8') as f:
    alpaca_data = json.load(f)

squad_structure = {"version": "v2.0", "data": []}

# Translate Alpaca -> SQuAD
for item in alpaca_data:
    context = item.get("input", "")
    question = item.get("instruction", "")
    answer = item.get("output", "")
    
    # If there's no input context, use the instruction as context to avoid empty context errors
    if not context:
        context = question

    squad_item = {
        "title": "Alpaca_Converted",
        "paragraphs": [
            {
                "context": context,
                "qas": [
                    {
                        "question": question,
                        "id": str(uuid.uuid4()),
                        "answers": [{"text": answer, "answer_start": 0}],
                        "is_impossible": False
                    }
                ]
            }
        ]
    }
    squad_structure["data"].append(squad_item)

# Save the perfectly formatted clone
with open('datasets/alpaca_squad_format.json', 'w', encoding='utf-8') as f:
    json.dump(squad_structure, f, indent=4)

print("Translation complete. Saved to datasets/alpaca_squad_format.json")
