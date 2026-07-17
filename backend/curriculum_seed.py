"""
Atelier Curriculum — day-unique activity distribution + letter spacing.

Reads /app/backend/extracted/curriculum.json and builds each class × month curriculum
where:
  * THEME EXPLORATION differs every day (fed from PDF activities, padded with
    supplementary theme-linked activities when the PDF has fewer than needed).
  * CREATIVE differs every day (Mon/Tue/Wed only; Thu = Show & Tell, Fri = STEM).
  * LETTERS are spread across the 20 school days — only ONE letter per day, using
    the 5-stage progression: whiteboard → sand → play-dough → wet-dry-try → journal
    (review beyond that).
"""
import json
import re
from pathlib import Path

CLASSES = ["pre_nursery", "nursery", "k1", "k2"]
CLASS_META = {
    "pre_nursery": {"label": "Pre-Nursery", "hours": "9:00 AM – 11:30 AM"},
    "nursery":     {"label": "Nursery",     "hours": "9:00 AM – 11:30 AM"},
    "k1":          {"label": "K1",          "hours": "9:00 AM – 1:00 PM"},
    "k2":          {"label": "K2",          "hours": "9:00 AM – 1:00 PM"},
}
MONTHS = ["January", "February", "March", "June", "July", "August",
          "September", "October", "November", "December"]
DAY_NAMES = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]

_EXTRACT_PATH = Path(__file__).parent / "extracted" / "curriculum.json"
if _EXTRACT_PATH.exists():
    with open(_EXTRACT_PATH) as f:
        EXTRACTED = json.load(f)
else:
    EXTRACTED = {}

# ---- Letter progression stages ---------------------------------------------
LETTER_STAGES = [
    ("Whiteboard identification",
     "Show the letter card. Model the sound. Children point to the letter on the whiteboard and trace with a finger. Sing the letter song. Find 3 objects in the room starting with the sound."),
    ("Sand tracing",
     "Set up sand trays. Children draw the letter with their index finger 5 times, saying the sound aloud. Rotate partners so every child has a turn."),
    ("Play-dough letter making",
     "Roll play-dough into ropes and shape the letter. Encourage children to feel the letter's form. Photograph each child's letter for the wonder wall."),
    ("Wet-dry-try on slate",
     "On individual slates: wet the letter with a damp sponge → dry with cloth → try writing with chalk. Repeat 3 times."),
    ("Journal writing",
     "Transfer the letter to the journal. Dotted-line practice with pencil. Draw one picture starting with the letter beside it."),
    ("Letter hunt & sorting",
     "Provide a tray of magazine cut-outs / picture cards. Children find and sort items starting with the target letter."),
    ("Assessment & review",
     "One-on-one check: child names the letter, gives its sound, forms it once (finger tracing or writing) and finds one object starting with it."),
]

# Supplementary theme-linked activities used when the PDF pool is exhausted.
SUPPLEMENTARY_THEME = [
    "Story-stones tray: paint 5 pebbles with images linked to the theme. Children arrange them into their own story.",
    "Wonder wall update: children add drawings and dictate captions about what they discovered so far.",
    "Provocation table refresh with new loose parts (buttons, seed pods, corks) inviting new questions.",
    "Small-world play: build a miniature scene of the theme with blocks, fabric and figurines.",
    "Nature-table walk: bring one theme-related natural object indoors and observe with magnifying glass.",
    "Sensory tub: set up a tactile bin themed to the week (dry rice, cotton, wood chips, cool water — teacher's choice).",
    "Documentation panel: teacher photographs children exploring; print and add to the class panel with children's words.",
    "Home-link basket: parents bring in one object/photo linked to the theme; children present in circle time.",
]

