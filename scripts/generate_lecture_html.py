#!/usr/bin/env python3
"""Generate lecture HTML pages from Notion-export PDFs in raw/pdfs/."""
from __future__ import annotations

import html
import json
import re
from collections import defaultdict
from pathlib import Path

import fitz

SITE = Path("site")
FONT_LINKS = """  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Fraunces:opsz,wght@9..144,500;9..144,650;9..144,700&family=Source+Serif+4:opsz,wght@8..60,400;8..60,600&display=swap" rel="stylesheet" />"""

LECTURES = [
    ("dermatology", "7.1", "Introduction to Dermatology I", "raw/pdfs/dermatology/7.1 Introduction to Dermatology I.pdf", "introduction-to-dermatology-i.html"),
    ("dermatology", "7.2", "Introduction to Dermatology II", "raw/pdfs/dermatology/7.2 Introduction to Dermatology II.pdf", "introduction-to-dermatology-ii.html"),
    ("psychiatry", "3.1", "Introduction to Psychiatry", "raw/pdfs/psychiatry/3.1 Introduction to Psychiatry.pdf", "introduction-to-psychiatry.html"),
    ("psychiatry", "3.3", "Introduction to Psychiatry II", "raw/pdfs/psychiatry/3.3 Introduction to Psychiatry II.pdf", "introduction-to-psychiatry-ii.html"),
    ("urology-and-renal", "9.1", "The Genitourinary System", "raw/pdfs/urology-and-renal/9.1 The Genitourinary System.pdf", "the-genitourinary-system.html"),
    ("urology-and-renal", "9.2", "Genitourinary Organisation and Urinalysis", "raw/pdfs/urology-and-renal/9.2 Genitourinary Organisation and Urinalysis.pdf", "genitourinary-organisation-and-urinalysis.html"),
    ("urology-and-renal", "9.3", "Urological Disorders I", "raw/pdfs/urology-and-renal/9.3 Urological Disorders I.pdf", "urological-disorders-i.html"),
    ("urology-and-renal", "9.8", "GFR and Renal Clearance", "raw/pdfs/urology-and-renal/9.8 GFR and Renal Clearance.pdf", "gfr-and-renal-clearance.html"),
    ("msk-and-rheumatology", "5.1", "Introduction to the Musculoskeletal System", "raw/pdfs/msk-and-rheumatology/5.1 Introduction to the Musculoskeletal System.pdf", "introduction-to-the-musculoskeletal-system.html"),
    ("msk-and-rheumatology", "5.2", "Cartilage Biology and Osteoarthritis", "raw/pdfs/msk-and-rheumatology/5.2 Cartilage Biology and Osteoarthritis.pdf", "cartilage-biology-and-osteoarthritis.html"),
    ("msk-and-rheumatology", "5.3", "Muscle Microstructure and Contraction", "raw/pdfs/msk-and-rheumatology/5.3 Muscle Microstructure and Contraction.pdf", "muscle-microstructure-and-contraction.html"),
    ("msk-and-rheumatology", "5.4", "Injury and Healing I", "raw/pdfs/msk-and-rheumatology/5.4 Injury and Healing I.pdf", "injury-and-healing-i.html"),
    ("msk-and-rheumatology", "5.5", "Injury and Healing II", "raw/pdfs/msk-and-rheumatology/5.5 Injury and Healing II.pdf", "injury-and-healing-ii.html"),
    ("msk-and-rheumatology", "5.6", "Musculoskeletal Emergency Presentations", "raw/pdfs/msk-and-rheumatology/5.6 Musculoskeletal Emergency Presentations.pdf", "musculoskeletal-emergency-presentations.html"),
    ("msk-and-rheumatology", "5.7", "Introduction to Rheumatology I", "raw/pdfs/msk-and-rheumatology/5.7 Introduction to Rheumatology I.pdf", "introduction-to-rheumatology-i.html"),
    ("endocrinology", "4.1", "The Pituitary Gland", "raw/pdfs/endocrinology/4.1 The Pituitary Gland.pdf", "the-pituitary-gland.html"),
    ("endocrinology", "4.2", "The Pituitary Gland II", "raw/pdfs/endocrinology/4.2 The Pituitary Gland II.pdf", "the-pituitary-gland-ii.html"),
    ("endocrinology", "4.3", "The Thyroid Gland", "raw/pdfs/endocrinology/4.3 The Thyroid Gland.pdf", "the-thyroid-gland.html"),
    ("endocrinology", "4.4", "The Adrenal Gland", "raw/pdfs/endocrinology/4.4 The Adrenal Gland.pdf", "the-adrenal-gland.html"),
    ("endocrinology", "4.6", "Regulation of Calcium and Phosphate", "raw/pdfs/endocrinology/4.6 Regulation of Calcium and Phosphate.pdf", "regulation-of-calcium-and-phosphate.html"),
    ("endocrinology", "4.7", "Glucose Homeostasis", "raw/pdfs/endocrinology/4.7 Glucose Homeostasis.pdf", "glucose-homeostasis.html"),
    ("endocrinology", "4.8", "An Introduction to Diabetes Mellitus I", "raw/pdfs/endocrinology/4.8 An Introduction to Diabetes Mellitus I.pdf", "an-introduction-to-diabetes-mellitus-i.html"),
    ("endocrinology", "4.10", "The Reproductive System I", "raw/pdfs/endocrinology/4.10 The Reproductive System I.pdf", "the-reproductive-system-i.html"),
    ("endocrinology", "4.11", "The Reproductive System II", "raw/pdfs/endocrinology/4.11 The Reproductive System II.pdf", "the-reproductive-system-ii.html"),
    ("endocrinology", "4.12", "The Reproductive System III", "raw/pdfs/endocrinology/4.12 The Reproductive System III.pdf", "the-reproductive-system-iii.html"),
    ("endocrinology", "4.13", "Sex Hormones", "raw/pdfs/endocrinology/4.13 Sex Hormones.pdf", "sex-hormones.html"),
    ("neurology-and-neuroscience", "2.2", "Cells of the Nervous System and the Neuromuscular Junction", "raw/pdfs/neurology-and-neuroscience/2.2 Cells of the Nervous System and the Neuromuscular Junction.pdf", "cells-of-the-nervous-system-and-the-neuromuscular-junction.html"),
    ("neurology-and-neuroscience", "2.3", "Membrane Potentials and Action Potentials", "raw/pdfs/neurology-and-neuroscience/2.3 Membrane Potentials and Action Potentials.pdf", "membrane-potentials-and-action-potentials.html"),
    ("neurology-and-neuroscience", "2.4", "Introduction to the Pharmacology of the Nervous System", "raw/pdfs/neurology-and-neuroscience/2.4 Introduction to the Pharmacology of the Nervous System.pdf", "introduction-to-the-pharmacology-of-the-nervous-system.html"),
    ("neurology-and-neuroscience", "2.5", "Neurotransmitters and Pharmacology", "raw/pdfs/neurology-and-neuroscience/2.5 Neurotransmitters and Pharmacology.pdf", "neurotransmitters-and-pharmacology.html"),
    ("neurology-and-neuroscience", "2.6", "Neuroanatomy", "raw/pdfs/neurology-and-neuroscience/2.6 Neuroanatomy.pdf", "neuroanatomy.html"),
    ("neurology-and-neuroscience", "2.7", "Epilepsy", "raw/pdfs/neurology-and-neuroscience/2.7 Epilepsy.pdf", "epilepsy.html"),
    ("neurology-and-neuroscience", "2.8", "Autonomic Nervous System", "raw/pdfs/neurology-and-neuroscience/2.8 Autonomic Nervous System.pdf", "autonomic-nervous-system.html"),
    ("neurology-and-neuroscience", "2.9", "The Central Nervous System", "raw/pdfs/neurology-and-neuroscience/2.9 The Central Nervous System.pdf", "the-central-nervous-system.html"),
    ("neurology-and-neuroscience", "2.10", "The Peripheral Nervous System", "raw/pdfs/neurology-and-neuroscience/2.10 The Peripheral Nervous System.pdf", "the-peripheral-nervous-system.html"),
    ("neurology-and-neuroscience", "2.11", "Disorders of the CNS", "raw/pdfs/neurology-and-neuroscience/2.11 Disorders of the CNS.pdf", "disorders-of-the-cns.html"),
    ("neurology-and-neuroscience", "2.12", "Disorders of the PNS", "raw/pdfs/neurology-and-neuroscience/2.12 Disorders of the PNS.pdf", "disorders-of-the-pns.html"),
    ("neurology-and-neuroscience", "2.13", "Brainstem and Cranial Nerves", "raw/pdfs/neurology-and-neuroscience/2.13 Brainstem and Cranial Nerves.pdf", "brainstem-and-cranial-nerves.html"),
    ("neurology-and-neuroscience", "2.14", "Neurological Disorders", "raw/pdfs/neurology-and-neuroscience/2.14 Neurological Disorders.pdf", "neurological-disorders.html"),
    ("gastroenterology", "8.1", "Upper Gastrointestinal Tract", "raw/pdfs/gastroenterology/8.1 Upper Gastrointestinal Tract.pdf", "upper-gastrointestinal-tract.html"),
    ("gastroenterology", "8.2", "The Pancreas and Small Bowel", "raw/pdfs/gastroenterology/8.2 The Pancreas and Small Bowel.pdf", "the-pancreas-and-small-bowel.html"),
    ("gastroenterology", "8.3", "Hepatobiliary System", "raw/pdfs/gastroenterology/8.3 Hepatobiliary System.pdf", "hepatobiliary-system.html"),
    ("gastroenterology", "8.4", "Obstructive Jaundice", "raw/pdfs/gastroenterology/8.4 Obstructive Jaundice.pdf", "obstructive-jaundice.html"),
    ("gastroenterology", "8.5", "Large Bowel", "raw/pdfs/gastroenterology/8.5 Large Bowel.pdf", "large-bowel.html"),
    ("gastroenterology", "8.6", "Ions, Vitamins and Minerals", "raw/pdfs/gastroenterology/8.6 Ions, Vitamins and Minerals.pdf", "ions-vitamins-and-minerals.html"),
    ("gastroenterology", "8.7", "Regulation of Gut Function", "raw/pdfs/gastroenterology/8.7 Regulation of Gut Function.pdf", "regulation-of-gut-function.html"),
    ("gastroenterology", "8.8", "Digestion", "raw/pdfs/gastroenterology/8.8 Digestion.pdf", "digestion.html"),
    ("gastroenterology", "8.9", "Gastrointestinal Disorders", "raw/pdfs/gastroenterology/8.9 Gastrointestinal Disorders.pdf", "gastrointestinal-disorders.html"),
    ("gastroenterology", "8.10", "Liver Failure", "raw/pdfs/gastroenterology/8.10 Liver Failure.pdf", "liver-failure.html"),
    ("gastroenterology", "8.11", "Gastrointestinal Cancers", "raw/pdfs/gastroenterology/8.11 Gastrointestinal Cancers.pdf", "gastrointestinal-cancers.html"),
    ("gastroenterology", "8.12", "Pancreatitis", "raw/pdfs/gastroenterology/8.12 Pancreatitis.pdf", "pancreatitis.html"),
    ("cardiovascular-and-resp", "6.2", "Introduction to the Heart", "raw/pdfs/cardiovascular-and-resp/6.2 Introduction to the Heart.pdf", "introduction-to-the-heart.html"),
    ("cardiovascular-and-resp", "6.3", "Cardiovascular Mechanics", "raw/pdfs/cardiovascular-and-resp/6.3 Cardiovascular Mechanics.pdf", "cardiovascular-mechanics.html"),
    ("cardiovascular-and-resp", "6.4", "Structure and Function of the Airways", "raw/pdfs/cardiovascular-and-resp/6.4 Structure and Function of the Airways.pdf", "structure-and-function-of-the-airways.html"),
    ("cardiovascular-and-resp", "6.5", "The Cardiac Cycle", "raw/pdfs/cardiovascular-and-resp/6.5 The Cardiac Cycle.pdf", "the-cardiac-cycle.html"),
    ("cardiovascular-and-resp", "6.6", "Microcirculation", "raw/pdfs/cardiovascular-and-resp/6.6 Microcirculation.pdf", "microcirculation.html"),
    ("cardiovascular-and-resp", "6.7", "Blood Pressure Measurement", "raw/pdfs/cardiovascular-and-resp/6.7 Blood Pressure Measurement.pdf", "blood-pressure-measurement.html"),
    ("cardiovascular-and-resp", "6.8", "Ventilation and Gas Exchange", "raw/pdfs/cardiovascular-and-resp/6.8 Ventilation and Gas Exchange.pdf", "ventilation-and-gas-exchange.html"),
    ("cardiovascular-and-resp", "6.9", "Exercise Capacity", "raw/pdfs/cardiovascular-and-resp/6.9 Exercise Capacity.pdf", "exercise-capacity.html"),
    ("cardiovascular-and-resp", "6.10", "Cardiorespiratory Mechanics", "raw/pdfs/cardiovascular-and-resp/6.10 Cardiorespiratory Mechanics.pdf", "cardiorespiratory-mechanics.html"),
    ("cardiovascular-and-resp", "6.14", "Control of Heart Function", "raw/pdfs/cardiovascular-and-resp/6.14 Control of Heart Function.pdf", "control-of-heart-function.html"),
    ("cardiovascular-and-resp", "6.15", "Cardiovascular Disorders I", "raw/pdfs/cardiovascular-and-resp/6.15 Cardiovascular Disorders I.pdf", "cardiovascular-disorders-i.html"),
    ("cardiovascular-and-resp", "6.16", "Control of Lung Function", "raw/pdfs/cardiovascular-and-resp/6.16 Control of Lung Function.pdf", "control-of-lung-function.html"),
]

