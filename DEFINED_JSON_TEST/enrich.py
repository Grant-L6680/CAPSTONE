import json
import os





# key to be used in the format_expansion function to determine which fields to include in the output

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


# load expansions from json files, 
def load_expansions():
    find = os.path.dirname(__file__)
    files = {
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
        "multiple": os.path.join(find, "..", "JSON", "multiple.json")
        #"all": os.path.join(find, "..", "JSON", "all.json"),
        #"all2": os.path.join(find, "..", "JSON", "all2.json")
    }



# load expansions from json files, normalize data to ensure consistent structure, and return as dict of dicts keyed by word with interpretations

    expansions = {}
    # set category as per file instance, and file as json content
    for category, file in files.items():
        # populate with empty dict if file doesn't exist, otherwise load json data
        if not os.path.exists(file):
            expansions[category] = {}
            continue
        # open and load json data
        with open(file, "r", encoding="utf-8") as f:
            raw_data = json.load(f)




        normalized_data = {}

        # set word as key and value as data from json word. 
        for word, value in raw_data.items():
            # normalize to ensure all entries have "interpretations" as a list of dicts, even if original data is a single dict or list
            if isinstance(value, list):
                normalized_data[word] = {"interpretations": value}
            # if it's a dict, check if it already has "interpretations" key, if not wrap it in a list under "interpretations"
            elif isinstance(value, dict):
                if "interpretations" in value:
                    normalized_data[word] = value
                else:
                    normalized_data[word] = {"interpretations": [value]}
            else:
                continue
    
        expansions[category] = normalized_data

    return expansions




# load expansions once 

EXPANSIONS = load_expansions()

# function to selectively format the expansion data given the initial key from the start

def format_expansion(word, data):

    interpretations = data.get("interpretations", [])
    fields_list = []

    
    for interp in interpretations:
        fields = []

        selected_keys = []

        # if key shows true append the selected key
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

        # iterate through the selected keys and extract their values if they exist in the interpretation, handling different data types appropriately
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










def enrich_text(user_input: str) -> str:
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