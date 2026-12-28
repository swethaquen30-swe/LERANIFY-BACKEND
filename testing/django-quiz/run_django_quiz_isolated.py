#!/usr/bin/env python3
"""Isolated Django AI Quiz test runner (in-memory SQLite ONLY).

STRICT SAFETY:
- NEVER connects to, reads, or writes MySQL `learnify_db`.
- NEVER modifies any file in C:\\Users\\sweth\\Documents\\django\\learnify_backend.
- Overrides DATABASES['default'] in-process to sqlite3 ':memory:' before Django setup.
- Uses 100% synthetic test questions inside RAM only.
"""

from __future__ import annotations

import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

DJANGO_DIR = Path(r"C:\Users\sweth\Documents\django\learnify_backend")
OUT_JSON = Path(r"C:\xampp\htdocs\Learnify\testing\documentation\report_generator\output\django_quiz_isolated_results.json")

sys.path.insert(0, str(DJANGO_DIR))
os.environ["DJANGO_SETTINGS_MODULE"] = "learnify_backend.settings"
os.environ.pop("OPENAI_API_KEY", None)  # Force deterministic mode; never call external paid APIs

import django  # noqa: E402
from django.conf import settings  # noqa: E402

# Override DB BEFORE django.setup() so MySQL learnify_db is NEVER touched
settings.DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": ":memory:",
    }
}
django.setup()

from django.core.management import call_command  # noqa: E402
from rest_framework.test import APIClient  # noqa: E402
from quiz.models import Question, Quiz, QuizQuestion, QuizResult  # noqa: E402


def _rec(name: str, status: str, detail: str, related_ids: list[str]) -> dict:
    return {
        "test": name,
        "status": status,
        "detail": detail,
        "related_ids": related_ids,
    }