SUPPLEMENTARY_CREATIVE = [
    "Finger-painting on large paper in the month's colour palette.",
    "Collage using magazine cut-outs, scraps of fabric and coloured paper linked to the theme.",
    "Play-dough sculpting linked to the provocation of the day.",
    "Mark-making with unusual tools (sticks, feathers, cotton buds, forks).",
    "Recycled-material sculpture: children build a small model from cardboard/bottle caps.",
    "Chalk mural on the outdoor wall/floor linked to the theme.",
    "Torn-paper mosaic in the colour of the month.",
    "Print-making with fruits/vegetables/leaves dipped in paint.",
    "Wet-on-wet watercolour exploration (secondary colours from primaries).",
    "Bubble-wrap printing: dip bubble wrap in paint and press onto paper.",
]


# ---- Helpers ---------------------------------------------------------------

def _clean(text, limit=None):
    if not text:
        return ""
    t = re.sub(r"\s+", " ", text).strip(" .:,-\n")
    return t[:limit] if limit else t


def _ex(class_id, month):
    return (EXTRACTED.get(class_id, {}) or {}).get(month, {}) or {}


def _rote(class_id, month):
    ns = _ex(class_id, month).get("numerical_skills", "") or ""
    m = re.search(r"([0-9]{1,3}\s*(?:to|[-–])\s*[0-9]{1,3})", ns, re.I)
    if m:
        return m.group(1).replace(" to ", "–").strip()
    defaults = {"pre_nursery": "1–5", "nursery": "1–20", "k1": "1–50", "k2": "1–100"}
    return defaults[class_id]


def _color(class_id, month):
    c = _ex(class_id, month).get("color_of_month", "")
    return _clean(c, 40).split()[0] if c else ""


def _shape(class_id, month):
    s = _ex(class_id, month).get("shape_of_month", "")
    return _clean(s, 40).split()[0] if s else ""


def _theme(class_id, month):
    return _clean(_ex(class_id, month).get("theme", ""), 80) or "Reggio Exploration"


def _value(class_id, month):
    return _clean(_ex(class_id, month).get("value", ""), 40)


def _unit(class_id, month):
    return _clean(_ex(class_id, month).get("unit_overview", ""), 900)


def _lit_skills(class_id, month):
    return _clean(_ex(class_id, month).get("literacy_skills", ""), 500)


def _num_skills(class_id, month):
    return _clean(_ex(class_id, month).get("numerical_skills", ""), 500)


def _week_text(class_id, month, week):
    wt = _ex(class_id, month).get("weeks_text", {}) or {}
    return _clean(wt.get(str(week), ""), 3000)


def _letters_list(class_id, month):
    """Return list of letters/units for the month, e.g. ['Hh','Bb','Ff']."""
    raw = _clean(_ex(class_id, month).get("letters_hint", ""))
    if raw:
        # Split on comma, slash, ' and '
        parts = re.split(r"[,/&]|\band\b", raw)
        cleaned = [p.strip() for p in parts if p.strip()]
        if cleaned:
            return cleaned
    defaults = {
        "pre_nursery": {"January": ["A"], "February": ["B"], "March": ["C"], "June": ["D"],
                        "July": ["E"], "August": ["F"], "September": ["G"],
                        "October": ["H"], "November": ["I"], "December": ["J"]},
        "nursery":     {"January": ["G", "S", "A"], "February": ["I", "T", "J"],
                        "March": ["M", "N", "B"], "June": ["F", "E"],
                        "July": ["D", "P", "B"], "August": ["R", "N", "M"],
                        "September": ["H", "K", "L"], "October": ["U", "V", "W"],
                        "November": ["X", "Y", "Z"], "December": ["C", "O", "Q"]},
        "k1":          {"January": ["Hh", "Bb", "Ff"], "February": ["Qq", "Xx", "Zz"],
                        "March": ["Mm", "Nn", "Rr"], "June": ["Cc", "Oo"],
                        "July": ["Ss", "Vv", "Ww"], "August": ["Tt", "Aa"],
                        "September": ["Dd", "Gg", "Uu", "Ii"], "October": ["Ee", "Ll", "Kk"],
                        "November": ["Yy", "Jj", "Pp"], "December": ["Kk", "Yy", "Jj", "Pp"]},
        "k2":          {"January": ["Blends bl", "Blends cl"], "February": ["Blends fl", "Blends gl"],
                        "March": ["Blends pl", "Blends sl"], "June": ["Digraph sh", "Digraph ch"],
                        "July": ["Digraph th", "Digraph wh"], "August": ["Long a-e", "Long i-e"],
                        "September": ["Long o-e", "Long u-e"], "October": ["Blend sm/sn", "Blend sp/st"],
                        "November": ["Diphthong oa", "Diphthong ow"], "December": ["Sight-word review"]},
    }
    return defaults[class_id].get(month, [])


