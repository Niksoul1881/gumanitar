from collections import Counter
import csv
import json
from pathlib import Path
import re

site = Path(__file__).resolve().parent / "site"
catalogue = json.loads((site / "catalogue.js").read_text(encoding="utf-8").removeprefix("window.CATALOGUE = ").strip().removesuffix(";"))
raw_cards = (site / catalogue["payloads"]["review"]).read_text(encoding="utf-8")
match = re.search(r'window.ENCYCLOPEDIA_DATA\["review"\] = (\[.*\]);\s*\Z', raw_cards)
assert match
cards = json.loads(match[1])
with (site / "review.tsv").open(encoding="utf-8", newline="") as stream:
    assert [stream.readline().rstrip("\r\n") for _ in range(4)] == [
        "#separator:Tab", "#html:false", "#columns:Front\tBack\tTags", "#tags column:3"
    ]
    rows = list(csv.reader(stream, delimiter="\t"))
expected = sorted((
    f"[{card['chapter']}] {card['question']}", card["answer"], f"Элитный-гуманитарий::{card['chapter']}"
) for card in cards)
assert sorted(map(tuple,rows)) == expected
assert len(rows) == len({row[0] for row in rows})
assert Counter(card["chapter"] for card in cards) == Counter(catalogue["reviewCounts"])
print(f"{len(rows)} Anki rows match all original questions, answers and chapters; no duplicate fronts.")