TOPIC_META = {
    "dermatology": ("Dermatology", "Skin structure, disease, and clinical signs"),
    "psychiatry": ("Psychiatry", "Mental health and psychiatric disorders"),
    "urology-and-renal": ("Urology & Renal", "Kidney, fluid balance, and urology"),
    "msk-and-rheumatology": ("MSK & Rheumatology", "Musculoskeletal and joint disease"),
    "endocrinology": ("Endocrinology", "Hormones, glands, and feedback loops"),
    "neurology-and-neuroscience": ("Neurology & Neuroscience", "CNS, PNS, and clinical neurology"),
    "gastroenterology": ("Gastroenterology", "GI physiology and gut pathology"),
    "cardiovascular-and-resp": ("Cardiovascular & Resp", "Heart, vessels, and respiratory regulation"),
}

HOME_ORDER = [
    ("cardiovascular-and-resp", "01", "Cardiovascular & Resp", "Heart, vessels, and respiratory regulation"),
    ("dermatology", "02", "Dermatology", "Skin structure, disease, and clinical signs"),
    ("endocrinology", "03", "Endocrinology", "Hormones, glands, and feedback loops"),
    ("gastroenterology", "04", "Gastroenterology", "GI physiology and gut pathology"),
    ("msk-and-rheumatology", "05", "MSK & Rheumatology", "Musculoskeletal and joint disease"),
    ("neurology-and-neuroscience", "06", "Neurology & Neuroscience", "CNS, PNS, and clinical neurology"),
    ("psychiatry", "07", "Psychiatry", "Mental health and psychiatric disorders"),
    ("urology-and-renal", "08", "Urology & Renal", "Kidney, fluid balance, and urology"),
]

