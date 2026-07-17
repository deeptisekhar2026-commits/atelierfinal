"""Extract per-month curriculum content from the 4 preschool PDFs and save as JSON."""
import re, json, pypdf, os

PDF_MAP = {
    "pre_nursery": "/app/curriculum_pdfs/prenur_c.pdf",
    "nursery":     "/app/curriculum_pdfs/nur_c.pdf",
    "k1":          "/app/curriculum_pdfs/k1_c.pdf",
    "k2":          "/app/curriculum_pdfs/k2_c.pdf",
}

MONTHS = ["January", "February", "March", "June", "July", "August",
          "September", "October", "November", "December"]
MONTH_RE = re.compile(
    r"Month\s*:?\s*(January|February|March|April|May|June|July|August|September|October|November|December|Jan|Feb|Mar|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)\b",
    re.IGNORECASE,
)

MONTH_NORMALIZE = {
    "jan": "January", "feb": "February", "mar": "March", "jun": "June",
    "jul": "July", "aug": "August", "sep": "September", "sept": "September",
    "oct": "October", "nov": "November", "dec": "December",
    "january": "January", "february": "February", "march": "March",
    "june": "June", "july": "July", "august": "August",
    "september": "September", "october": "October",
    "november": "November", "december": "December",
}


def extract_full_text(path):
    r = pypdf.PdfReader(path)
    pages = []
    for i, p in enumerate(r.pages):
        try:
            t = p.extract_text() or ""
        except Exception:
            t = ""
        pages.append(t)
    return pages


def split_by_months(pages):
    """Return list of {month, start_page, end_page, text} in the order they appear."""
    segments = []
    current = None
    for i, txt in enumerate(pages):
        m = MONTH_RE.search(txt)
        found_month = MONTH_NORMALIZE.get(m.group(1).lower()) if m else None
        # A new month header appears when the page has "Class :" AND "Month :"
        is_new_header = found_month and ("Class" in txt or "class" in txt) and i > 0 and (current is None or found_month.lower() != current["month"].lower())
        # Or first page
        if i == 0 and found_month:
            current = {"month": found_month, "start": i, "text": [txt]}
            segments.append(current)
            continue
        if is_new_header:
            current = {"month": found_month, "start": i, "text": [txt]}
            segments.append(current)
        elif current is not None:
            current["text"].append(txt)
    for s in segments:
        s["text"] = "\n".join(s["text"])
        s["end"] = s["start"] + s["text"].count("\n") // 30
    return segments


def _clean(text):
    t = re.sub(r"www\.atelierpreschool\.com", "", text)
    t = re.sub(r"[ \t]+", " ", t)
    t = re.sub(r"\n\s*\n\s*\n+", "\n\n", t)
    return t.strip()


def _section(text, header_variants, next_headers):
    """Find a section by header, return its content until any next_header."""
    lowered = text.lower()
    start = -1
    for hv in header_variants:
        idx = lowered.find(hv.lower())
        if idx != -1:
            start = idx + len(hv)
            break
    if start == -1:
        return None
    end = len(text)
    for nh in next_headers:
        idx = lowered.find(nh.lower(), start)
        if idx != -1 and idx < end:
            end = idx
    return _clean(text[start:end])


NEXT = [
    "theme of the month", "value of the month", "literacy skills",
    "numerical skills", "numerical awareness", "literacy awareness",
    "expressive arts", "understanding of the world", "week 1", "week1",
    "week -1", "week - 1", "monthly plan", "monthly overview",
    "monthlyplan", "monthlyoverview", "what will the child learn",
    "unit overview", "objectives", "goals", "week", "circle time",
    "activities", "physical development", "communication and language",
    "day 1", "day -1", "day 2", "day 3", "day 4", "day 5",
    "rhymes", "stories", "story",
]


