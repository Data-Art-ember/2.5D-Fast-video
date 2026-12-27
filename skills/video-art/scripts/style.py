"""Select an art direction and its original example, offline."""
import argparse, json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BOOK = ROOT / "references/pencil_art_direction_lookdev.md"
# Paper, outline, light, accent, approximate nib radius at 1344 pixels.
RECIPES = [
    ("#f6ead5", "#3d3029", "#fff7e5", "#dfa74e", .75),
    ("#eae5dc", "#29252a", "#fff7e7", "#248583", .65),
    ("#eeeae3", "#17161a", "#fdfbf9", "#be322c", 2.4),
    ("#faeacb", "#734235", "#fff8cf", "#f09c59", 1.15),
    ("#f8f0d6", "#224387", "#faf2de", "#b03333", .52),
    ("#18212f", "#e3d8c2", "#fff7df", "#ec9646", 1.2),
    ("#dcc29e", "#863d29", "#fff0d7", "#ac5134", 1.45),
    ("#faf7eb", "#393a43", "#91bcd4", "#e9a635", .4),
]

def select(key):
    key = str(key).strip().upper().removeprefix("0")
    if not re.fullmatch("[1-8][AB]?", key):
        raise ValueError("Use 1–8 or 1A through 8B")
    num = int(key[0])
    block = BOOK.read_text(encoding="utf8").split("\n## ")[num].split("\n---")[0]
    refs = {p[-5].upper(): p for p in re.findall(r'!\[.*?\]\(([^)]+\.jpg)\)',block)}
    letter = key[1:] or "A"
    use = letter if letter in refs else "A"
    sample = (BOOK.parent / refs[use]).resolve(strict=True)
    return dict(style=key, sample_id=str(num)+use, sample=str(sample), available=sorted(refs),
                fallback=use != letter, brief=block.split('![')[0].strip(),
                recipe=dict(zip(("paper","ink","light","accent","radius"),RECIPES[num-1])))

if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("style",help="1–8, optional A or B. Use all to check every plate.")
    arg = cli.parse_args().style
    if arg=="all":
        for i in range(1,9):
            for suffix in "AB":
                record=select(str(i)+suffix)
                print(record["style"], "->", record["sample_id"], Path(record["sample"]).name)
    else:
        try:
            print(json.dumps(select(arg),ensure_ascii=False,indent=2))
        except ValueError as e:
            cli.error(str(e))