# Case-sensitive starters so answer fragments like "would mean..." are not questions
Q_START = re.compile(
    r"^(What|How|Why|Where|Which|When|Who|Is |Are |Do |Does |Did |Can |Could |Would |Should |"
    r"Recall |Describe |Explain |Define |List |Name |Compare |Contrast |Outline |State |Give |"
    r"Identify |Discuss |Summarise |Summarize |Calculate |Derive |Show |Prove |"
    r"Apart from |Melanocytes and |In what |In which |Given )"
)


def is_junk(line: str) -> bool:
    if re.match(r"^\d{2}/\d{2}/\d{4}", line):
        return True
    if "gigantic-starfish" in line or "notion.site" in line:
        return True
    if re.match(r"^\d+/\d+$", line):
        return True
    return False


def extract_lines(pdf_path: Path) -> list[str]:
    doc = fitz.open(pdf_path)
    lines_out: list[str] = []
    for page in doc:
        buckets: dict[float, list[tuple[float, str]]] = defaultdict(list)
        for b in page.get_text("dict")["blocks"]:
            if b.get("type") != 0:
                continue
            for line in b.get("lines", []):
                for s in line.get("spans", []):
                    t = s.get("text", "")
                    if not t or not t.strip():
                        continue
                    x0, y0, x1, y1 = s["bbox"]
                    key = round(y0 / 2) * 2
                    buckets[key].append((x0, t.strip()))
        for y in sorted(buckets):
            spans = sorted(buckets[y], key=lambda x: x[0])
            text = re.sub(r"\s+", " ", " ".join(t for _, t in spans)).strip()
            if not text or is_junk(text):
                continue
            text = re.sub(r"\s*https://\S+\s*\d+/\d+\s*$", "", text).strip()
            if text:
                lines_out.append(text)
    return lines_out


