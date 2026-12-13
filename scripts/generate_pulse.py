from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
import html
import json
import os
import urllib.request
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
ASSETS.mkdir(parents=True, exist_ok=True)

USERNAME = "stipic159"

THEMES = {
    "dark": {
        "surface": "#101623",
        "surface2": "#0C101A",
        "inset": "#080B12",
        "border": "#1F293B",
        "border_hi": "#2F3E58",
        "text": "#F1F5F9",
        "sub": "#94A3B8",
        "muted": "#64748B",
        "green_live": "#22C55E",
        "cyan": "#38BDF8",
        "violet": "#A78BFA",
        "glow_opacity": "0.14",
    },
    "light": {
        "surface": "#FFFFFF",
        "surface2": "#F8FAFC",
        "inset": "#F1F5F9",
        "border": "#E2E8F0",
        "border_hi": "#CBD5E1",
        "text": "#0F172A",
        "sub": "#475569",
        "muted": "#64748B",
        "green_live": "#16A34A",
        "cyan": "#0284C7",
        "violet": "#7C3AED",
        "glow_opacity": "0.08",
    },
}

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

FONT_MONO = "'JetBrains Mono','Fira Code','Cascadia Code',ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
FONT_SANS = "'Inter',-apple-system,BlinkMacSystemFont,'Segoe UI',system-ui,sans-serif"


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
    repos = api_get(
        f"https://api.github.com/users/{USERNAME}/repos?per_page=100&type=owner&sort=pushed",
        token,
    )
    assert isinstance(repos, list)

    orig_repos = [
        r for r in repos if not r.get("fork") and r.get("name") != USERNAME
    ]
    total_stars = sum(int(r.get("stargazers_count", 0)) for r in repos if not r.get("fork"))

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
    sorted_langs = sorted(lang_bytes.items(), key=lambda kv: kv[1], reverse=True)[:6]
    top_langs = [
        {
            "name": name,
            "pct": (count / total_bytes) * 100.0,
            "color": LANG_COLORS.get(name, "#94A3B8"),
        }
        for name, count in sorted_langs
    ]

    recent = sorted(
        orig_repos,
        key=lambda r: r.get("pushed_at") or "",
        reverse=True,
    )[:3]

    recent_items = []
    for r in recent:
        pushed = (r.get("pushed_at") or "")[:10]
        lang = r.get("language") or "Code"
        recent_items.append(
            {
                "name": str(r.get("name", "")),
                "lang": str(lang),
                "date": pushed,
                "color": LANG_COLORS.get(str(lang), "#94A3B8"),
            }
        )

    return {
        "orig_count": len(orig_repos),
        "total_stars": total_stars,
        "top_langs": top_langs,
        "recent": recent_items,
        "synced_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
    }


