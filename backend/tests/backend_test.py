"""
Atelier Curriculum — Iteration 2 backend regression tests.

Covers:
- Login for all 5 passwords (Admin + 4 classes)
- RBAC on /api/admin/reseed and /api/curriculum/{class}/{month}/excel
- Admin PUT /api/curriculum/{class}/{month} preserves edited content
- Admin PUT /api/config/active-month switch + restore
- All 40 curricula (4 classes x 10 months) have non-empty
  theme, unit_overview, literacy_skills (real PDF content)
- K1 January: theme='Machines & tools', value='Bravery',
  letters contain 'Hh,Bb,Ff', week 1 focus mentions 'Tool Discovery' or 'Familiarization'
- Pre-Nursery January: theme='Weather Watch', value='Bravery'
- K2 January: theme='Simple Machines'
- K2 October: theme='Earth & its resources', value='Honesty', non-empty literacy_skills
- K1/K2 Tue+Thu literacy contains 'HINDI LITERACY'
- Monday Circle Time contains 'MYSTERY BOX'
- Thursday last block 'Show & Tell'; Friday last block 'STEM Time'
- Excel download > 5KB (admin), 403 for teacher
"""
import os
import pytest
import requests

BASE_URL = os.environ.get("REACT_APP_BACKEND_URL", "https://romantic-roentgen-9.preview.emergentagent.com").rstrip("/")
API = f"{BASE_URL}/api"

CREDENTIALS = {
    "admin": "AtelierAdmin@2026",
    "pre_nursery": "PreNur@Warm41",
    "nursery": "Nursery@Craft58",
    "k1": "K1@Studio72",
    "k2": "K2@Atelier89",
}

CLASSES = ["pre_nursery", "nursery", "k1", "k2"]
MONTHS = ["January", "February", "March", "June", "July", "August",
         "September", "October", "November", "December"]


# ---------------- Fixtures ----------------

@pytest.fixture(scope="session")
def session():
    s = requests.Session()
    s.headers.update({"Content-Type": "application/json"})
    return s


def _login(session, password):
    r = session.post(f"{API}/auth/login", json={"password": password})
    return r


@pytest.fixture(scope="session")
def tokens(session):
    """Login for every role. If any fails, reseed and retry once."""
    result = {}
    for role, pw in CREDENTIALS.items():
        r = _login(session, pw)
        if r.status_code == 200:
            result[role] = r.json()["token"]
    # If admin passed but some role missing, try reseed and retry
    if "admin" in result and len(result) < 5:
        h = {"Authorization": f"Bearer {result['admin']}"}
        session.post(f"{API}/admin/reseed", headers=h)
        for role, pw in CREDENTIALS.items():
            if role not in result:
                r = _login(session, pw)
                if r.status_code == 200:
                    result[role] = r.json()["token"]
    return result


def _auth(token):
    return {"Authorization": f"Bearer {token}"}


# ---------------- Auth / login ----------------

class TestLogin:
    def test_admin_login(self, session):
        r = _login(session, CREDENTIALS["admin"])
        assert r.status_code == 200, r.text
        data = r.json()
        assert data["role"] == "admin"
        assert isinstance(data["token"], str) and len(data["token"]) > 10

    @pytest.mark.parametrize("role", ["pre_nursery", "nursery", "k1", "k2"])
    def test_class_login(self, session, role):
        r = _login(session, CREDENTIALS[role])
        assert r.status_code == 200, f"{role}: {r.text}"
        assert r.json()["role"] == role

    def test_invalid_password(self, session):
        r = _login(session, "wrong-password-xyz")
        assert r.status_code == 401


# ---------------- Reseed endpoint (RBAC) ----------------

class TestReseed:
    def test_reseed_teacher_forbidden(self, session, tokens):
        r = session.post(f"{API}/admin/reseed", headers=_auth(tokens["k1"]))
        assert r.status_code == 403, r.text

    def test_reseed_admin_ok(self, session, tokens):
        r = session.post(f"{API}/admin/reseed", headers=_auth(tokens["admin"]))
        assert r.status_code == 200, r.text
        data = r.json()
        assert data.get("ok") is True
        assert data.get("count") == 40


