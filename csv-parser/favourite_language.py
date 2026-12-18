"""Find the favourite programming language in each class (Section) from Class survey.csv."""

from collections import Counter, defaultdict
import csv
from pathlib import Path
import re
import sys

DEFAULT_CSV_PATH = Path(__file__).with_name("Class survey.csv")


def normalize_language(raw_value: str) -> list[str]:
    """Normalize a raw 'Favourite programming language' entry into language names."""
    cleaned = raw_value.strip()
    if not cleaned:
        return []

    # Handle combined answers like "Python and C"
    parts = re.split(r"\s+and\s+|[,;/]", cleaned, flags=re.IGNORECASE)
    aliases = {
        "c": "C",
        "may be c": "C",
        "c++": "C++",
        "python": "Python",
        "java": "Java",
        "javascript": "JavaScript",
        "rust": "Rust",
    }

    languages: list[str] = []
    for part in parts:
        token = part.strip()
        if not token:
            continue
        languages.append(aliases.get(token.lower(), token))
    return languages


def count_languages_by_section(csv_path: Path) -> dict[str, Counter[str]]:
    """Return a mapping of section -> Counter of favourite programming languages."""
    counts_by_section: dict[str, Counter[str]] = defaultdict(Counter)

    with csv_path.open(mode="r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        for row in reader:
            section = (row.get("Section") or "").strip()
            raw_lang = row.get("Favourite programming language") or ""
            if not section:
                continue

            for lang in normalize_language(raw_lang):
                counts_by_section[section][lang] += 1

    return dict(counts_by_section)


def section_sort_key(section: str) -> tuple[int, int | str]:
    """Sort numeric section names numerically, followed by any text sections."""
    return (0, int(section)) if section.isdigit() else (1, section)


def print_results(counts_by_section: dict[str, Counter[str]]) -> None:
    """Print the favourite programming language(s) and full breakdown per class."""
    if not counts_by_section:
        print("No survey responses found.")
        return

    for section in sorted(counts_by_section, key=section_sort_key):
        counts = counts_by_section[section]
        top_count = max(counts.values())
        favourites = [lang for lang, count in counts.items() if count == top_count]
        total_votes = sum(counts.values())

        fav_label = ", ".join(favourites)
        print(f"Class (Section) {section}:")
        print(f"  Favourite: {fav_label} ({top_count} of {total_votes} votes)")
        breakdown = ", ".join(f"{lang}: {count}" for lang, count in counts.most_common())
        print(f"  Breakdown: {breakdown}")


def main() -> None:
    csv_path = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_CSV_PATH
    if not csv_path.exists():
        print(f"Error: CSV file not found at {csv_path}", file=sys.stderr)
        sys.exit(1)

    counts_by_section = count_languages_by_section(csv_path)
    print_results(counts_by_section)


if __name__ == "__main__":
    main()