# ---- Letter distribution across 20 school days -----------------------------

def _assign_letters_to_days(letters):
    """
    Return a list of 20 (day_index → (letter, stage_index)) assignments.
    Ensures each day has at most ONE letter and letters are spread across the month.
    """
    N_DAYS = 20
    if not letters:
        return [(None, None)] * N_DAYS

    n = len(letters)
    # Base slot per letter, plus one extra for the earlier letters
    base = N_DAYS // n
    extra = N_DAYS % n
    slots = []
    for i, ltr in enumerate(letters):
        count = base + (1 if i < extra else 0)
        slots.extend([ltr] * count)
    # For each letter's stretch, assign stages sequentially
    assignments = []
    prev = None
    stage_idx = 0
    for slot in slots:
        if slot != prev:
            stage_idx = 0
            prev = slot
        assignments.append((slot, min(stage_idx, len(LETTER_STAGES) - 1)))
        stage_idx += 1
    return assignments


# ---- Activity parsing from PDF weeks_text ---------------------------------

def _parse_activities_from_week(text):
    """Extract a list of distinct activities from a week's text block."""
    if not text:
        return []
    # Try numbered "1. 2. 3." pattern
    parts = re.split(r'(?:(?<=\s)|^)(\d{1,2}[.)])\s+', text)
    items = []
    for i in range(2, len(parts), 2):
        body = parts[i].strip()
        if body and len(body) > 15:
            # Truncate at next numbered start or end
            items.append(re.sub(r'\s+', ' ', body).strip(" .:,")[:300])
    if items:
        return items
    # Try bullet split
    bulleted = [b.strip() for b in re.split(r"[•●○◦]|\s\so\s", text) if len(b.strip()) > 25]
    if len(bulleted) >= 2:
        return [b[:300] for b in bulleted]
    # Try day-labeled split (Monday: / Tuesday: / ...)
    day_parts = re.split(r"\b(Monday|Tuesday|Wednesday|Thursday|Friday)\s*[:\-]", text)
    if len(day_parts) >= 3:
        items = []
        for i in range(1, len(day_parts) - 1, 2):
            day = day_parts[i]
            body = day_parts[i + 1].strip()
            if len(body) > 15:
                items.append(f"{day}: {body[:250]}")
        if items:
            return items
    # Fallback: return whole cleaned text as single item
    return [_clean(text, 300)]


def _build_week_activity_pool(class_id, month, week):
    """
    Return a dict of activities to use during the given week:
      { 'theme': [5 items], 'creative': [3 items] }
    Uses PDF content first, then supplementary bank.
    """
    raw = _week_text(class_id, month, week)
    from_pdf = _parse_activities_from_week(raw)

    theme_needed = 5
    creative_needed = 3  # Mon, Tue, Wed only (Thu = Show&Tell, Fri = STEM)

    # Split PDF pool: first half for theme, second for creative (bias toward theme)
    pdf_theme = from_pdf[:theme_needed]
    pdf_creative = from_pdf[theme_needed:theme_needed + creative_needed]

    # Rotate supplementary buckets by (week + class) so each week uses fresh items
    theme_supp = SUPPLEMENTARY_THEME[(week - 1) * 2:] + SUPPLEMENTARY_THEME[: (week - 1) * 2]
    creative_supp = SUPPLEMENTARY_CREATIVE[(week - 1) * 3:] + SUPPLEMENTARY_CREATIVE[: (week - 1) * 3]

    theme = pdf_theme + [t for t in theme_supp if t not in pdf_theme]
    creative = pdf_creative + [c for c in creative_supp if c not in pdf_creative]

    return {
        "theme": theme[:theme_needed],
        "creative": creative[:creative_needed],
    }