def render_pulse(data: dict, mode: str) -> str:
    t = THEMES[mode]
    bar_x = 26.0
    bar_y = 46.0
    bar_w = 414.0
    bar_h = 10.0

    top_langs = data["top_langs"]
    pct_sum = sum(item["pct"] for item in top_langs) or 100.0

    bar_segments = []
    cur_x = bar_x
    for idx, item in enumerate(top_langs):
        seg_w = (
            (bar_x + bar_w - cur_x)
            if idx == len(top_langs) - 1
            else (item["pct"] / pct_sum) * bar_w
        )
        bar_segments.append(
            f'<rect x="{cur_x:.2f}" y="{bar_y}" width="{max(seg_w, 1.0):.2f}" height="{bar_h}" fill="{item["color"]}" />'
        )
        cur_x += seg_w
    bar_block = "\n      ".join(bar_segments)

    legend_items = []
    for idx, item in enumerate(top_langs):
        col = idx % 2
        row = idx // 2
        lx = 26 + col * 210
        ly = 78 + row * 24
        legend_items.append(
            f'<circle cx="{lx + 4}" cy="{ly - 3.5}" r="4" fill="{item["color"]}" />'
            f'<text class="sans" x="{lx + 15}" y="{ly}" font-size="11.5" font-weight="500" fill="{t["text"]}">{html.escape(item["name"])}</text>'
            f'<text class="mono" x="{lx + 188}" y="{ly}" font-size="10.5" fill="{t["sub"]}" text-anchor="end">{item["pct"]:.1f}%</text>'
        )
    legend_block = "\n    ".join(legend_items)

    recent_svg = []
    for idx, item in enumerate(data["recent"]):
        ry = 62 + idx * 30
        recent_svg.append(
            f'<rect x="488" y="{ry - 17}" width="386" height="24" rx="7" fill="{t["inset"]}" stroke="{t["border"]}" stroke-width="1" />'
            f'<circle cx="501" cy="{ry - 5}" r="3.6" fill="{item["color"]}" />'
            f'<text class="sans" x="513" y="{ry - 1.5}" font-size="12" font-weight="600" fill="{t["text"]}">{html.escape(item["name"])}</text>'
            f'<text class="mono" x="862" y="{ry - 1.5}" font-size="10.2" fill="{t["sub"]}" text-anchor="end">{html.escape(item["lang"])} · {html.escape(item["date"])}</text>'
        )
    recent_block = "\n    ".join(recent_svg)

    summary = f'{data["orig_count"]} original repos · {data["total_stars"]} stars · synced via GitHub Actions'

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="178" viewBox="0 0 900 178" role="img" aria-label="stipic159 live telemetry">
  <defs>
    <linearGradient id="pbg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t['surface']}" />
      <stop offset="100%" stop-color="{t['surface2']}" />
    </linearGradient>
    <radialGradient id="pglow" cx="90%" cy="15%" r="48%">
      <stop offset="0%" stop-color="{t['cyan']}" stop-opacity="{t['glow_opacity']}" />
      <stop offset="100%" stop-color="{t['cyan']}" stop-opacity="0" />
    </radialGradient>
    <clipPath id="pclip">
      <rect x="1" y="1" width="898" height="176" rx="14" />
    </clipPath>
    <clipPath id="barClip">
      <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="5" />
    </clipPath>
  </defs>
  <style><![CDATA[
    .mono {{ font-family: {FONT_MONO}; }}
    .sans {{ font-family: {FONT_SANS}; }}
    @keyframes pulseDot {{
      0%, 100% {{ opacity: 1; transform: scale(1); }}
      50% {{ opacity: 0.4; transform: scale(0.8); }}
    }}
    .live-dot {{ transform-box: fill-box; transform-origin: center; animation: pulseDot 2.2s ease-in-out infinite; }}
  ]]></style>

  <g clip-path="url(#pclip)">
    <rect x="0" y="0" width="900" height="178" fill="url(#pbg)" />
    <rect x="0" y="0" width="900" height="178" fill="url(#pglow)" />

    <!-- Left Panel: Languages -->
    <text class="mono" x="26" y="30" font-size="10" font-weight="600" fill="{t['muted']}" letter-spacing="1.2">LANGUAGE DISTRIBUTION</text>
    <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="5" fill="{t['inset']}" />
    <g clip-path="url(#barClip)">
      {bar_block}
    </g>

    {legend_block}

    <text class="mono" x="26" y="156" font-size="10" fill="{t['muted']}">{html.escape(summary)}</text>

    <!-- Divider -->
    <line x1="464" y1="22" x2="464" y2="156" stroke="{t['border']}" stroke-width="1" />

    <!-- Right Panel: Recent -->
    <text class="mono" x="488" y="30" font-size="10" font-weight="600" fill="{t['muted']}" letter-spacing="1.2">RECENTLY UPDATED</text>
    <circle class="live-dot" cx="838" cy="26.5" r="3.5" fill="{t['green_live']}" />
    <text class="mono" x="874" y="30" font-size="10" font-weight="600" fill="{t['green_live']}" text-anchor="end">LIVE</text>

    {recent_block}

    <text class="mono" x="488" y="156" font-size="10" fill="{t['muted']}">LAST SYNC · {html.escape(data['synced_at'])}</text>
  </g>

  <rect x="1" y="1" width="898" height="176" rx="14" fill="none" stroke="{t['border_hi']}" stroke-width="1" />
</svg>
'''


def main() -> None:
    data = collect_telemetry()
    for mode in ("dark", "light"):
        svg = render_pulse(data, mode)
        ET.fromstring(svg.encode("utf-8"))
        (ASSETS / f"pulse-{mode}.svg").write_text(svg, encoding="utf-8", newline="\n")
    print("Generated and validated pulse SVGs successfully.")


if __name__ == "__main__":
    main()
