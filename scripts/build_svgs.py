"""Build the profile art with the Python standard library."""
from html import escape
from math import cos, exp, sin
from pathlib import Path
from xml.etree import ElementTree

ASSETS = Path(__file__).resolve().parents[1] / "assets"
THEMES = {
    "dark": dict(bg="#0A0D14", panel="#101623", border="#2A3850", grid="#516688",
                 text="#F1F5F9", sub="#B0BED3", rust="#FF914D", violet="#B59AFF",
                 cyan="#52D6FF", green="#51E5B0", blue="#79AFFF"),
    "light": dict(bg="#F8FAFC", panel="#FFFFFF", border="#C7D3E5", grid="#7A8BA5",
                  text="#101B32", sub="#435572", rust="#BA460B", violet="#7042CA",
                  cyan="#006B94", green="#007854", blue="#215BBE"),
}
MONO = "ui-monospace, 'Cascadia Mono', Consolas, monospace"
SANS = "Inter, -apple-system, BlinkMacSystemFont, 'Segoe UI', system-ui, sans-serif"


def label(x, y, value, size, color, weight=500, mono=False, anchor="start"):
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="{MONO if mono else SANS}" '
            f'font-size="{size}" font-weight="{weight}" fill="{color}">{escape(value)}</text>')


def frame(t, title, width, height, content, accent="violet"):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img">
  <title>{escape(title)}</title>
  <defs>
    <linearGradient id="signal">
      <stop stop-color="{t['rust']}"/><stop offset=".48" stop-color="{t['violet']}"/><stop offset="1" stop-color="{t['cyan']}"/>
    </linearGradient>
    <radialGradient id="light" cx="85%" cy="48%" r="57%">
      <stop stop-color="{t[accent]}" stop-opacity=".13"/><stop offset="1" stop-color="{t[accent]}" stop-opacity="0"/>
    </radialGradient>
    <pattern id="grid" width="18" height="18" patternUnits="userSpaceOnUse">
      <circle cx="9" cy="9" r="1" fill="{t['grid']}" opacity=".28"/>
    </pattern>
    <clipPath id="bounds"><rect x="1" y="1" width="{width-2}" height="{height-2}" rx="16"/></clipPath>
  </defs>
  <style>
    .compact {{ display: none }}
    @media (max-width: {int(width * 0.63)}px) {{
      .wide {{ display: none }}
      .compact {{ display: inline }}
    }}
  </style>
  <g clip-path="url(#bounds)">
    <rect width="100%" height="100%" fill="{t['panel']}"/>
    <rect width="100%" height="100%" fill="url(#light)"/>
    {content.strip()}
  </g>
  <rect x="1" y="1" width="{width-2}" height="{height-2}" rx="16" fill="none" stroke="{t['border']}" stroke-width="1.5"/>
