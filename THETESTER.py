import requests
from enrich_full import enrich_text
from textwrap import wrap

API_KEY = "Bearer apf_z96tc86s1d4b6dgikmrxfql7"
API_URL = "https://apifreellm.com/api/v1/chat"


def get_input():
    return input("\nInput> ").strip()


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


def extract(res):
    if not isinstance(res, dict):
        return str(res)

    for key in ["response", "reply", "message", "content"]:
        if key in res and res[key]:
            return res[key]

    return str(res)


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


def main():
    while True:
        user_input = get_input()

        if user_input.lower() in ["exit", "quit"]:
            break

        print("\nfirst request")
        response_1 = send(user_input)

        enriched = enrich_text(user_input)
        enriched_prompt = f"{user_input}\n\n{enriched}"

        print("sending enriched request")
        response_2 = send(enriched_prompt)

        basic = extract(response_1)
        enriched_out = extract(response_2)

        print_table(basic, enriched_out)


if __name__ == "__main__":
    main()