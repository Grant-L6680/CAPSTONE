import json
import os







# USE_INTERPRETATION = True
# USE_SYNONYMS = False
# USE_FEATURES = False
# USE_OBJECTS = False
# USE_TYPE = True
# USE_ASPECT = False
# USE_TENSE = False



USE_INTERPRETATION = True
USE_SYNONYMS = True
USE_FEATURES = True
USE_OBJECTS = True
USE_TYPE = True
USE_ASPECT = True
USE_TENSE = True



def load_expansions():
    files = {
        "phrases": "phrases.json",
        "adjectives": "adjectives.json",
        "connectives": "connectives.json",
        "interjections": "interjections.json",
        "modals_aux": "modals_aux.json",
        "nouns": "nouns.json",
        "prepositions": "prepositions.json",
        "pronouns": "pronouns.json",
        "quantifier": "quantifier.json",
        "verbs": "verbs.json",
        "multiple": "multiple.json",
        "all": "all.json",
        "all2": "all2.json"
    }

    expansions = {}


    for category, file in files.items():
        if not os.path.exists(file):
            expansions[category] = {}
            continue

        with open(file, "r", encoding="utf-8") as f:
            raw_data = json.load(f)

        normalized_data = {}

        for word, value in raw_data.items():
            if isinstance(value, list):
                normalized_data[word] = {"interpretations": value}

            elif isinstance(value, dict):
                if "interpretations" in value:
                    normalized_data[word] = value
                else:
                    normalized_data[word] = {"interpretations": [value]}
            else:
                continue

        expansions[category] = normalized_data

    return expansions




EXPANSIONS = load_expansions()

def format_expansion(word, data):
    """
    Accepts a dict with an 'interpretations' key (list of dicts)
    and formats all expansions into a single string.
    """
    interpretations = data.get("interpretations", [])
    fields_list = []

    for interp in interpretations:
        fields = []


        selected_keys = []

        if USE_INTERPRETATION:
            selected_keys.append("interpretation")

        if USE_TYPE:
            selected_keys.append("type")

        if USE_ASPECT:
            selected_keys.append("aspect")

        if USE_TENSE:
            selected_keys.append("tense_forms")

        if USE_SYNONYMS:
            selected_keys.append("synonyms")

        if USE_FEATURES:
            selected_keys.append("features")

        if USE_OBJECTS:
            selected_keys.append("objects")


        for key in selected_keys:

            if key in interp:
                value = interp[key]

                if isinstance(value, dict):
                    true_features = [k for k, v in value.items() if v]
                    if true_features:
                        fields.append(", ".join(true_features))

                elif isinstance(value, list):
                    cleaned = []
                    for item in value:
                        if isinstance(item, str):
                            cleaned.append(item)
                        elif isinstance(item, dict):
                            cleaned.append(", ".join([str(v) for v in item.values()]))
                    if cleaned:
                        fields.append(", ".join(cleaned))

                elif value:  
                    fields.append(str(value))





        if fields:
            fields_list.append("; ".join(fields))

    return "; ".join(fields_list) if fields_list else ""

def enrich_text_flat(user_input: str) -> str:
    text = user_input.lower()
    words = text.split()

    enriched_parts = []
    used_indices = set()

    phrase_dict = EXPANSIONS.get("phrases", {})

    for phrase, data in phrase_dict.items():
        if phrase in text:
            phrase_words = phrase.split()
            for i in range(len(words) - len(phrase_words) + 1):
                if words[i:i+len(phrase_words)] == phrase_words:
                    used_indices.update(range(i, i+len(phrase_words)))
            formatted = format_expansion(phrase, data)
            enriched_parts.append(f"{phrase}: {formatted}" if formatted else f"{phrase}:")

    for i, word in enumerate(words):
        if i in used_indices:
            continue

        expansion = ""
        for category, data_dict in EXPANSIONS.items():
            if category == "phrases":
                continue

            if word in data_dict:
                raw_data = data_dict[word]

                if isinstance(raw_data, dict):
                    expansion = format_expansion(word, raw_data)

                break

        enriched_parts.append(f"{word}: {expansion}" if expansion else f"{word}:")
    return f"{user_input}\n\nBreakdown of context:\n" + "\n".join(enriched_parts)