# ---- Blocks ----------------------------------------------------------------

def _circle_time(day_idx, class_id, month, letter, unit_intro_shown):
    day = DAY_NAMES[day_idx]
    rote = _rote(class_id, month)
    theme = _theme(class_id, month)
    parts = []
    if day == "Monday":
        parts.append(
            f"MYSTERY BOX: teacher reveals an object linked to '{theme}'. Children guess by feel first, then reveal. Discuss why it matters this month."
        )
    parts.append("Weather Watch: children look outside and update the class weather chart.")
    parts.append("Days-of-the-Week song. Months-of-the-Year song.")
    if letter:
        parts.append(f"Phonics warm-up: focus letter '{letter}' — say the sound, find 3 objects starting with it.")
    parts.append(f"Rote counting: {rote}.")
    if day == "Monday" and unit_intro_shown:
        parts.append(f"Provocation introduction: {unit_intro_shown}. Invite children's wonderings — record their words on the wonder wall.")
    return " ".join(parts)


def _theme_block(activity, week_focus):
    return f"Activity: {activity}"


def _reggio_provocation(day_idx, class_id, month):
    theme = _theme(class_id, month)
    variants = [
        "Loose-parts tray (buttons, shells, seed pods) arranged in a spiral.",
        "Mirror + natural materials + a single provocation question card.",
        "Light table with translucent objects linked to the theme.",
        "Story-stones with images from the theme; invite children to sequence.",
        "Open-ended tray: paper strips, tape, string — 'what can you build?'",
    ]
    return (
        f"Reggio Provocation: {variants[day_idx % len(variants)]} "
        f"Overarching invitation: explore '{theme}' — 'What do you notice? What do you wonder?'"
    )


def _literacy(day_idx, class_id, month, letter, stage_idx):
    day = DAY_NAMES[day_idx]
    theme = _theme(class_id, month)
    # Hindi Tuesday & Thursday for K1/K2
    if class_id in ("k1", "k2") and day in ("Tuesday", "Thursday"):
        return (
            f"HINDI LITERACY: Introduce Hindi वर्ण of the week. Sing 'क ख ग घ' song. "
            f"Trace one Hindi letter in sand. Read a short Hindi rhyme aloud. "
            f"Vocabulary: 3 simple Hindi words linked to '{theme}'."
        )
    if class_id == "pre_nursery":
        # Exposure only: rhymes, songs, picture books, one letter awareness
        rhymes_bank = [
            "Doodling & mark-making station with large paper and chunky crayons.",
            "Sing the letter/theme rhyme of the week. Video-supported.",
            "Picture-book read-aloud with children pointing to familiar objects.",
            "Poetry basket: children pick a rhyme card and teacher recites.",
            "Letter/object matching board (large picture cards, no writing).",
        ]
        base = rhymes_bank[day_idx]
        if letter:
            base += f" Letter exposure: point to '{letter}' on the chart and repeat the sound together."
        return base
    # Nursery / K1 / K2: use stage_idx from letter distribution
    if letter is None:
        return "Free-choice literacy exploration: browse books, look at word walls, journal in pictures."
    stage_title, stage_detail = LETTER_STAGES[stage_idx]
    return f"Letter '{letter}' — {stage_title}. {stage_detail}"


def _numeracy(day_idx, class_id, month):
    rote = _rote(class_id, month)
    color = _color(class_id, month)
    shape = _shape(class_id, month)
    activities = [
        f"Count-and-clap to {rote}. Rote-counting song with hand-actions.",
        f"Number hunt: children find and touch numerals {rote} placed around the room.",
        f"One-to-one correspondence tray: counters onto numeral cards.",
        f"Number formation practice on sand tray / whiteboard.",
        f"Sorting & matching by size/shape/colour; recap counting {rote}.",
    ]
    line = activities[day_idx]
    extras = []
    if color: extras.append(f"Colour of the month: {color}.")
    if shape and day_idx in (2, 4): extras.append(f"Shape of the month: {shape}.")
    if extras: line += " " + " ".join(extras)
    return line