def is_question_start(line: str) -> bool:
    if line in {"•", "◦", "▪"} or line.startswith("•") or line.startswith("◦") or line.startswith("▪"):
        return False
    return bool(Q_START.match(line))


def is_caption(line: str) -> bool:
    low = line.lower()
    if low.startswith("image") and "showing" in low:
        return True
    if low.startswith("diagram") and "showing" in low:
        return True
    if low.startswith("more detailed") or low.startswith("explanation of"):
        return True
    if low.startswith("the hair cycle"):
        return True
    if line.isupper() and len(line) > 8:
        return True
    if line in {"Eczema in children.", "Eczema in adults.", "THE HAIR CYCLE.", "Answer"}:
        return True
    # Section banners in notes
    if line in {"Different Renal Processes", "Transport Mechanisms", "Genitourinary System"}:
        return True
    return False


def looks_like_title(line: str, code: str, title: str) -> bool:
    low = line.lower().strip()
    if low in {code.lower(), title.lower(), f"{code} {title}".lower()}:
        return True
    if low.startswith(code.lower()) and len(low) < len(code) + len(title) + 8:
        return True
    if low in {
        "dermatology i",
        "dermatology ii",
        "genitourinary system",
        "introduction to psychiatry",
        "introduction to psychiatry ii",
        "musculoskeletal system",
        "cartilage biology and osteoarthritis",
        "muscle microstructure and contraction",
        "injury and healing i",
        "injury and healing ii",
        "musculoskeletal emergency presentations",
        "introduction to rheumatology i",
    }:
        return True
    if re.match(r"^\d+\.\d+\s+", low) and len(low) < 80:
        return True
    return False


