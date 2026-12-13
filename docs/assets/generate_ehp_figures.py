"""Regenerate the EHP specification figures beside this file.

The contribution model is based on v2.1 §§1.1 and 11.5; the ecosystem
context on §§1.3 and 1.5; and the Arena example on §§1.5.2, 2.3, 6.2,
8.4 and 10.5. Uses only the Python 3 standard library.
"""

from html import escape
from pathlib import Path

OUT = Path(__file__).resolve().parent
INK = "#193447"
MUTED = "#48616f"
BLUE = "#245d80"
TEAL = "#246b63"
LINE = "#8296a3"
PALE = "#f1f6fa"
GREEN = "#eaf5f1"


def text(x, y, s, size=22, color=INK, weight=400, anchor="middle"):
    return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{color}" text-anchor="{anchor}">{escape(s)}</text>'


def box(x, y, w, h, lines, sub=(), fill=PALE, stroke=BLUE):
    p = [
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="9" fill="{fill}" stroke="{stroke}" stroke-width="2"/>'
    ]
    if isinstance(lines, str):
        lines = [lines]
    total = 28 * len(lines) + 23 * len(sub) + (8 if sub else 0)
    yy = y + (h - total) / 2 + 22
    for s in lines:
        p.append(text(x + w / 2, yy, s, 24, INK, 600))
        yy += 28
    if sub:
        yy += 8
    for s in sub:
        p.append(text(x + w / 2, yy, s, 19, MUTED))
        yy += 23
    return "".join(p)


def arrow(path):
    return (
        f'<path d="{path}" fill="none" stroke="{LINE}" stroke-width="2.5" '
        'stroke-linejoin="round"  marker-end="url(#arrow)"/>'
    )


def write(name, w, h, title, desc, parts):
    s = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title desc"><title id="title">{escape(title)}</title><desc id="desc">{escape(desc)}</desc><defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="{LINE}"/></marker></defs><rect width="{w}" height="{h}" fill="white"/><g font-family="Arial, Helvetica, sans-serif">{''.join(parts)}</g></svg>"""
    (OUT / name).write_text(s, encoding="utf-8")


# 1. Independent success dimensions
p = [
    box(
        330,
        25,
        440,
        92,
        "EHP research ecosystem",
        ("Three complementary contributions",),
    )
]
for x, t, s, a, b in [
    (
        25,
        ["Framework", "development"],
        ["Contracts and reusable", "capabilities"],
        "Framework usefulness",
        "Independent composition",
    ),
    (
        385,
        ["Model and component", "development"],
        ["Scientific computations", "and implementations"],
        "Implementation fidelity",
        "Conformance to formulation",
    ),
    (
        745,
        ["Scientific", "investigation"],
        ["Controlled experiments", "and interpretable findings"],
        "Scientific knowledge",
        "Methodologically valid findings",
    ),
]:
    mid = x + 165
    p += [
        arrow(f"M550 117 V150 H{mid} V183"),
        box(x, 183, 330, 145, t, s),
        arrow(f"M{mid} 328 V373"),
        box(x, 373, 330, 100, a, (b,), GREEN, TEAL),
    ]
p += [
    text(
        550,
        517,
        "Assess each contribution separately; none establishes the others.",
        23,
        MUTED,
        500,
    )
]
write(
    "ehp-contribution-model.svg",
    1100,
    545,
    "EHP contribution model",
    "Three contribution branches lead to separate framework usefulness, implementation fidelity and scientific knowledge assessments.",
    p,
)
# 2. Context (not graph predicates or runtime topology)
p = [
    box(
        25,
        75,
        305,
        126,
        ["Researchers and", "component developers"],
        ("Define, select and compose",),
    ),
    box(
        25,
        330,
        305,
        126,
        ["External scientific", "resources"],
        ("Publications, code, data",),
    ),
    box(
        425,
        142,
        370,
        248,
        ["EHP research ecosystem"],
        (
            "Scientific contracts",
            "Tasks, models and learning",
            "Investigation composition",
        ),
    ),
    box(
        885,
        142,
        290,
        105,
        ["Retained scientific", "artifacts"],
        ("Inputs and provenance",),
        GREEN,
        TEAL,
    ),
    box(885, 285, 290, 105, ["Investigation records", "and results"], (), GREEN, TEAL),
    box(425, 488, 370, 98, ["Reviewers and future", "investigations"], (), PALE, BLUE),
]
p += [
    arrow("M330 138 H375 V200 H425"),
    arrow("M330 393 H375 V330 H425"),
    arrow("M795 194 H885"),
    arrow("M795 335 H885"),
    arrow("M1175 194 H1190 V537 H795"),
    '<path d="M1030 390 V537" fill="none" stroke="#8296a3" stroke-width="2.5"/><circle cx="1030" cy="537" r="4" fill="#8296a3"/>',
    text(
        610,
        641,
        "Conceptual information exchanges—not package dependencies or a mandatory execution order.",
        20,
        MUTED,
    ),
]
write(
    "ehp-ecosystem-context.svg",
    1200,
    665,
    "EHP ecosystem context",
    "Researchers and external resources contribute to EHP; retained artifacts and investigation records support review and future investigations.",
    p,
)
# 3. Arena scenario: visibility distinction, learning not prescribed universally
p = [
    box(20, 40, 300, 108, ["Retained resources"], ("Topology + observation field",)),
    box(415, 40, 350, 108, ["Arena task"], ("Applicability + episode construction",)),
    box(
        860,
        40,
        300,
        108,
        ["Evaluation context"],
        ("Task-owned reference truth",),
        GREEN,
        TEAL,
    ),
    arrow("M320 94 H415"),
    arrow("M765 94 H860"),
    box(
        415, 215, 350, 106, ["Task–model binding"], ("Permitted observations/actions",)
    ),
    arrow("M590 148 V215"),
    box(415, 385, 350, 108, ["TEM or TEM-t"], ("Native predictions and state",)),
    arrow("M560 321 V385"),
    arrow("M620 385 V321"),
    box(20, 385, 300, 108, ["Learning procedure"], ("Authorized targets and updates",)),
    arrow("M320 439 H415"),
    box(
        860,
        385,
        300,
        108,
        ["Task evaluator"],
        ("Interprets submitted predictions",),
        GREEN,
        TEAL,
    ),
    arrow("M765 269 H810 V439 H860"),
    arrow("M1010 148 V385"),
    text(1024, 194, "Evaluator-side", 17, MUTED, 400, "start"),
    text(1024, 215, "reference", 17, MUTED, 400, "start"),
    text(798, 348, "Decoded", 17, MUTED, 400, "end"),
    text(798, 369, "outputs", 17, MUTED, 400, "end"),
    box(
        415,
        557,
        350,
        84,
        ["Experiment record"],
        ("Conditions, predictions, results",),
        GREEN,
        TEAL,
    ),
    arrow("M1010 493 V599 H765"),
    text(
        590,
        683,
        "Illustrative composition; exact timing, supervision and permissions belong to the owners.",
        19,
        MUTED,
    ),
]
write(
    "ehp-arena-investigation.svg",
    1180,
    710,
    "Illustrative Arena investigation",
    "Retained resources are interpreted by Arena, permitted information goes through the binding to TEM or TEM-t, and decoded predictions go to the evaluator with separately held reference information. Authorized learning and experiment recording are shown.",
    p,
)