def parse_month(seg):
    text = _clean(seg["text"])
    month = seg["month"]

    theme = _section(text, ["Theme:", "Theme of the Month:", "Theme of the month :", "Theme :"], NEXT) or ""
    theme = theme.split("\n")[0][:200].strip(" -:•")

    value = _section(text, ["Value of the Month:", "Value of the month :"], NEXT) or ""
    value = value.split("\n")[0][:80].strip(" -:•")

    unit = _section(text, ["Unit Overview", "Introduction:"], NEXT) or ""
    unit = unit[:1200].strip()

    goals = _section(text, ["Objectives:", "Goals:"], NEXT) or ""
    goals = goals[:1000].strip()

    lit_skills = _section(text, ["Literacy Skills", "Literacy Awareness"], NEXT) or ""
    lit_skills = lit_skills[:1500].strip()

    num_skills = _section(text, ["Numerical Skills", "Numerical Awareness"], NEXT) or ""
    num_skills = num_skills[:1500].strip()

    # Try to find letters introduced
    letters = ""
    m = re.search(r"[Ii]ntroduc(?:e|tion)\s+to\s+letter[s]?\s*:?\s*([A-Za-z ,/&]+)", text)
    if m:
        letters = m.group(1)[:80].strip(" .,\n")

    # Colour of the month
    color = ""
    m = re.search(r"[Cc]oncept\s+of\s+[Cc]olou?r\s*[-–:]?\s*([A-Za-z ]+)", text)
    if m:
        color = m.group(1)[:40].strip(" .,\n")

    # Shape of the month
    shape = ""
    m = re.search(r"[Cc]oncept\s+of\s+[Ss]hape\s*[-–:]?\s*([A-Za-z ]+)", text)
    if m:
        shape = m.group(1)[:40].strip(" .,\n")

    # Rhymes and stories mentions
    rhymes = []
    for m in re.finditer(r"(?:Rhyme|rhyme)s?\s*[:\-]\s*([^\n]{5,140})", text):
        rhymes.append(m.group(1).strip(" .,\n"))
    stories = []
    for m in re.finditer(r"(?:Stor(?:y|ies))\s*[:\-]\s*([^\n]{5,180})", text):
        stories.append(m.group(1).strip(" .,\n"))

    # Week-wise chunks
    weeks = {}
    # Look for "Week 1", "Week -1", "Week1"
    week_pattern = re.compile(r"(Week\s*[-–]?\s*[1-5])", re.IGNORECASE)
    matches = list(week_pattern.finditer(text))
    for i, m in enumerate(matches):
        num = re.search(r"[1-5]", m.group(0)).group(0)
        start = m.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else min(start + 3000, len(text))
        chunk = _clean(text[start:end])[:3000]
        weeks[num] = chunk

    return {
        "month": month,
        "theme": theme,
        "value": value,
        "unit_overview": unit,
        "goals": goals,
        "literacy_skills": lit_skills,
        "numerical_skills": num_skills,
        "letters_hint": letters,
        "color_of_month": color,
        "shape_of_month": shape,
        "rhymes": list(dict.fromkeys(rhymes))[:6],
        "stories": list(dict.fromkeys(stories))[:6],
        "weeks_text": weeks,
        "raw_length": len(text),
    }


def main():
    out = {}
    for cls, path in PDF_MAP.items():
        print(f"[+] Reading {cls}...")
        pages = extract_full_text(path)
        segments = split_by_months(pages)
        print(f"    found {len(segments)} segments: {[s['month'] for s in segments]}")
        # Deduplicate: keep first segment for each month
        seen = {}
        for s in segments:
            m = s["month"].capitalize()
            if m in MONTHS and m not in seen:
                seen[m] = s
        out[cls] = {}
        for m, seg in seen.items():
            parsed = parse_month(seg)
            out[cls][m] = parsed
            print(f"    {cls} / {m}: theme={parsed['theme'][:60]!r} letters={parsed['letters_hint']!r} weeks={list(parsed['weeks_text'].keys())}")

    os.makedirs("/app/backend/extracted", exist_ok=True)
    with open("/app/backend/extracted/curriculum.json", "w") as f:
        json.dump(out, f, indent=2, ensure_ascii=False)
    print("[+] Saved /app/backend/extracted/curriculum.json")


if __name__ == "__main__":
    main()
