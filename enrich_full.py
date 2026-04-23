import json
import os

# Configuration flags to control which attributes to include in the output
USE_TYPE = True
USE_CATEGORY = True
USE_SYNONYMS = True
USE_FEATURES = True
USE_CONTEXT = True

# Load expansions from JSON files into a single structure
def load_expansions():
    base = os.path.dirname(__file__)
    json_dir = os.path.join(base, "..", "JSON")

    files = {
        "phrases": "phrases_cleaned.json",
        "adjectives": "adjectives_cleaned.json",
        "connectives": "connectives_cleaned.json",
        "interjections": "interjections_cleaned.json",
        "modals_aux": "modals_aux_cleaned.json",
        "nouns": "nouns_cleaned.json",
        "prepositions": "prepositions_cleaned.json",
        "pronouns": "pronouns_cleaned.json",
        "quantifier": "quantifier_cleaned.json",
        "multiple": "multiple_cleaned.json",
        "all": "all_cleaned.json",
        "all2": "all2_cleaned.json"
}
    # nest to hold all expansions 
    expansions = {}
    
    # load each word and add to the expansions dict under its category
    for category, filename in files.items():
        path = os.path.join(json_dir, filename)

        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                expansions[category] = json.load(f)
        else:
            expansions[category] = {}

    return expansions

# Load expansions once at the start
EXPANSIONS = load_expansions()




# Format an entry based on selected attributes used at the end of enrich_text to create the output for each word/phrase
def format_entry(entry):
    if not isinstance(entry, dict):
        return ""
    # build parts of the output based on selected attributes
    parts = []
    # include type if enabled and exists
    if USE_TYPE and entry.get("type"):
        parts.append(entry["type"])

    if USE_CATEGORY and entry.get("category"):
        parts.append(entry["category"])

    if USE_SYNONYMS and entry.get("synonyms"):
        parts.append(", ".join(entry["synonyms"]))
    # add features flattend if enabled and exists
    if USE_FEATURES and entry.get("features"):
        features = entry["features"]
        if isinstance(features, dict):
            parts.append(", ".join(str(v) for v in features.values() if v))
    
    if USE_CONTEXT and entry.get("common_contexts"):
        parts.append(", ".join(entry["common_contexts"]))

    return "; ".join(parts)




def enrich_text(text):
    text_1 = text.lower()
    words = text_1.split()
    # keep track of output lines and which words have been used in phrase matches
    output = []
    used = set()
    # get phrase expansions if any
    phrase_dict = EXPANSIONS.get("phrases", {})

    # phrases
    for phrase, entries in phrase_dict.items():
        if phrase in text_1:
            phrase_words = phrase.split()
            # find exact word matches for the phrase and mark those indices as used
            for i in range(len(words) - len(phrase_words) + 1):
                if words[i:i+len(phrase_words)] == phrase_words:
                    used.update(range(i, i + len(phrase_words)))

            # FORMAT BY SELECTED ATTRIBUTES
            formatted = "; ".join(
                format_entry(e) for e in entries if isinstance(e, dict)
            )

            output.append(f"{phrase}: {formatted}" if formatted else f"{phrase}:")


    # words
    for i, word in enumerate(words):
        # skip if this index is part of a matched phrase
        if i in used:
            continue
        # get word expansions if any
        found_parts = []
        # check each category of expansions exepct phrases
        for category, data in EXPANSIONS.items():
            if category == "phrases":
                continue

            entries = data.get(word)
            # if word exists process its entries by format entry function which formats the output based on selected attributes
            if isinstance(entries, list):
                for entry in entries:
                    formatted = format_entry(entry)
                    if formatted:
                        found_parts.append(formatted)
        # combine found parts for this word into a single string
        found = "; ".join(found_parts)

        output.append(f"{word}: {found}" if found else f"{word}:")
    # combine original text with the formatted output for each word/phrase and return
    return text + "\n\nBreakdown of context use only for understanding do not repeat :\n" + "\n".join(output)