def _stem(class_id, month):
    return (
        f"Friday STEM: Set up an inquiry table linked to '{_theme(class_id, month)}'. "
        f"Provide loose parts, magnifiers, and a simple recording sheet. "
        f"Prompt: 'What do you notice? What do you wonder?' Encourage predictions, then testing."
    )


def _show_and_tell(class_id, month):
    return (
        f"Thursday Show & Tell: Each child brings one object from home linked to '{_theme(class_id, month)}'. "
        f"They speak for ~30 seconds. Teacher records children's words on the shared wonder wall."
    )


# ---- Build day / week / curriculum -----------------------------------------

def build_day(class_id, month, week, day_idx, activity_pool, letter_assignment):
    """Build a single day with unique activities."""
    day_name = DAY_NAMES[day_idx]
    is_short = class_id in ("pre_nursery", "nursery")
    letter, stage_idx = letter_assignment
    stage_idx = stage_idx if stage_idx is not None else 0

    unit_intro = _unit(class_id, month)[:220] if (week == 1 and day_idx == 0) else ""

    theme_activity = activity_pool["theme"][day_idx]
    week_focus = activity_pool.get("week_focus", "")

    blocks = []

    blocks.append({
        "start": "09:00", "end": "09:30", "title": "Circle Time",
        "instructions": _circle_time(day_idx, class_id, month, letter, unit_intro),
        "tag": "circle",
    })

    if is_short:
        blocks.append({
            "start": "09:30", "end": "10:00", "title": "Theme Exploration",
            "instructions": _theme_block(theme_activity, week_focus),
            "tag": "theme",
        })
    else:
        blocks.append({
            "start": "09:30", "end": "10:30", "title": "Theme Exploration + Reggio Provocation",
            "instructions": _theme_block(theme_activity, week_focus) + "\n\n" + _reggio_provocation(day_idx, class_id, month),
            "tag": "provocation",
        })

    if is_short:
        blocks.append({
            "start": "10:00", "end": "10:30", "title": "Literacy Time",
            "instructions": _literacy(day_idx, class_id, month, letter, stage_idx),
            "tag": "literacy",
        })

    blocks.append({
        "start": "10:30", "end": "10:45", "title": "Snack Break",
        "instructions": "Wash hands. Seat children at snack tables. Encourage social conversation, please/thank-you, and cleaning their own space.",
        "tag": "snack",
    })

    if is_short:
        blocks.append({
            "start": "10:45", "end": "11:00", "title": "Outdoor Play",
            "instructions": "Free movement in the outdoor space. Rotate between climbing, sand-pit and ride-on toys.",
            "tag": "outdoor",
        })
        blocks.append({
            "start": "11:00", "end": "11:15", "title": "Numeracy Time",
            "instructions": _numeracy(day_idx, class_id, month),
            "tag": "numeracy",
        })
        if day_name == "Friday":
            blocks.append({"start": "11:15", "end": "11:30", "title": "STEM Time (Friday)",
                           "instructions": _stem(class_id, month), "tag": "stem"})
        elif day_name == "Thursday":
            blocks.append({"start": "11:15", "end": "11:30", "title": "Show & Tell (Thursday)",
                           "instructions": _show_and_tell(class_id, month), "tag": "showtell"})
        else:
            blocks.append({"start": "11:15", "end": "11:30", "title": "Creative Time",
                           "instructions": activity_pool["creative"][day_idx] if day_idx < len(activity_pool["creative"]) else "Free creative exploration linked to the theme.",
                           "tag": "creative"})
    else:
        is_hindi = day_name in ("Tuesday", "Thursday")
        blocks.append({
            "start": "10:45", "end": "11:15", "title": "Literacy Time",
            "instructions": _literacy(day_idx, class_id, month, letter, stage_idx),
            "tag": "hindi" if is_hindi else "literacy",
        })
        blocks.append({
            "start": "11:15", "end": "11:45", "title": "Outdoor Play",
            "instructions": "Structured + free outdoor play. Include one gross-motor game (relay, ball toss, obstacle course).",
            "tag": "outdoor",
        })
        blocks.append({
            "start": "11:45", "end": "12:15", "title": "Numeracy Time",
            "instructions": _numeracy(day_idx, class_id, month),
            "tag": "numeracy",
        })
        if day_name == "Friday":
            blocks.append({"start": "12:15", "end": "13:00", "title": "STEM Time (Friday)",
                           "instructions": _stem(class_id, month), "tag": "stem"})
        elif day_name == "Thursday":
            blocks.append({"start": "12:15", "end": "13:00", "title": "Show & Tell (Thursday)",
                           "instructions": _show_and_tell(class_id, month), "tag": "showtell"})
        else:
            blocks.append({"start": "12:15", "end": "13:00", "title": "Creative Time",
                           "instructions": activity_pool["creative"][day_idx] if day_idx < len(activity_pool["creative"]) else "Free creative exploration linked to the theme.",
                           "tag": "creative"})

    return {
        "day_name": day_name,
        "day_number": day_idx + 1,
        "letter_of_day": letter or "",
        "letter_stage": LETTER_STAGES[stage_idx][0] if letter else "",
        "blocks": blocks,
    }


