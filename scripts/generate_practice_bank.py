#!/usr/bin/env python3
"""Build site/js/practice-question-bank.js from lecture HTML Q&A panels."""
from __future__ import annotations

import json
import random
import re
from collections import defaultdict
from html import unescape
from pathlib import Path

SITE = Path("site")
TOPICS_DIR = SITE / "topics"
OUT = SITE / "js" / "practice-question-bank.js"

TOPIC_NAMES = {
    "cardiovascular-and-resp": "Cardiovascular & Resp",
    "dermatology": "Dermatology",
    "endocrinology": "Endocrinology",
    "gastroenterology": "Gastroenterology",
    "msk-and-rheumatology": "MSK & Rheumatology",
    "neurology-and-neuroscience": "Neurology & Neuroscience",
    "psychiatry": "Psychiatry",
    "urology-and-renal": "Urology & Renal",
}

QA_RE = re.compile(r'<div class="qa"><h3>(.*?)</h3>(.*?)</div>', re.S)
TAG_RE = re.compile(r"<[^>]+>")
SPACE_RE = re.compile(r"\s+")
MISSING = "Answer not present"


def strip_html(text: str) -> str:
    text = unescape(TAG_RE.sub(" ", text))
    return SPACE_RE.sub(" ", text).strip()


def extract_list_items(body: str) -> list[str]:
    # Top-level <li> text only (ignore nested <ul> contents for the main bullet)
    items = []
    for m in re.finditer(r"<li>(.*?)(?:</li>|<ul>)", body, re.S):
        item = strip_html(m.group(1))
        if item:
            items.append(item)
    return items


def flatten_answer(body: str) -> str | None:
    if "missing-answer" in body or MISSING in body:
        return None
    items = extract_list_items(body)
    if items:
        return " | ".join(items)
    plain = strip_html(body)
    return plain or None


def word_count(text: str) -> int:
    return len(text.split()) if text.strip() else 0


def lecture_title_from_html(html: str, fallback: str) -> str:
    m = re.search(r'<h1 class="page-title">(.*?)</h1>', html, re.S)
    if m:
        return strip_html(m.group(1))
    return fallback


def classify(question: str, answer: str, bullets: list[str]) -> str:
    words = word_count(answer)
    q = question.strip()
    if words <= 4 and len(bullets) <= 1:
        return "vsaq"
    saq_starters = (
        "Describe ",
        "Explain ",
        "Discuss ",
        "Outline ",
        "Compare ",
        "Contrast ",
        "Summarise ",
        "Summarize ",
    )
    if (
        len(bullets) >= 2
        or words >= 35
        or any(q.startswith(s) for s in saq_starters)
        or answer.count("|") >= 2
    ):
        return "saq"
    return "sba"


def option_text(answer: str, limit: int = 220) -> str:
    text = answer.strip()
    if len(text) <= limit:
        return text
    cut = text[: limit - 1].rsplit(" ", 1)[0]
    return cut + "…"


def build_sba(pool: list[dict], rng: random.Random) -> list[dict]:
    """Attach 3 distractors drawn from other answers in the same topic."""
    answers = [p["a"] for p in pool]
    out = []
    for item in pool:
        correct = option_text(item["a"])
        distractors: list[str] = []
        candidates = [option_text(a) for a in answers if a != item["a"]]
        rng.shuffle(candidates)
        for cand in candidates:
            if cand == correct:
                continue
            if cand in distractors:
                continue
            # Prefer similar-ish length distractors
            if abs(len(cand) - len(correct)) > 180 and distractors:
                continue
            distractors.append(cand)
            if len(distractors) == 3:
                break
        if len(distractors) < 3:
            continue  # not enough unique distractors
        options = distractors + [correct]
        rng.shuffle(options)
        out.append(
            {
                "q": item["q"],
                "a": correct,
                "lecture": item["lecture"],
                "options": options,
            }
        )
    return out


def parse_topic(topic_id: str) -> dict[str, list]:
    topic_dir = TOPICS_DIR / topic_id
    buckets: dict[str, list] = {"sba": [], "vsaq": [], "saq": []}
    sba_raw: list[dict] = []

    for path in sorted(topic_dir.glob("*.html")):
        if path.name == "index.html":
            continue
        html = path.read_text(encoding="utf-8")
        lecture = lecture_title_from_html(html, path.stem.replace("-", " ").title())
        for m in QA_RE.finditer(html):
            q = strip_html(m.group(1))
            body = m.group(2)
            answer = flatten_answer(body)
            if not q or not answer:
                continue
            bullets = extract_list_items(body)
            kind = classify(q, answer, bullets)
            record = {"q": q, "a": answer, "lecture": lecture}
            if kind == "vsaq":
                # Keep model answer short for marking
                short = answer.split("|")[0].strip()
                if word_count(short) > 4:
                    short = " ".join(short.split()[:4])
                buckets["vsaq"].append({"q": q, "a": short, "lecture": lecture})
            elif kind == "saq":
                buckets["saq"].append(record)
            else:
                sba_raw.append(record)

    rng = random.Random(f"brs-{topic_id}")
    buckets["sba"] = build_sba(sba_raw, rng)
    return buckets


def main() -> None:
    topics_meta = []
    questions: dict[str, dict] = {}

    for topic_id, name in TOPIC_NAMES.items():
        if not (TOPICS_DIR / topic_id).is_dir():
            continue
        buckets = parse_topic(topic_id)
        counts = {k: len(v) for k, v in buckets.items()}
        if sum(counts.values()) == 0:
            continue
        topics_meta.append({"id": topic_id, "name": name, "counts": counts})
        questions[topic_id] = buckets
        print(f"{topic_id}: SBA {counts['sba']} · VSAQ {counts['vsaq']} · SAQ {counts['saq']}")

    bank = {"topics": topics_meta, "questions": questions}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(
        "window.BRS_QUESTION_BANK = "
        + json.dumps(bank, ensure_ascii=False, separators=(",", ":"))
        + ";\n",
        encoding="utf-8",
    )
    total = sum(sum(t["counts"].values()) for t in topics_meta)
    print(f"Wrote {OUT} ({total} questions across {len(topics_meta)} topics)")


if __name__ == "__main__":
    main()
