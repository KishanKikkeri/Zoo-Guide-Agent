import json
from pathlib import Path
import re
from urllib.parse import quote

import httpx

CATALOG = json.loads(Path(__file__).with_name("catalog.json").read_text(encoding="utf-8"))
ZONES = {
    "Savanna": ("savanna", "savannah", "सवाना"),
    "Forest": ("forest", "वन"),
    "Reptile House": ("reptile", "reptile house", "सरीसृप"),
}


def contains(text, words):
    return any(re.search(r"(?<!\w)" + re.escape(word) + r"s?(?!\w)", text) for word in words)


def lookup_zoo(question: str, language: str = "auto") -> dict:
    """Return only documented sample animals, exhibits and local feeding times in en or hi."""
    text = " ".join(question.casefold().split())
    hi = language == "hi" or (language == "auto" and bool(re.search("[ऀ-ॿ]", text)))
    lang = "hi" if hi else "en"
    animals = CATALOG["animals"]
    rows = [a for a in animals if contains(text, a["aliases"])]
    zones = [z for z, names in ZONES.items() if contains(text, names)]
    if not rows and zones:
        rows = [a for a in animals if a["en"][1] in zones]
    if text.strip(" ?.!") in ("all", "animals", "list animals", "exhibits", "feeding times", "सभी", "जानवर"):
        rows = animals
    if not rows:
        return {"found": False, "answer": (
            "इस सूची में जानकारी नहीं मिली। उपलब्ध जानवर — " if hi else
            "No matching entry. Available animals — "
        ) + ", ".join(a[lang][0] for a in animals), "source": CATALOG[lang], "references": []}
    lines, refs = [], []
    for animal in rows:
        name, zone, fact = animal[lang]
        feeding = animal["feeding"] or ("समय उपलब्ध नहीं" if hi else "not published")
        title = "भोजन" if hi else "Feeding"
        lines.append(f"{name} · {zone}\n{title} — {feeding}\n{fact}")
        refs.append("https://en.wikipedia.org/wiki/" + quote(animal["page"]))
    return {"found": True, "answer": "\n\n".join(lines), "source": CATALOG[lang], "references": refs}


async def research_species(animal: str) -> dict:
    """Retrieve general biology from Wikipedia for one catalog species. Never use for schedules."""
    entry = lookup_zoo(animal)
    if len(entry["references"]) != 1:
        return {"error": "Choose one listed species."}
    url = entry["references"][0]
    try:
        async with httpx.AsyncClient(timeout=5, headers={
            "User-Agent": "ZooGuide/1.0 (https://github.com/KishanKikkeri/Zoo-Guide-Agent)"
        }) as client:
            response = await client.get(url.replace("/wiki/", "/api/rest_v1/page/summary/"))
            response.raise_for_status()
            extract = response.json()["extract"]
            if not isinstance(extract, str) or not extract.strip():
                raise ValueError
            return {"summary": extract[:1800], "source": url}
    except (httpx.HTTPError, ImportError, ValueError, KeyError, TypeError):
        return {"error": "External reference unavailable.", "source": url}
