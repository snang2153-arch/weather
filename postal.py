
import requests
import json
from pathlib import Path

POSTAL_URL = "https://cambo-postal.com/data.json"
CACHE_FILE = Path(__file__).with_name("postal_data.json")


def get_postal_data():
    if CACHE_FILE.exists():
        with open(CACHE_FILE, "r", encoding="utf-8") as file:
            return json.load(file)

    try:
        response = requests.get(POSTAL_URL, timeout=30)
        response.raise_for_status()

        data = response.json()

        with open(CACHE_FILE, "w", encoding="utf-8") as file:
            json.dump(data, file, ensure_ascii=False, indent=2)

        return data

    except requests.RequestException as error:
        raise RuntimeError(f"Cannot download postal data: {error}")


def search_postal(query):
    query = query.strip().lower()

    if len(query) < 2:
        raise ValueError("Enter at least two characters.")

    database = get_postal_data()

    records = database.get("data", [])
    aliases = database.get("aliases", {})

    results = []

    for item in records:
        searchable = " ".join([
            str(item.get("code", "")),
            str(item.get("name_en", "")),
            str(item.get("name_km", "")),
            str(item.get("type", "")),
            str(item.get("parent", ""))
        ]).lower()

        if query in searchable:
            results.append(item)

    # Search landmark aliases
    for alias, target in aliases.items():
        if query in alias.lower():
            target = str(target).lower()

            for item in records:
                if (
                    target in str(item.get("name_en", "")).lower()
                    or target in str(item.get("name_km", "")).lower()
                    or target == str(item.get("code", "")).lower()
                ):
                    if item not in results:
                        results.append(item)

    return results[:30]


if __name__ == "__main__":
    while True:
        keyword = input("\nEnter Cambodian location or postal code (q to quit): ")

        if keyword.lower() == "q":
            break

        try:
            results = search_postal(keyword)

            if results:
                for item in results:
                    print("-" * 40)
                    print("Postal Code:", item.get("code"))
                    print("English:", item.get("name_en"))
                    print("Khmer:", item.get("name_km"))
                    print("Type:", item.get("type"))
                    print("Parent:", item.get("parent"))
            else:
                print("No results found.")

        except (ValueError, RuntimeError, json.JSONDecodeError) as error:
            print("Error:", error)