</svg>
"""


def spectrum():
    # A mirrored audio spectrum with three peaks. Each group breathes independently.
    bars = []
    for i in range(63):
        x = 440 + i * 7.6
        envelope = sum(a * exp(-((i - p) / w) ** 2)
                       for a, p, w in [(36, 14, 6), (81, 31, 8), (51, 47, 5)])
        h = 2 + envelope * (.74 + .26 * cos(i * 1.65)) + 4 * sin(i * .6) ** 2
        bars.append(f'<path class="bar" style="animation-delay:-{i * .17:.2f}s" '
                    f'd="M{x:.1f} {-h:.1f} V{h:.1f}"/>')
    return "\n      ".join(bars)


def hero(t):
    dots = "".join(f'<circle cx="{25+i*18}" cy="22" r="5" fill="{t[key]}"/>'
                   for i, key in enumerate(("rust", "violet", "cyan")))
    content = f"""
    <style>
      @keyframes beat {{ 50% {{ transform: scaleY(.55) }} }}
      @keyframes blink {{ 50% {{ opacity: .25 }} }}
      @media (prefers-reduced-motion: no-preference) {{
        .bar {{ animation: beat 3s ease-in-out infinite }}
        .cursor {{ animation: blink 1.8s ease-in-out infinite }}
      }}
    </style>
    <rect y="44" width="900" height="210" fill="{t['bg']}"/>
    <rect y="44" width="900" height="210" fill="url(#light)"/>
    <rect y="44" width="900" height="210" fill="url(#grid)"/>
    {dots}
    <g class="wide">
    {label(86,28,"~/stipic159",17,t['sub'],mono=True)}
    {label(874,28,"Rust  /  TypeScript  /  Tauri",16,t['sub'],mono=True,anchor="end")}
    </g>
    <g class="compact">
      {label(872,31,"Rust / TypeScript / Tauri",27,t['sub'],mono=True,anchor="end")}
    </g>
    <path d="M0 44H900" stroke="{t['border']}"/>
    <g class="wide">
    {label(34,90,"STEPAN  /  СТЕПАН",17,t['rust'],650,True)}
    {label(30,161,"stipic159",72,t['text'],800)}
    <rect class="cursor" x="360" y="153" width="33" height="8" rx="2" fill="{t['rust']}"/>
    {label(35,212,"$",19,t['cyan'],700,True)}
    {label(58,212,"cargo run -p max-cli -- tui",19,t['sub'],mono=True)}
    </g>
    <g class="compact">
      {label(30,119,"STEPAN / СТЕПАН",29,t['rust'],650,True)}
      {label(26,193,"stipic159",81,t['text'],800)}
    </g>
    <linearGradient id="audio" gradientUnits="userSpaceOnUse" x1="440" x2="906" href="#signal"/>
    <g transform="translate(0 147)" stroke="url(#audio)" stroke-width="4.6" stroke-linecap="round">
      {spectrum()}
    </g>"""
    return frame(t, "stipic159 · Stepan · Rust / TypeScript / Tauri", 900, 252, content)


def featured(t):
    nodes = []
    for x, y, w, name, key in [
        (452, 23, 184, "Terminal", "violet"), (656, 23, 220, "MaxGram", "violet"),
        (452, 79, 424, "MaxRust Labs", "rust"),
        (452, 135, 184, "Rust SDK", "cyan"), (656, 135, 220, "Web MAX · planned", "cyan"),
    ]:
        nodes.append(f'<rect x="{x}" y="{y}" width="{w}" height="36" rx="8" '
                     f'fill="{t["bg"]}" stroke="{t[key]}" stroke-width="1.4"/>')
        nodes.append(label(x + w/2, y + 24, name, 17, t["text"], 600, True, "middle"))
    content = f"""
    <rect width="900" height="4" fill="url(#signal)"/>
    <rect x="420" width="480" height="194" fill="url(#grid)"/>
    <g class="wide">
    {label(28,45,"GITHUB  /  ORGANIZATION",17,t['rust'],700,True)}
    {label(26,104,"MaxRust Labs",43,t['text'],800)}
    <path d="M358 96l20-20m-18 0h18v18" stroke="{t['rust']}" stroke-width="3" fill="none" stroke-linecap="round"/>
    {label(29,151,"Independent tools for MAX",17,t['sub'],mono=True)}
    <path d="M544 59v20m222-20v20M544 115v20m222-20v20" stroke="{t['sub']}" stroke-dasharray="4 3" stroke-width="2"/>
    {"".join(nodes)}
    </g>
    <g class="compact">
      {label(32,76,"GITHUB ORGANIZATION",29,t['rust'],650,True)}
      {label(30,148,"MaxRust Labs",54,t['text'],800)}
      <g fill="none" stroke-width="4" stroke="{t['violet']}">
        <rect x="493" y="34" width="370" height="126" rx="16"/>
        <path d="M525 76l23 22-23 22m40 0h28" stroke="{t['rust']}"/>
      </g>
      {label(622,110,"MAX",38,t['text'],650,True)}
    </g>"""
    return frame(t, "MaxRust Labs · GitHub organization", 900, 194, content, "rust")


# Small illustrations share the same 100 × 80 drawing area.
PROJECTS = {
    "awapi-server": ("rust", "Rust · Axum · WebSocket", """
      <path d="M50 29v23M16 40h68" stroke-dasharray="3 5"/>
      <rect x="14" y="6" width="72" height="23" rx="6"/>
      <rect x="14" y="52" width="72" height="23" rx="6"/>
      <path d="M27 17h1m8 0h1m16 0h20M27 63h1m8 0h1m16 0h20"/>
    """),
    "mashiro-android": ("violet", "Vue 3 · Tauri 2 · Media3", """
      <circle cx="50" cy="40" r="36"/>
      <circle cx="50" cy="40" r="26" stroke-dasharray="28 12" opacity=".55"/>
      <path d="M44 29v22l17-11z" fill="currentColor"/>
    """),
    "fastcupts": ("green", "TypeScript · Chromium MV3", """
      <path d="M16 9h16v26H16M16 45h16v26H16M32 22h23v36H32M55 40h21"/>
      <circle cx="11" cy="9" r="5"/><circle cx="11" cy="35" r="5"/>
      <circle cx="11" cy="45" r="5"/><circle cx="11" cy="71" r="5"/>
      <circle cx="85" cy="40" r="9" fill="currentColor"/>
    """),
    "buwashc": ("blue", "TypeScript · GramJS", """
      <path d="M20 7h60q10 0 10 10v35q0 10-10 10H43L24 75V62h-4Q10 62 10 52V17Q10 7 20 7Z"/>
      <path d="M30 23l12 12-12 12m21-1h18"/>
    """),
}


def card(t, slug):
    key, stack, art = PROJECTS[slug]
    content = f"""
    <rect x="296" width="144" height="122" fill="url(#grid)"/>
    <rect width="6" height="122" fill="{t[key]}"/>
    <g class="wide">
    {label(23,55,slug,29,t['text'],750)}
    {label(24,90,stack,17,t['sub'],mono=True)}
    <g transform="translate(312 21)" color="{t[key]}" stroke="currentColor" fill="none"
       stroke-width="3" stroke-linecap="round" stroke-linejoin="round">{art}</g>
    </g>
    <g class="compact">
      {label(24,56,slug,37,t['text'],750)}
      {label(25,97,stack.split(" · ")[0],28,t[key],600,True)}
      <path d="M368 79l41-41m-34 0h34v34" stroke="{t[key]}" stroke-width="5" fill="none"/>
    </g>"""
    return frame(t, f"{slug} · {stack}", 440, 122, content, key)


def website(t):
    content = f"""
    <rect x="640" width="260" height="122" fill="url(#grid)"/>
    <rect width="6" height="122" fill="{t['cyan']}"/>
    <g class="wide">
    {label(28,55,"stipic159.fun",34,t['text'],750)}
    {label(29,91,"Personal website · Projects · Links",17,t['sub'],mono=True)}
    <g transform="translate(768 21)" color="{t['cyan']}" stroke="currentColor" fill="none"
       stroke-width="3" stroke-linecap="round" stroke-linejoin="round">
      <rect x="8" y="8" width="84" height="64" rx="8"/>
      <path d="M8 24h84M48 16h34"/>
      <circle cx="19" cy="16" r="2.8" fill="currentColor" stroke="none"/>
      <circle cx="28" cy="16" r="2.8" fill="currentColor" stroke="none"/>
      <circle cx="37" cy="16" r="2.8" fill="currentColor" stroke="none"/>
      <path d="M21 39h24M21 49h30M21 59h18"/>
      <path d="M61 57l18-18m-11 0h11v11"/>
    </g>
    </g>
    <g class="compact">
      {label(28,56,"stipic159.fun",46,t['text'],750)}
      {label(29,97,"Personal website",28,t['cyan'],600,True)}
      <path d="M808 82l44-44m-36 0h36v36" stroke="{t['cyan']}" stroke-width="5" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
    </g>"""
    return frame(t, "stipic159.fun · Personal website", 900, 122, content, "cyan")


def write_svg(name, content):
    path = ASSETS / name
    path.parent.mkdir(parents=True, exist_ok=True)
    ElementTree.fromstring(content)
    path.write_text(content, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    for mode, theme in THEMES.items():
        write_svg(f"profile/hero-{mode}.svg", hero(theme))
        write_svg(f"profile/featured-max-rust-{mode}.svg", featured(theme))
        write_svg(f"profile/cards/stipic159-fun-{mode}.svg", website(theme))
        for slug in PROJECTS:
            write_svg(f"profile/cards/{slug}-{mode}.svg", card(theme, slug))
