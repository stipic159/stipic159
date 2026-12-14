from __future__ import annotations

from datetime import datetime, timezone
import json
import os
import urllib.request

from build_svgs import THEMES, frame, label, write_svg

USERNAME = "stipic159"

LANG_COLORS = {
    "Rust": "#F97316",
    "TypeScript": "#38BDF8",
    "Vue": "#42B883",
    "Kotlin": "#A78BFA",
    "JavaScript": "#FACC15",
    "Python": "#60A5FA",
    "CSS": "#EC4899",
    "HTML": "#FB7185",
    "Shell": "#34D399",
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


def collect_telemetry() -> dict:
    token = os.environ.get("GITHUB_TOKEN", "").strip() or None
    orig_repos = []
    page = 1
    while True:
        repos = api_get(
            f"https://api.github.com/users/{USERNAME}/repos?per_page=100&type=owner&sort=pushed&page={page}",
            token,
        )
        if not isinstance(repos, list):
            raise ValueError("Expected repository list")
        orig_repos.extend(r for r in repos if r["visibility"] == "public"
                          and not r["fork"] and r["name"] != USERNAME)
        if len(repos) < 100:
            break
        page += 1

    lang_bytes: dict[str, int] = {}
    for r in orig_repos:
        lang_url = r.get("languages_url")
        if not lang_url:
            continue
        langs = api_get(lang_url, token)
        if isinstance(langs, dict):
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
        "date": datetime.now(timezone.utc).date().isoformat(),
    }


def render_pulse(data, theme, ru, mobile):
    t = theme
    languages = "Языки по объёму кода" if ru else "Languages by code size"
    updates = "Последние изменения" if ru else "Recent pushes"
    width, height = (450, 378) if mobile else (900, 198)
    parts = [label(24, 37, languages, 20, t["text"], 700)]
    offset = 24
    for i, (name, percent) in enumerate(data["langs"]):
        color = LANG_COLORS.get(name, "#94A3B8")
        length = 402 * percent / 100
        x, y = 24 + i % 2 * 210, 94 + i // 2 * 32
        if ru and name == "Other":
            name = "Прочее"
        amount = f"{percent:.1f}%" if percent >= .1 else "<0.1%"
        parts.extend([
            f'<rect x="{offset:.2f}" y="55" width="{length:.2f}" height="10" fill="{color}"/>',
            f'<circle cx="{x+5}" cy="{y-5}" r="5" fill="{color}"/>',
            label(x+18, y, name if len(name) <= 12 else name[:11]+"…", 16, t["text"]),
            label(x+190, y, amount.replace(".", ",") if ru else amount, 15, t["sub"], mono=True, anchor="end"),
        ])
        offset += length

    dx, dy = (0, 180) if mobile else (450, 0)
    divider = "M24 180H426" if mobile else "M450 20V178"
    parts.extend([
        f'<path d="{divider}" stroke="{t["border"]}"/>',
        f'<g transform="translate({dx} {dy})">',
        label(24, 37, updates, 20, t["text"], 700),
        label(426, 36, data["date"], 15, t["sub"], mono=True, anchor="end"),
    ])
    for i, (repo, date) in enumerate(data["recent"]):
        y = 80 + 38 * i
        parts.extend([
            f'<circle cx="30" cy="{y-6}" r="4" fill="{t["cyan"]}"/>',
            label(46, y, repo if len(repo) <= 23 else repo[:22]+"…", 17, t["text"], 600, True),
            label(426, y, date, 16, t["sub"], mono=True, anchor="end"),
        ])
    parts.append("</g>")
    return frame(t, f"{languages} · {updates}", width, height, "\n    ".join(parts), "cyan")


if __name__ == "__main__":
    data = collect_telemetry()
    for mode, theme in THEMES.items():
        for locale in ("", "-ru"):
            for size in ("", "-mobile"):
                svg = render_pulse(data, theme, bool(locale), bool(size))
                write_svg(f"pulse{locale}{size}-{mode}.svg", svg)