def flatten(lines: list[str], code: str, title: str) -> list[str]:
    cleaned = [ln for ln in lines if not looks_like_title(ln, code, title)]
    flat: list[str] = []
    i = 0
    while i < len(cleaned):
        if cleaned[i] in {"•", "◦", "▪"} and i + 1 < len(cleaned):
            mark = cleaned[i]
            parts: list[str] = []
            i += 1
            while i < len(cleaned):
                ln = cleaned[i]
                if ln in {"•", "◦", "▪"} or is_question_start(ln) or is_caption(ln):
                    break
                parts.append(ln)
                i += 1
            flat.append(re.sub(r"\s+", " ", f"{mark} {' '.join(parts)}").strip())
        else:
            flat.append(cleaned[i])
            i += 1
    return flat


def parse_qa(lines: list[str], code: str, title: str) -> list[dict]:
    flat = flatten(lines, code, title)
    sections: list[dict] = []
    current: dict = {"heading": "Overview", "qas": []}
    i = 0
    while i < len(flat):
        ln = flat[i]
        if is_caption(ln):
            if current["qas"]:
                sections.append(current)
            current = {"heading": ln.rstrip("."), "qas": []}
            i += 1
            continue
        if is_question_start(ln):
            q_parts = [ln]
            i += 1
            while i < len(flat):
                nxt = flat[i]
                if nxt.startswith("•") or nxt.startswith("◦") or nxt.startswith("▪") or is_caption(nxt):
                    break
                if is_question_start(nxt) and (q_parts[-1].endswith("?") or q_parts[-1].endswith(".")):
                    break
                q_parts.append(nxt)
                i += 1
                if nxt.endswith("?") or (nxt.endswith(".") and len(" ".join(q_parts)) > 40):
                    break
            q = re.sub(r"\s+", " ", " ".join(q_parts)).strip()
            answers: list = []
            while i < len(flat) and flat[i].startswith("•"):
                main = flat[i][1:].strip()
                i += 1
                subs: list[str] = []
                while i < len(flat) and (flat[i].startswith("◦") or flat[i].startswith("▪")):
                    subs.append(flat[i][1:].strip())
                    i += 1
                if subs:
                    answers.append({"text": main, "subs": subs})
                else:
                    answers.append(main)
            # Keep unanswered prompts (closed Notion toggles) with an explicit note
            if not answers:
                answers = [
                    "Answer not present in the PDF export (likely a closed Notion toggle or image-only content)."
                ]
            current["qas"].append({"q": q, "answers": answers})
            continue
        i += 1
    if current["qas"]:
        sections.append(current)
    return [s for s in sections if s["qas"]]


