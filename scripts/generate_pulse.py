"""Refresh the profile's public GitHub statistics using only the standard library."""

from __future__ import annotations

import json
import os
import urllib.request
from html import escape
from pathlib import Path
from xml.etree import ElementTree

USERNAME = "stipic159"
ASSETS = Path(__file__).resolve().parents[1] / "assets"
THEMES = {
    "dark": {
        "bg": "#101e26",
        "line": "#263e46",
        "text": "#ebf6f2",
        "muted": "#abc6c8",
        "accent": "#7ee0c0",
        "amber": "#ffbb74",
    },
    "light": {
        "bg": "#f2f8f6",
        "line": "#c8dfd8",
        "text": "#152f36",
        "muted": "#3f625f",
        "accent": "#10785e",
        "amber": "#ad5218",
    },
}

LANG_COLORS = {
    "Rust": "#f39760",
    "TypeScript": "#70ade0",
    "Vue": "#48bd98",
    "Kotlin": "#c798ea",
    "JavaScript": "#f1c662",
    "Python": "#5095cc",
    "CSS": "#b998df",
    "HTML": "#ef8276",
    "Shell": "#9dc879",
}


def api_get(url: str, token: str | None) -> object:
    headers = {
        "User-Agent": "stipic159-profile-pulse",
        "Accept": "application/vnd.github+json",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def collect_data() -> dict:
    token = os.environ.get("GITHUB_TOKEN", "").strip() or None
    orig_repos = []
    page = 1
    while True:
        repos = api_get(
            f"https://api.github.com/users/{USERNAME}/repos?per_page=100&type=owner&sort=pushed&page={page}",
            token,
        )
        if not isinstance(repos, list):
            raise TypeError("Expected repository list")
        orig_repos.extend(
            r
            for r in repos
            if r["visibility"] == "public" and not r["fork"] and r["name"] != USERNAME
        )
        if len(repos) < 100:
            break
        page += 1

    lang_bytes: dict[str, int] = {}
    for r in orig_repos:
        lang_url = r.get("languages_url")
        if not lang_url:
            continue
        langs = api_get(lang_url, token)
        if not isinstance(langs, dict):
            raise TypeError("Expected language statistics")
        for lang, count in langs.items():
            lang_bytes[lang] = lang_bytes.get(lang, 0) + int(count)

    total_bytes = sum(lang_bytes.values()) or 1
    sorted_langs = sorted(lang_bytes.items(), key=lambda kv: (-kv[1], kv[0]))
    top_langs = sorted_langs[:6]
    if len(sorted_langs) > 6:
        top_langs = sorted_langs[:5] + [("Other", sum(n for _, n in sorted_langs[5:]))]

    recent = sorted(
        orig_repos,
        key=lambda r: r.get("pushed_at") or "",
        reverse=True,
    )[:3]

    return {
        "langs": [(name, 100 * count / total_bytes) for name, count in top_langs],
        "recent": [(r["name"], r["pushed_at"][:10]) for r in recent if r.get("pushed_at")],
    }


def shorten(value, limit):
    return value if len(value) <= limit else value[: limit - 1] + "…"


def label(x, y, value, color, size=16, *, right=False, bold=False, mono=False):
    anchor = "end" if right else "start"
    family = (
        "ui-monospace, Consolas, monospace" if mono else "-apple-system, 'Segoe UI', sans-serif"
    )
    weight = 650 if bold else 400
    return (
        f'<text x="{x}" y="{y}" text-anchor="{anchor}" fill="{color}" '
        f'font-family="{family}" font-size="{size}" font-weight="{weight}">{escape(value)}</text>'
    )


def panel(theme, heading, icon, rows):
    content = "\n  ".join(rows)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="420" height="164" viewBox="0 0 420 164" role="img">
  <title>{escape(heading)}</title>
  <rect x=".5" y=".5" width="419" height="163" rx="8" fill="{theme["bg"]}" stroke="{theme["line"]}"/>
  {icon}
  {label(50, 33, heading, theme["text"], 19, bold=True)}
  {content}
</svg>
"""


def languages(data, t, ru):
    title = "языки по объёму кода" if ru else "languages by code size"
    icon = f'<path fill="none" stroke="{t["accent"]}" stroke-width="2.5" d="M25 21l-5 5 5 5m10-10 5 5-5 5m-3-13-4 16"/>'
    rows = []
    offset = 20
    for i, (name, percent) in enumerate(data["langs"]):
        color = LANG_COLORS.get(name, "#8299a5")
        length = 380 * percent / 100
        x, y = 20 + i % 2 * 201, 84 + i // 2 * 29
        if ru and name == "Other":
            name = "прочее"
        amount = f"{percent:.1f}%" if percent >= 0.1 else "<0.1%"
        if ru:
            amount = amount.replace(".", ",")
        rows.extend(
            [
                f'<rect x="{offset:.2f}" y="50" width="{length:.2f}" height="7" fill="{color}"/>',
                f'<rect x="{x}" y="{y - 10}" width="9" height="9" fill="{color}"/>',
                label(x + 17, y, shorten(name, 11), t["text"]),
                label(x + 179, y, amount, t["muted"], 15, right=True, mono=True),
            ]
        )
        offset += length
    if not rows:
        rows.append(label(20, 98, "пока нет данных" if ru else "no data yet", t["muted"]))
    return panel(t, title, icon, rows)


def recent(data, t, ru):
    title = "последние изменения" if ru else "recent updates"
    icon = f'<path fill="{t["amber"]}" d="M20 19h8l3 3h8v3H20zm0 8h20v7H20z"/>'
    rows = [f'<path stroke="{t["line"]}" d="M20 53h380"/>']
    for i, (repo, day) in enumerate(data["recent"]):
        y = 84 + 29 * i
        year, month, date = day.split("-")
        formatted = f"{date}.{month}.{year}" if ru else day
        rows.extend(
            [
                f'<path stroke="{t["accent"]}" stroke-width="2" fill="none" d="M21 {y - 10}l4 4-4 4"/>',
                label(37, y, shorten(repo, 24), t["text"], mono=True),
                label(400, y, formatted, t["muted"], 15, right=True, mono=True),
            ]
        )
    if not data["recent"]:
        rows.append(label(20, 98, "пока нет изменений" if ru else "no updates yet", t["muted"]))
    return panel(t, title, icon, rows)


def generate(data):
    for mode, theme in THEMES.items():
        for locale in ("", "-ru"):
            for name, render in (("languages", languages), ("recent", recent)):
                markup = render(data, theme, bool(locale))
                ElementTree.fromstring(markup)
                path = ASSETS / f"pulse-{name}{locale}-{mode}.svg"
                path.write_text(markup, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    generate(collect_data())
