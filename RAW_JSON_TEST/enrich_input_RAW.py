import json
import os
from sympy import re
import re

find = os.path.dirname(__file__)

FILES = {
    
        "phrases": os.path.join(find, "..", "JSON", "phrases.json"),
        "adjectives": os.path.join(find, "..", "JSON", "adjectives.json"),
        "connectives": os.path.join(find, "..", "JSON", "connectives.json"),
        "interjections": os.path.join(find, "..", "JSON", "interjections.json"),
        "modals_aux": os.path.join(find, "..", "JSON", "modals_aux.json"),
        "nouns": os.path.join(find, "..", "JSON", "nouns.json"),
        "prepositions": os.path.join(find, "..", "JSON", "prepositions.json"),
        "pronouns": os.path.join(find, "..", "JSON", "pronouns.json"),
        "quantifier": os.path.join(find, "..", "JSON", "quantifier.json"),
        "verbs": os.path.join(find, "..", "JSON", "verbs.json"),
        "multiple": os.path.join(find, "..", "JSON", "multiple.json"),
        "all": os.path.join(find, "..", "JSON", "all.json"),
        "all2": os.path.join(find, "..", "JSON", "all2.json")
    }



def load_jsons():
    data = {}

    for category, path in FILES.items():
        if not os.path.exists(path):
            continue

        with open(path, "r", encoding="utf-8") as f:
            try:
                data[category] = json.load(f)
            except json.JSONDecodeError:
                continue

    return data


DATA = load_jsons()

def enrich_text(user_input: str) -> str:
    text = user_input.lower()
    words = text.split()

    enriched_parts = []
    used_indices = set()

    seen_words = set()

    phrase_dict = DATA.get("phrases", {})

    # phrase pass
    for phrase, value in phrase_dict.items():
        if phrase in text:
            phrase_words = phrase.split()

            for i in range(len(words) - len(phrase_words) + 1):
                if words[i:i+len(phrase_words)] == phrase_words:
                    used_indices.update(range(i, i+len(phrase_words)))

            enriched_parts.append(f"{phrase}: {json.dumps(value, ensure_ascii=False)}")

    # word pass
    for i, word in enumerate(words):

        if word in seen_words:
            continue
        seen_words.add(word)

        if i in used_indices:
            continue

        for category, json_data in DATA.items():
            if category == "phrases":
                continue

            if word in json_data:
                enriched_parts.append(
                    f"{word}: {json.dumps(json_data[word], ensure_ascii=False)}"
                )
                break
        else:
            enriched_parts.append(f"{word}:")

    output = f"{user_input}\n\nBreakdown of context:\n" + "\n".join(enriched_parts)
    
    return re.sub(r'[^a-z0-9\s\n:]', '', output.lower())