# ---------------- Curriculum content — all 40 non-empty ----------------

class TestAllCurriculaContent:
    def test_all_40_have_real_content(self, session, tokens):
        empty = []
        for cid in CLASSES:
            for m in MONTHS:
                r = session.get(f"{API}/curriculum/{cid}/{m}", headers=_auth(tokens["admin"]))
                assert r.status_code == 200, f"{cid}/{m}: {r.status_code} {r.text}"
                doc = r.json()
                for key in ("theme", "unit_overview", "literacy_skills"):
                    val = (doc.get(key) or "").strip()
                    if not val:
                        empty.append(f"{cid}/{m}:{key}")
        assert not empty, f"Empty fields found: {empty}"


# ---------------- Specific themes / values ----------------

class TestSpecificContent:
    def test_k1_january(self, session, tokens):
        r = session.get(f"{API}/curriculum/k1/January", headers=_auth(tokens["admin"]))
        assert r.status_code == 200
        d = r.json()
        assert d["theme"].strip().lower() == "machines & tools", d["theme"]
        assert d.get("value", "").strip().lower() == "bravery", d.get("value")
        letters = d.get("letters", "")
        for L in ("Hh", "Bb", "Ff"):
            assert L in letters, f"letter {L} missing in K1 Jan letters={letters}"
        # Week 1 focus banner contains one of the required phrases
        w1 = next(w for w in d["weeks"] if w["week_number"] == 1)
        focus = w1.get("week_focus", "").lower()
        assert ("tool discovery" in focus) or ("familiarization" in focus) or ("familiarisation" in focus), \
            f"K1 Jan week1 focus does not mention Tool Discovery/Familiarization: '{w1.get('week_focus')}'"

    def test_pre_nursery_january(self, session, tokens):
        r = session.get(f"{API}/curriculum/pre_nursery/January", headers=_auth(tokens["admin"]))
        assert r.status_code == 200
        d = r.json()
        assert d["theme"].strip().lower() == "weather watch", d["theme"]
        assert d.get("value", "").strip().lower() == "bravery", d.get("value")

    def test_nursery_january_seasons(self, session, tokens):
        r = session.get(f"{API}/curriculum/nursery/January", headers=_auth(tokens["admin"]))
        assert r.status_code == 200
        d = r.json()
        assert "seasons" in d["theme"].strip().lower(), d["theme"]

    def test_k2_january_simple_machines(self, session, tokens):
        r = session.get(f"{API}/curriculum/k2/January", headers=_auth(tokens["admin"]))
        assert r.status_code == 200
        d = r.json()
        assert d["theme"].strip().lower() == "simple machines", d["theme"]

    def test_k2_october_earth_resources(self, session, tokens):
        r = session.get(f"{API}/curriculum/k2/October", headers=_auth(tokens["admin"]))
        assert r.status_code == 200
        d = r.json()
        assert "earth" in d["theme"].lower() and "resource" in d["theme"].lower(), d["theme"]
        assert d.get("value", "").strip().lower() == "honesty", d.get("value")
        assert (d.get("literacy_skills") or "").strip(), "K2 October literacy_skills empty"


# ---------------- Structural rules (Hindi Tue/Thu, MYSTERY BOX, STEM/Show&Tell) ----------------