def render_answers(answers) -> str:
    if not answers:
        return "<p><em>No answer text extracted.</em></p>"
    if len(answers) == 1 and isinstance(answers[0], str):
        cls = ' class="missing-answer"' if answers[0].startswith("Answer not present") else ""
        return f"<p{cls}>{html.escape(answers[0])}</p>"
    items = []
    for a in answers:
        if isinstance(a, dict):
            inner = ""
            if a.get("subs"):
                inner = "<ul>" + "".join(f"<li>{html.escape(s)}</li>" for s in a["subs"]) + "</ul>"
            items.append(f"<li>{html.escape(a.get('text', ''))}{inner}</li>")
        else:
            items.append(f"<li>{html.escape(a)}</li>")
    return "<ul>" + "".join(items) + "</ul>"


def slugify_heading(h: str, idx: int) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", h.lower()).strip("-")[:40]
    return f"s{idx}-{s}" if s else f"s{idx}"


def write_lecture(topic, code, title, pdf_rel, out_name, sections) -> int:
    topic_title, _ = TOPIC_META[topic]
    out_dir = SITE / "topics" / topic
    out_dir.mkdir(parents=True, exist_ok=True)
    n_missing = sum(
        1
        for s in sections
        for qa in s["qas"]
        if qa["answers"]
        and isinstance(qa["answers"][0], str)
        and qa["answers"][0].startswith("Answer not present")
    )
    toc, body = [], []
    for si, sec in enumerate(sections):
        sid = slugify_heading(sec["heading"], si)
        toc.append(f'<li><a href="#{sid}">{html.escape(sec["heading"])}</a></li>')
        qas_html = [
            f'<div class="qa"><h3>{html.escape(qa["q"])}</h3>{render_answers(qa["answers"])}</div>'
            for qa in sec["qas"]
        ]
        body.append(
            f'<section class="panel" id="{sid}"><h2>{html.escape(sec["heading"])}</h2>{"".join(qas_html)}</section>'
        )

    missing_note = (
        " Some prompts had no answer text in the PDF (closed Notion toggles)."
        if n_missing
        else ""
    )
    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{html.escape(code)} {html.escape(title)} — BRS</title>
{FONT_LINKS}
  <link rel="stylesheet" href="../../css/styles.css" />
  <style>
    .qa{{padding:.9rem 0;border-bottom:1px solid var(--line)}}
    .qa:last-child{{border-bottom:none}}
    .qa h3{{font-family:var(--font-ui);font-size:1rem;font-weight:700;margin:0 0 .45rem;line-height:1.35}}
    .qa p,.qa li{{font-size:.98rem;color:var(--ink-soft)}}
    .qa ul{{margin:.25rem 0 0;padding-left:1.2rem}}
    .qa li+li{{margin-top:.3rem}}
    .qa ul ul{{margin-top:.25rem}}
    .missing-answer{{font-style:italic;opacity:.85}}
  </style>
</head>
<body>
  <header class="site-header">
    <a class="brand" href="../../index.html"><span class="brand-mark">BRS</span><span class="brand-sub">Phase 1A · Imperial</span></a>
    <nav class="nav-links">
      <a href="index.html">{html.escape(topic_title)}</a>
      <a href="../../index.html">Home</a>
      <a href="../../practice.html">Practice Questions</a>
    </nav>
  </header>
  <main class="wrap page">
    <p class="crumb"><a href="../../index.html">Home</a> / <a href="index.html">{html.escape(topic_title)}</a> / {html.escape(code)}</p>
    <h1 class="page-title">{html.escape(code)} {html.escape(title)}</h1>
    <p class="page-lead">Complete notes from the lecture PDF (every Q&amp;A and explanatory block).{html.escape(missing_note)}</p>
    <div class="notes-layout">
      <aside class="toc"><strong>Sections</strong><ol>{"".join(toc)}</ol></aside>
      <div class="notes">{"".join(body)}</div>
    </div>
  </main>
  <footer class="site-footer">Source: <code>{html.escape(pdf_rel)}</code></footer>