def _rhymes_stories(class_id, month):
    ex = _ex(class_id, month)
    rhymes = [r for r in (ex.get("rhymes") or []) if r]
    stories = [s for s in (ex.get("stories") or []) if s]
    if not rhymes:
        rhymes = ["Teacher's choice — pick from the monthly rhyme book (aligned to theme)."]
    if not stories:
        stories = ["Teacher's choice — pick a picture-book aligned with the theme."]
    return rhymes[:6], stories[:6]


def build_curriculum(class_id, month):
    rhymes, stories = _rhymes_stories(class_id, month)
    theme = _theme(class_id, month)
    unit = _unit(class_id, month)
    provocation_text = unit[:300] if unit else f"Guide inquiry around '{theme}'."
    letters = _letters_list(class_id, month)
    day_assignments = _assign_letters_to_days(letters)

    weeks = []
    for w in range(1, 5):
        pool = _build_week_activity_pool(class_id, month, w)
        raw = _week_text(class_id, month, w)
        first_activities = _parse_activities_from_week(raw)
        # Prefer the first line of the raw week text (often the sub-theme header) as week_focus.
        week_focus_line = raw.split(".")[0][:180] if raw else ""
        if not week_focus_line and first_activities:
            week_focus_line = first_activities[0][:180]
        pool["week_focus"] = week_focus_line
        days = []
        for d in range(5):
            global_day = (w - 1) * 5 + d
            letter_assign = day_assignments[global_day] if global_day < len(day_assignments) else (None, None)
            days.append(build_day(class_id, month, w, d, pool, letter_assign))
        weeks.append({
            "week_number": w,
            "week_focus": week_focus_line,
            "days": days,
        })

    return {
        "class_id": class_id,
        "class_label": CLASS_META[class_id]["label"],
        "hours": CLASS_META[class_id]["hours"],
        "month": month,
        "theme": theme,
        "value": _value(class_id, month),
        "letters": ", ".join(letters) if letters else "",
        "letters_list": letters,
        "numbers": _rote(class_id, month),
        "color_of_month": _color(class_id, month),
        "shape_of_month": _shape(class_id, month),
        "unit_overview": unit,
        "literacy_skills": _lit_skills(class_id, month),
        "numerical_skills": _num_skills(class_id, month),
        "provocation": provocation_text,
        "rhymes": rhymes,
        "stories": stories,
        "weeks": weeks,
    }


def build_all():
    return [build_curriculum(c, m) for c in CLASSES for m in MONTHS]