class TestStructuralRules:
    @pytest.fixture(scope="class")
    def k1_january(self, session, tokens):
        r = session.get(f"{API}/curriculum/k1/January", headers=_auth(tokens["admin"]))
        assert r.status_code == 200
        return r.json()

    def test_k1_tue_thu_hindi(self, k1_january):
        for w in k1_january["weeks"]:
            for d in w["days"]:
                if d["day_name"] in ("Tuesday", "Thursday"):
                    lit = " ".join(b["instructions"] for b in d["blocks"] if b.get("tag") in ("literacy", "hindi"))
                    assert "HINDI LITERACY" in lit, f"K1 W{w['week_number']} {d['day_name']} missing HINDI LITERACY"

    def test_k2_tue_thu_hindi(self, session, tokens):
        r = session.get(f"{API}/curriculum/k2/February", headers=_auth(tokens["admin"]))
        assert r.status_code == 200
        doc = r.json()
        for w in doc["weeks"]:
            for d in w["days"]:
                if d["day_name"] in ("Tuesday", "Thursday"):
                    lit = " ".join(b["instructions"] for b in d["blocks"] if b.get("tag") in ("literacy", "hindi"))
                    assert "HINDI LITERACY" in lit

    def test_monday_mystery_box(self, k1_january):
        for w in k1_january["weeks"]:
            mon = next(d for d in w["days"] if d["day_name"] == "Monday")
            circle = next(b for b in mon["blocks"] if b.get("tag") == "circle")
            assert "MYSTERY BOX" in circle["instructions"], f"Missing MYSTERY BOX on W{w['week_number']} Monday"

    def test_thursday_last_block_show_tell(self, k1_january):
        for w in k1_january["weeks"]:
            thu = next(d for d in w["days"] if d["day_name"] == "Thursday")
            last = thu["blocks"][-1]
            assert "Show & Tell" in last["title"], f"Thu last block title: {last['title']}"

    def test_friday_last_block_stem(self, k1_january):
        for w in k1_january["weeks"]:
            fri = next(d for d in w["days"] if d["day_name"] == "Friday")
            last = fri["blocks"][-1]
            assert "STEM Time" in last["title"], f"Fri last block title: {last['title']}"


# ---------------- PUT curriculum preserves edits ----------------

class TestEditCurriculum:
    def test_put_k1_january_preserves(self, session, tokens):
        # GET current
        r = session.get(f"{API}/curriculum/k1/January", headers=_auth(tokens["admin"]))
        assert r.status_code == 200
        original = r.json()

        # Edit unit_overview with a marker
        edited = dict(original)
        marker = "TEST_MARKER_ITERATION2 — editable content check."
        edited["unit_overview"] = marker
        put = session.put(
            f"{API}/curriculum/k1/January",
            headers=_auth(tokens["admin"]),
            json={"curriculum": edited},
        )
        assert put.status_code == 200, put.text

        # Verify persisted
        r2 = session.get(f"{API}/curriculum/k1/January", headers=_auth(tokens["admin"]))
        assert r2.status_code == 200
        assert r2.json()["unit_overview"] == marker

        # Restore by reseed
        rs = session.post(f"{API}/admin/reseed", headers=_auth(tokens["admin"]))
        assert rs.status_code == 200

        # Verify original theme still there after reseed
        r3 = session.get(f"{API}/curriculum/k1/January", headers=_auth(tokens["admin"]))
        assert r3.status_code == 200
        assert r3.json()["theme"].strip().lower() == "machines & tools"


# ---------------- Active month switch ----------------

class TestActiveMonth:
    def test_switch_k2_to_october_and_restore(self, session, tokens):
        # Switch admin -> K2 active month October
        r = session.put(
            f"{API}/config/active-month",
            headers=_auth(tokens["admin"]),
            json={"class_id": "k2", "month": "October"},
        )
        assert r.status_code == 200

        # K2 teacher sees October
        r2 = session.get(f"{API}/curriculum/active", headers=_auth(tokens["k2"]))
        assert r2.status_code == 200
        d = r2.json()
        assert d["month"] == "October"
        assert "earth" in d["theme"].lower()

        # Restore to January
        r3 = session.put(
            f"{API}/config/active-month",
            headers=_auth(tokens["admin"]),
            json={"class_id": "k2", "month": "January"},
        )
        assert r3.status_code == 200

        r4 = session.get(f"{API}/curriculum/active", headers=_auth(tokens["k2"]))
        assert r4.status_code == 200
        assert r4.json()["month"] == "January"


# ---------------- Excel download ----------------

class TestExcel:
    def test_excel_admin_ok(self, session, tokens):
        r = session.get(f"{API}/curriculum/k1/January/excel", headers=_auth(tokens["admin"]))
        assert r.status_code == 200
        assert "spreadsheetml" in r.headers.get("Content-Type", "")
        assert len(r.content) > 5000, f"Excel size {len(r.content)} <= 5KB"

    def test_excel_teacher_forbidden(self, session, tokens):
        r = session.get(f"{API}/curriculum/k1/January/excel", headers=_auth(tokens["k1"]))
        assert r.status_code == 403
