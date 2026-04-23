import requests
from enrich_full import enrich_text
from textwrap import wrap

API_KEY = "Bearer apf_z96tc86s1d4b6dgikmrxfql7"
API_URL = "https://apifreellm.com/api/v1/chat"

# prompt user for input
def get_input():
    return input("\nInput> ").strip()

# Api call
def send(prompt):
    r = requests.post(
        API_URL,
        headers={
            "Content-Type": "application/json",
            "Authorization": API_KEY
        },
        json={"message": prompt},
        timeout=120
    )
    r.raise_for_status()
    return r.json()

# extract response content from API response with some common fallback keys
def extract(res):
    # if response is not a dict, return as string
    if not isinstance(res, dict):
        return str(res)
    # check common keys for response content
    for key in ["response", "reply", "message", "content"]:
        # if key exists and is not empty, return it
        if key in res and res[key]:
            return res[key]

    return str(res)

# prepare output table by wrapping text and aligning columns
def print_table(left_text, right_text, width=60):
    left_lines = []
    right_lines = []

    for line in left_text.split("\n"):
        left_lines.extend(wrap(line, width) or [""])

    for line in right_text.split("\n"):
        right_lines.extend(wrap(line, width) or [""])

    max_lines = max(len(left_lines), len(right_lines))

    print("\n" + "=" * (width * 2 + 5))
    print(f"{'No Enrichment':<{width}} | {'Enrichment'}")
    print("-" * (width * 2 + 5))

    for i in range(max_lines):
        left = left_lines[i] if i < len(left_lines) else ""
        right = right_lines[i] if i < len(right_lines) else ""
        print(f"{left:<{width}} | {right}")

# load expansions from JSON files
def main():
    while True:
        user_input = get_input()

        if user_input.lower() in ["exit", "quit"]:
            break

        print("\nfirst request")
        response_1 = send(user_input)
        # enrich text with expansions
        enriched = enrich_text(user_input)
        enriched_prompt = f"{user_input}\n\n{enriched}"
        # send enriched request
        print("sending enriched request")
        response_2 = send(enriched_prompt)

        basic = extract(response_1)
        enriched_out = extract(response_2)

        print_table(basic, enriched_out)


if __name__ == "__main__":
    main()