def main() -> None:
    call_command("migrate", verbosity=0, interactive=False)

    # Seed 100% synthetic questions (6 Physics Easy, 3 Math Easy to test <5 bug)
    for i in range(1, 7):
        Question.objects.create(
            subject="Physics",
            difficulty="Easy",
            question=f"Synthetic Physics Q{i}?",
            option_a=f"PA{i}",
            option_b=f"PB{i}",
            option_c=f"PC{i}",
            option_d=f"PD{i}",
            correct_answer="A" if i % 2 == 1 else "B",
        )
    for i in range(1, 4):
        Question.objects.create(
            subject="Mathematics",
            difficulty="Easy",
            question=f"Synthetic Math Q{i}?",
            option_a=f"MA{i}",
            option_b=f"MB{i}",
            option_c=f"MC{i}",
            option_d=f"MD{i}",
            correct_answer="C",
        )

    client = APIClient()
    tests: list[dict] = []

    # 1. Subjects listing
    r = client.get("/api/quiz/subjects/")
    data = r.json()
    ok_subj = (
        r.status_code == 200
        and data.get("success") is True
        and data.get("ai_ready") is False
        and len(data.get("subjects", [])) == 2
    )
    tests.append(_rec(
        "GET /api/quiz/subjects/ returns seeded subjects & ai_ready=false",
        "Passed" if ok_subj else "Failed",
        f"HTTP {r.status_code}, subjects={[s.get('display') for s in data.get('subjects', [])]}, ai_ready={data.get('ai_ready')}",
        ["WEB-259", "MOB-259"],
    ))

    # 2. Subjects min_count=5 filter
    r_min = client.get("/api/quiz/subjects/?min_count=5")
    d_min = r_min.json()
    ok_min = r_min.status_code == 200 and len(d_min.get("subjects", [])) == 1 and d_min["subjects"][0]["display"] == "Physics"
    tests.append(_rec(
        "GET /api/quiz/subjects/?min_count=5 filters out subjects with <5 questions",
        "Passed" if ok_min else "Failed",
        f"HTTP {r_min.status_code}, subjects={d_min.get('subjects')}",
        ["WEB-278"],
    ))

    # 3. Start quiz (POST) -> 5 unique questions, 4 non-empty options each, persisted
    r_start = client.post("/api/quiz/start/", {"subject": "Physics", "difficulty": "Easy"}, format="json")
    d_start = r_start.json()
    qs = d_start.get("questions", [])
    qids = [q.get("id") for q in qs]
    four_opts = all(all(bool(q.get(k)) for k in ("option_a", "option_b", "option_c", "option_d")) for q in qs)
    ok_start = (
        r_start.status_code == 200
        and d_start.get("success") is True
        and bool(d_start.get("quiz_id"))
        and len(qs) == 5
        and len(set(qids)) == 5
        and four_opts
        and Quiz.objects.filter(quiz_id=d_start.get("quiz_id")).exists()
        and QuizQuestion.objects.filter(quiz__quiz_id=d_start.get("quiz_id")).count() == 5
    )
    tests.append(_rec(
        "POST /api/quiz/start/ creates persisted quiz with 5 unique questions & 4 options",
        "Passed" if ok_start else "Failed",
        f"HTTP {r_start.status_code}, count={len(qs)}, unique_ids={len(set(qids))}, four_opts={four_opts}, db_qq={QuizQuestion.objects.count()}",
        ["WEB-268", "WEB-269", "WEB-270", "WEB-271", "MOB-268"],
    ))

    # 4. Submit quiz (mixed score) -> deterministic grading + QuizResult persistence
    quiz_id = d_start["quiz_id"]
    answer_map = {}
    expected_score = 0
    for q in qs:
        real_q = Question.objects.get(id=q["id"])
        # Get first 3 right, last 2 wrong
        if expected_score < 3:
            answer_map[str(q["id"])] = real_q.correct_answer
            expected_score += 1
        else:
            answer_map[str(q["id"])] = "D"
    r_sub = client.post("/api/quiz/submit/", {"quiz_id": quiz_id, "answers": answer_map}, format="json")
    d_sub = r_sub.json()
    expected_pct = round((expected_score / 5) * 100, 2)
    db_res = QuizResult.objects.filter(quiz__quiz_id=quiz_id).first()
    ok_sub = (
        r_sub.status_code == 200
        and d_sub.get("success") is True
        and d_sub.get("score") == expected_score
        and d_sub.get("total") == 5
        and d_sub.get("percentage") == expected_pct
        and d_sub.get("ai_used") is False
        and len(d_sub.get("results", [])) == 5
        and db_res is not None
        and db_res.score == expected_score
    )
    tests.append(_rec(
        "POST /api/quiz/submit/ grades deterministically (3/5=60%) and persists QuizResult",
        "Passed" if ok_sub else "Failed",
        f"HTTP {r_sub.status_code}, score={d_sub.get('score')}/{d_sub.get('total')} ({d_sub.get('percentage')}%), ai_used={d_sub.get('ai_used')}, db_saved={db_res is not None}",
        ["WEB-274", "WEB-275", "MOB-274"],
    ))

    # 5. Missing params -> HTTP 400
    r_bad = client.post("/api/quiz/start/", {"subject": "", "difficulty": "Easy"}, format="json")
    tests.append(_rec(
        "POST /api/quiz/start/ with empty subject returns HTTP 400",
        "Passed" if r_bad.status_code == 400 else "Failed",
        f"HTTP {r_bad.status_code}, body={r_bad.json()}",
        ["WEB-267"],
    ))

    # 6. Invalid quiz_id -> HTTP 404
    r_404 = client.post("/api/quiz/submit/", {"quiz_id": "00000000-0000-0000-0000-000000000000", "answers": {"1": "A"}}, format="json")
    tests.append(_rec(
        "POST /api/quiz/submit/ with invalid quiz_id returns HTTP 404",
        "Passed" if r_404.status_code == 404 else "Failed",
        f"HTTP {r_404.status_code}, body={r_404.json()}",
        ["SEC-174"],
    ))

    # 7. Real bug DEF-020: <5 questions crashes with ValueError (HTTP 500) instead of HTTP 400
    try:
        r_lt5 = client.post("/api/quiz/start/", {"subject": "Mathematics", "difficulty": "Easy"}, format="json")
        tests.append(_rec(
            "DEF-020 check: <5 questions returns HTTP 400 cleanly",
            "Passed" if r_lt5.status_code == 400 else "Failed",
            f"HTTP {r_lt5.status_code}",
            ["DEF-020"],
        ))
    except Exception as exc:
        tests.append(_rec(
            "DEF-020 check: <5 questions returns HTTP 400 cleanly",
            "Failed",
            f"Unhandled exception in quiz/views.py:130: {type(exc).__name__}: {exc}",
            ["DEF-020"],
        ))

    # 8. Real bug DEF-022: duplicate submit crashes with IntegrityError
    try:
        r_dup = client.post("/api/quiz/submit/", {"quiz_id": quiz_id, "answers": answer_map}, format="json")
        tests.append(_rec(
            "DEF-022 check: duplicate submit for same quiz_id handled cleanly (HTTP 409/400)",
            "Passed" if r_dup.status_code in (400, 409) else "Failed",
            f"HTTP {r_dup.status_code}",
            ["DEF-022"],
        ))
    except Exception as exc:
        tests.append(_rec(
            "DEF-022 check: duplicate submit for same quiz_id handled cleanly (HTTP 409/400)",
            "Failed",
            f"Unhandled exception on duplicate submit: {type(exc).__name__}: {exc}",
            ["DEF-022"],
        ))

    # 9. Verify 5/5 (100%) and 0/5 (0%) scoring edge cases
    r_start2 = client.post("/api/quiz/start/", {"subject": "Physics", "difficulty": "Easy"}, format="json").json()
    perfect = {str(q["id"]): Question.objects.get(id=q["id"]).correct_answer for q in r_start2["questions"]}
    r_perf = client.post("/api/quiz/submit/", {"quiz_id": r_start2["quiz_id"], "answers": perfect}, format="json").json()
    r_start3 = client.post("/api/quiz/start/", {"subject": "Physics", "difficulty": "Easy"}, format="json").json()
    zero = {str(q["id"]): "Z" for q in r_start3["questions"]}
    r_zero = client.post("/api/quiz/submit/", {"quiz_id": r_start3["quiz_id"], "answers": zero}, format="json").json()
    ok_edges = (r_perf.get("percentage") == 100.0 and r_perf.get("score") == 5 and r_zero.get("percentage") == 0.0 and r_zero.get("score") == 0)
    tests.append(_rec(
        "Score calculation edge cases (5/5=100%, 0/5=0%)",
        "Passed" if ok_edges else "Failed",
        f"perfect={r_perf.get('score')}/{r_perf.get('total')} ({r_perf.get('percentage')}%), zero={r_zero.get('score')}/{r_zero.get('total')} ({r_zero.get('percentage')}%)",
        ["WEB-275"],
    ))

    # Verify DB is isolated in-memory SQLite
    summary = {
        "runner": "run_django_quiz_isolated.py",
        "database_used": "sqlite3 :memory: (MySQL learnify_db NOT touched)",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "total": len(tests),
        "passed": sum(1 for t in tests if t["status"] == "Passed"),
        "failed": sum(1 for t in tests if t["status"] == "Failed"),
        "tests": tests,
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"Django isolated suite: {summary['passed']}/{summary['total']} Passed, {summary['failed']} Failed -> {OUT_JSON}")
    for t in tests:
        print(f"  [{t['status']}] {t['test']} :: {t['detail']}")


if __name__ == "__main__":
    main()
