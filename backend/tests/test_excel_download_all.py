"""
Iteration 3 — Excel download regression after ASCII-control sanitizer fix in excel_gen.py.

Covers:
- All 40 (class,month) combos download as valid .xlsx (200, ZIP magic, >5KB)
- Previously failing combos explicitly verified
- Teacher token still 403 on excel endpoint (RBAC)
- No regression: /api/config, /api/curriculum/active (teacher), /api/admin/reseed
"""
import os
import pytest
import requests

# Read from frontend/.env if not in process env (pytest doesn't inherit REACT_APP_*)
def _load_backend_url():
    env = os.environ.get("REACT_APP_BACKEND_URL")
    if env:
        return env.rstrip("/")
    for path in ("/app/frontend/.env",):
        try:
            with open(path) as f:
                for line in f:
                    if line.startswith("REACT_APP_BACKEND_URL="):
                        return line.split("=", 1)[1].strip().rstrip("/")
        except FileNotFoundError:
            pass
    raise RuntimeError("REACT_APP_BACKEND_URL not set")

BASE_URL = _load_backend_url()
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

PREVIOUSLY_FAILING = [
    ("pre_nursery", "February"),
    ("pre_nursery", "September"),
    ("pre_nursery", "November"),
    ("pre_nursery", "December"),
    ("nursery", "March"),
]

XLSX_CT = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"


# ---------------- Fixtures ----------------

@pytest.fixture(scope="session")
def session():
    s = requests.Session()
    s.headers.update({"Content-Type": "application/json"})
    return s


@pytest.fixture(scope="session")
def tokens(session):
    result = {}
    for role, pw in CREDENTIALS.items():
        r = session.post(f"{API}/auth/login", json={"password": pw})
        if r.status_code == 200:
            result[role] = r.json()["token"]
        else:
            pytest.fail(f"Login failed for {role}: {r.status_code} {r.text}")
    return result


def _auth(token):
    return {"Authorization": f"Bearer {token}"}


# ---------------- Sanity: no-regression endpoints ----------------

class TestNoRegression:
    def test_config_ok(self, session, tokens):
        r = session.get(f"{API}/config", headers=_auth(tokens["admin"]))
        assert r.status_code == 200, r.text
        data = r.json()
        assert "classes" in data and "months" in data
        assert isinstance(data["classes"], list) and len(data["classes"]) == 4

    def test_teacher_curriculum_active(self, session, tokens):
        # Teacher /curriculum/active still works
        r = session.get(f"{API}/curriculum/active", headers=_auth(tokens["k1"]))
        assert r.status_code == 200, r.text
        d = r.json()
        assert d.get("class_id") == "k1"
        assert d.get("month")

    def test_admin_reseed_ok(self, session, tokens):
        r = session.post(f"{API}/admin/reseed", headers=_auth(tokens["admin"]))
        assert r.status_code == 200, r.text
        assert r.json().get("ok") is True
        assert r.json().get("count") == 40


# ---------------- RBAC on excel endpoint ----------------

class TestExcelRBAC:
    @pytest.mark.parametrize("role", ["pre_nursery", "nursery", "k1", "k2"])
    def test_teacher_forbidden(self, session, tokens, role):
        r = session.get(f"{API}/curriculum/k1/January/excel",
                        headers=_auth(tokens[role]))
        assert r.status_code == 403, f"{role} should be 403 got {r.status_code}"


# ---------------- Previously failing combos (explicit) ----------------

class TestPreviouslyFailingCombos:
    @pytest.mark.parametrize("cls,month", PREVIOUSLY_FAILING)
    def test_download_ok(self, session, tokens, cls, month):
        r = session.get(f"{API}/curriculum/{cls}/{month}/excel",
                        headers=_auth(tokens["admin"]))
        assert r.status_code == 200, f"{cls}/{month}: {r.status_code} body={r.text[:200]}"
        ct = r.headers.get("Content-Type", "")
        assert XLSX_CT in ct, f"{cls}/{month}: content-type={ct}"
        assert len(r.content) > 5000, f"{cls}/{month}: size={len(r.content)}"
        # ZIP magic bytes (PK\x03\x04)
        assert r.content[:2] == b"PK", f"{cls}/{month}: magic={r.content[:4]!r}"


# ---------------- All 40 combos ----------------

class TestAll40Combos:
    def test_all_40_download_ok(self, session, tokens):
        failures = []
        for cid in CLASSES:
            for m in MONTHS:
                try:
                    r = session.get(f"{API}/curriculum/{cid}/{m}/excel",
                                    headers=_auth(tokens["admin"]),
                                    timeout=30)
                except Exception as e:
                    failures.append(f"{cid}/{m}: exception {e}")
                    continue
                if r.status_code != 200:
                    failures.append(f"{cid}/{m}: HTTP {r.status_code} body={r.text[:150]}")
                    continue
                ct = r.headers.get("Content-Type", "")
                if XLSX_CT not in ct:
                    failures.append(f"{cid}/{m}: bad content-type '{ct}'")
                    continue
                if len(r.content) <= 5000:
                    failures.append(f"{cid}/{m}: size={len(r.content)} <= 5KB")
                    continue
                if r.content[:2] != b"PK":
                    failures.append(f"{cid}/{m}: bad ZIP magic {r.content[:4]!r}")
        assert not failures, "Failures:\n  " + "\n  ".join(failures)