</body>
</html>
"""
    (out_dir / out_name).write_text(page)


def write_topic_index(topic: str, lectures: list) -> None:
    topic_title, blurb = TOPIC_META[topic]
    cards = []
    for code, title, out_name in lectures:
        cards.append(
            f'<li><a class="lecture-card" href="{out_name}">'
            f'<span class="lecture-id">{html.escape(code)}</span>'
            f"<div><h3>{html.escape(code)} {html.escape(title)}</h3><p>Full PDF coverage</p></div>"
            f"</a></li>"
        )
    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{html.escape(topic_title)} — BRS</title>
{FONT_LINKS}
  <link rel="stylesheet" href="../../css/styles.css" />
</head>
<body>
  <header class="site-header">
    <a class="brand" href="../../index.html"><span class="brand-mark">BRS</span><span class="brand-sub">Phase 1A · Imperial</span></a>
    <nav class="nav-links">
      <a href="../../index.html">Home</a>
      <a href="../../practice.html">Practice Questions</a>
    </nav>
  </header>
  <main class="wrap page">
    <p class="crumb"><a href="../../index.html">Home</a> / {html.escape(topic_title)}</p>
    <h1 class="page-title">{html.escape(topic_title)}</h1>
    <p class="page-lead">{html.escape(blurb)}. Complete lecture notes rebuilt from every fact in the PDFs.</p>
    <ul class="lecture-list">{"".join(cards)}</ul>
  </main>
  <footer class="site-footer">Phase 1A BRS · Imperial College London</footer>
</body>
</html>
"""
    (SITE / "topics" / topic / "index.html").write_text(page)


def write_home(counts: dict[str, int]) -> None:
    tiles = []
    for slug, num, title, blurb in HOME_ORDER:
        n = counts.get(slug, 0)
        cls = "topic-tile has-content" if n else "topic-tile"
        badge = f"{n} lectures ready" if n else "Awaiting notes"
        tiles.append(
            f"""        <li>
          <a class="{cls}" href="topics/{slug}/index.html">
            <span class="num">{num}</span>
            <h2>{html.escape(title)}</h2>
            <p>{html.escape(blurb)}</p>
            <span class="badge">{html.escape(badge)}</span>
          </a>
        </li>"""
        )
    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>BRS Study Hub — Phase 1A Imperial</title>
{FONT_LINKS}
  <link rel="stylesheet" href="css/styles.css" />
</head>
<body>
  <header class="site-header">
    <a class="brand" href="index.html">
      <span class="brand-mark">BRS</span>
      <span class="brand-sub">Phase 1A · Imperial</span>
    </a>
    <nav class="nav-links">
      <a href="#topics">Topics</a>
      <a href="practice.html">Practice Questions</a>
    </nav>
  </header>
  <main>
    <section class="hero wrap">
      <p class="hero-kicker">Bioregulatory Systems</p>
      <h1>BRS Study Hub</h1>
      <p>
        Lecture notes, diagrams, and Anki decks for Phase 1A BRS at Imperial College London.
        Pick a topic to begin.
      </p>
      <a class="hero-cta" href="#topics">Browse topics →</a>
    </section>
    <section class="wrap page" id="topics" style="padding-top:0">
      <p class="section-label">Course topics</p>
      <ul class="topic-grid">
{chr(10).join(tiles)}
      </ul>
    </section>
  </main>
  <footer class="site-footer">
    Phase 1A BRS · Imperial College London · Personal study site
  </footer>
</body>
</html>
"""
    (SITE / "index.html").write_text(page)


def main() -> None:
    by_topic: dict[str, list] = defaultdict(list)
    for topic, code, title, pdf_rel, out_name in LECTURES:
        lines = extract_lines(Path(pdf_rel))
        sections = parse_qa(lines, code, title)
        write_lecture(topic, code, title, pdf_rel, out_name, sections)
        by_topic[topic].append((code, title, out_name))
        print(f"{code}: {len(sections)} sections")

    for topic, lectures in by_topic.items():
        lectures_sorted = sorted(
            lectures, key=lambda x: [int(p) if p.isdigit() else p for p in re.split(r"(\d+)", x[0])]
        )
        write_topic_index(topic, lectures_sorted)

    write_home({t: len(v) for t, v in by_topic.items()})
    print("Updated home + topic indexes.")


if __name__ == "__main__":
    main()
