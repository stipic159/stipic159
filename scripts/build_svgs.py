from pathlib import Path
import html
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
CARDS = ASSETS / "cards"
ASSETS.mkdir(parents=True, exist_ok=True)
CARDS.mkdir(parents=True, exist_ok=True)

THEMES = {
    "dark": {
        "bg": "#0A0D14",
        "bg2": "#0E131F",
        "surface": "#101623",
        "surface2": "#0C101A",
        "inset": "#080B12",
        "border": "#1F293B",
        "border_hi": "#2F3E58",
        "grid": "#172033",
        "text": "#F1F5F9",
        "sub": "#94A3B8",
        "muted": "#64748B",
        "pill_bg": "#151D2E",
        "pill_border": "#243047",
        "pill_text": "#CBD5E1",
        "glow_opacity": "0.18",
        "rust": "#F97316",
        "violet": "#A78BFA",
        "cyan": "#38BDF8",
        "emerald": "#34D399",
        "blue": "#60A5FA",
        "rose": "#FB7185",
        "green_live": "#22C55E",
        "title_grad_1": "#FFFFFF",
        "title_grad_2": "#CBD5E1",
        "title_grad_3": "#94A3B8",
    },
    "light": {
        "bg": "#F8FAFC",
        "bg2": "#F1F5F9",
        "surface": "#FFFFFF",
        "surface2": "#F8FAFC",
        "inset": "#F1F5F9",
        "border": "#E2E8F0",
        "border_hi": "#CBD5E1",
        "grid": "#E2E8F0",
        "text": "#0F172A",
        "sub": "#475569",
        "muted": "#64748B",
        "pill_bg": "#F1F5F9",
        "pill_border": "#CBD5E1",
        "pill_text": "#334155",
        "glow_opacity": "0.11",
        "rust": "#EA580C",
        "violet": "#7C3AED",
        "cyan": "#0284C7",
        "emerald": "#059669",
        "blue": "#2563EB",
        "rose": "#E11D48",
        "green_live": "#16A34A",
        "title_grad_1": "#0F172A",
        "title_grad_2": "#1E293B",
        "title_grad_3": "#475569",
    },
}

FONT_MONO = "'JetBrains Mono','Fira Code','Cascadia Code',ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
FONT_SANS = "'Inter',-apple-system,BlinkMacSystemFont,'Segoe UI',system-ui,sans-serif"


def render_hero(mode: str) -> str:
    t = THEMES[mode]
    bar_heights = [16, 28, 20, 38, 30, 44, 24, 40, 34, 46, 26, 36, 42, 22, 32, 38, 20, 28, 18, 14]
    bars_svg = []
    for i, h in enumerate(bar_heights):
        x = 574 + i * 13.5
        y = 220 - h
        cls = f"eq{(i % 6) + 1}"
        bars_svg.append(
            f'<rect class="eq-bar {cls}" x="{x:.1f}" y="{y}" width="6.5" height="{h}" rx="3.2" fill="url(#eqGrad)" />'
        )
    bars_block = "\n      ".join(bars_svg)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="268" viewBox="0 0 900 268" role="img" aria-label="stipic159 profile banner">
  <defs>
    <linearGradient id="bgGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t['bg']}" />
      <stop offset="100%" stop-color="{t['bg2']}" />
    </linearGradient>
    <linearGradient id="titleGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t['title_grad_1']}" />
      <stop offset="60%" stop-color="{t['title_grad_2']}" />
      <stop offset="100%" stop-color="{t['title_grad_3']}" />
    </linearGradient>
    <linearGradient id="accentLine" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t['rust']}" />
      <stop offset="50%" stop-color="{t['violet']}" />
      <stop offset="100%" stop-color="{t['cyan']}" />
    </linearGradient>
    <linearGradient id="eqGrad" x1="574" y1="0" x2="845" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t['violet']}" />
      <stop offset="50%" stop-color="{t['cyan']}" />
      <stop offset="100%" stop-color="{t['rust']}" />
    </linearGradient>
    <radialGradient id="glowViolet" cx="85%" cy="18%" r="45%">
      <stop offset="0%" stop-color="{t['violet']}" stop-opacity="{t['glow_opacity']}" />
      <stop offset="100%" stop-color="{t['violet']}" stop-opacity="0" />
    </radialGradient>
    <radialGradient id="glowRust" cx="12%" cy="92%" r="42%">
      <stop offset="0%" stop-color="{t['rust']}" stop-opacity="{t['glow_opacity']}" />
      <stop offset="100%" stop-color="{t['rust']}" stop-opacity="0" />
    </radialGradient>
    <pattern id="dotGrid" width="20" height="20" patternUnits="userSpaceOnUse">
      <circle cx="2" cy="2" r="1" fill="{t['grid']}" />
    </pattern>
    <clipPath id="frameClip">
      <rect x="1" y="1" width="898" height="266" rx="18" />
    </clipPath>
  </defs>

  <style><![CDATA[
    .mono {{ font-family: {FONT_MONO}; }}
    .sans {{ font-family: {FONT_SANS}; }}
    @keyframes blink {{
      0%, 49% {{ opacity: 1; }}
      50%, 100% {{ opacity: 0.08; }}
    }}
    @keyframes pulseDot {{
      0%, 100% {{ opacity: 1; transform: scale(1); }}
      50% {{ opacity: 0.45; transform: scale(0.82); }}
    }}
    @keyframes packetFlow {{
      0% {{ stroke-dashoffset: 48; }}
      100% {{ stroke-dashoffset: 0; }}
    }}
    @keyframes eqA {{
      0%, 100% {{ transform: scaleY(0.42); }}
      50% {{ transform: scaleY(1.0); }}
    }}
    @keyframes eqB {{
      0%, 100% {{ transform: scaleY(0.88); }}
      45% {{ transform: scaleY(0.32); }}
      75% {{ transform: scaleY(0.96); }}
    }}
    @keyframes eqC {{
      0%, 100% {{ transform: scaleY(0.55); }}
      35% {{ transform: scaleY(1.0); }}
      70% {{ transform: scaleY(0.28); }}
    }}
    .cursor {{ animation: blink 1.15s steps(1, end) infinite; }}
    .live-dot {{ transform-box: fill-box; transform-origin: center; animation: pulseDot 2.2s ease-in-out infinite; }}
    .flow1 {{ stroke-dasharray: 6 18; animation: packetFlow 2.4s linear infinite; }}
    .flow2 {{ stroke-dasharray: 5 19; animation: packetFlow 3.1s linear infinite reverse; }}
    .eq-bar {{ transform-box: fill-box; transform-origin: 50% 100%; opacity: 0.92; }}
    .eq1 {{ animation: eqA 1.6s ease-in-out infinite; }}
    .eq2 {{ animation: eqB 1.9s ease-in-out infinite; }}
    .eq3 {{ animation: eqC 1.45s ease-in-out infinite; }}
    .eq4 {{ animation: eqA 2.1s ease-in-out infinite 0.25s; }}
    .eq5 {{ animation: eqB 1.7s ease-in-out infinite 0.4s; }}
    .eq6 {{ animation: eqC 2.25s ease-in-out infinite 0.15s; }}
  ]]></style>

  <g clip-path="url(#frameClip)">
    <rect x="0" y="0" width="900" height="268" fill="url(#bgGrad)" />
    <rect x="0" y="0" width="900" height="268" fill="url(#dotGrid)" opacity="0.7" />
    <rect x="0" y="0" width="900" height="268" fill="url(#glowViolet)" />
    <rect x="0" y="0" width="900" height="268" fill="url(#glowRust)" />

    <!-- Top Chrome HUD -->
    <rect x="0" y="0" width="900" height="38" fill="{t['surface']}" opacity="0.75" />
    <line x1="0" y1="38" x2="900" y2="38" stroke="{t['border']}" stroke-width="1" />
    <circle cx="24" cy="19" r="4.2" fill="{t['rust']}" opacity="0.85" />
    <circle cx="39" cy="19" r="4.2" fill="{t['violet']}" opacity="0.85" />
    <circle cx="54" cy="19" r="4.2" fill="{t['cyan']}" opacity="0.85" />
    <text class="mono" x="72" y="23" font-size="11" fill="{t['muted']}">~/stipic159/profile.sys</text>

    <rect x="614" y="9" width="264" height="20" rx="10" fill="{t['pill_bg']}" stroke="{t['pill_border']}" stroke-width="1" />
    <circle class="live-dot" cx="628" cy="19" r="3.6" fill="{t['green_live']}" />
    <text class="mono" x="639" y="22.5" font-size="10" fill="{t['pill_text']}" letter-spacing="0.4">ONLINE · UTC+03 · RUST / TS / TAURI</text>

    <!-- Left Identity Block -->
    <text class="mono" x="36" y="76" font-size="11" font-weight="600" fill="{t['rust']}" letter-spacing="1.6">STEPAN // SYSTEMS &amp; PROTOCOL DEV</text>

    <text class="sans" x="34" y="130" font-size="50" font-weight="800" letter-spacing="-1.6" fill="url(#titleGrad)">stipic159</text>
    <rect x="36" y="142" width="112" height="3" rx="1.5" fill="url(#accentLine)" />

    <text class="sans" x="36" y="168" font-size="14.5" font-weight="500" fill="{t['text']}">Protocol clients · self-hosted APIs · native mobile &amp; desktop apps</text>
    <text class="sans" x="36" y="190" font-size="12.5" fill="{t['sub']}">сетевые клиенты · self-hosted шлюзы · нативные приложения</text>

    <!-- Command Bar -->
    <rect x="36" y="208" width="488" height="36" rx="9" fill="{t['inset']}" stroke="{t['border_hi']}" stroke-width="1" />
    <text class="mono" x="52" y="230.5" font-size="12.5" font-weight="700" fill="{t['cyan']}">$</text>
    <text class="mono" x="68" y="230.5" font-size="12.5" fill="{t['sub']}">cargo run <tspan fill="{t['text']}">-p</tspan> max-cli -- tui <tspan fill="{t['violet']}"># rust · ts · tauri</tspan></text>
    <rect class="cursor" x="466" y="218" width="8" height="16" rx="1.5" fill="{t['rust']}" />

    <!-- Right Telemetry Viewport -->
    <rect x="552" y="56" width="316" height="188" rx="14" fill="{t['inset']}" stroke="{t['border_hi']}" stroke-width="1" />
    <text class="mono" x="568" y="75" font-size="9.5" font-weight="600" fill="{t['muted']}" letter-spacing="1.1">SIGNAL × AUDIO</text>
    <text class="mono" x="852" y="75" font-size="9.5" fill="{t['cyan']}" text-anchor="end">WS · TLS · MEDIA3</text>
    <line x1="564" y1="84" x2="856" y2="84" stroke="{t['border']}" stroke-width="1" />

    <!-- Protocol Node Topology -->
    <path d="M 594 126 C 626 98, 646 98, 676 112" fill="none" stroke="{t['border_hi']}" stroke-width="1.5" />
    <path d="M 676 112 C 708 126, 720 144, 752 136" fill="none" stroke="{t['border_hi']}" stroke-width="1.5" />
    <path d="M 752 136 C 784 128, 798 106, 828 116" fill="none" stroke="{t['border_hi']}" stroke-width="1.5" />
    <path d="M 594 126 C 655 154, 765 154, 828 116" fill="none" stroke="{t['border']}" stroke-width="1" stroke-dasharray="3 4" />

    <path class="flow1" d="M 594 126 C 626 98, 646 98, 676 112 C 708 126, 720 144, 752 136 C 784 128, 798 106, 828 116" fill="none" stroke="{t['cyan']}" stroke-width="2" stroke-linecap="round" />
    <path class="flow2" d="M 594 126 C 655 154, 765 154, 828 116" fill="none" stroke="{t['rust']}" stroke-width="1.8" stroke-linecap="round" />

    <g>
      <circle cx="594" cy="126" r="14" fill="{t['surface']}" stroke="{t['rust']}" stroke-width="1.5" />
      <text class="mono" x="594" y="129.5" font-size="9" font-weight="700" fill="{t['text']}" text-anchor="middle">WS</text>

      <circle cx="676" cy="112" r="14" fill="{t['surface']}" stroke="{t['cyan']}" stroke-width="1.5" />
      <text class="mono" x="676" y="115.5" font-size="9" font-weight="700" fill="{t['text']}" text-anchor="middle">TLS</text>

      <circle cx="752" cy="136" r="14" fill="{t['surface']}" stroke="{t['violet']}" stroke-width="1.5" />
      <text class="mono" x="752" y="139.5" font-size="9" font-weight="700" fill="{t['text']}" text-anchor="middle">API</text>

      <circle cx="828" cy="116" r="14" fill="{t['surface']}" stroke="{t['emerald']}" stroke-width="1.5" />
      <text class="mono" x="828" y="119.5" font-size="9" font-weight="700" fill="{t['text']}" text-anchor="middle">APP</text>
    </g>

    <line x1="564" y1="162" x2="856" y2="162" stroke="{t['border']}" stroke-width="1" />

    <!-- Animated Mashiro Equalizer -->
    <g>
      {bars_block}
    </g>
    <text class="mono" x="568" y="236" font-size="8.8" fill="{t['muted']}" letter-spacing="1.0">SPECTRUM // 48kHz</text>
    <text class="mono" x="852" y="236" font-size="8.8" fill="{t['muted']}" text-anchor="end">ZERO-TEMPLATE UI</text>
  </g>

  <rect x="1" y="1" width="898" height="266" rx="18" fill="none" stroke="{t['border_hi']}" stroke-width="1.2" />
</svg>
'''


PROJECTS = [
    {
        "slug": "awapi-server",
        "title": "awapi-server",
        "badge": "v0.5.1 · SELF-HOSTED GATEWAY",
        "line1": "Multi-session WhatsApp API gateway in Rust",
        "line2": "WebSockets, webhooks, resource profiles & OpenAPI",
        "tags": ["Rust", "Axum", "SQLite", "WS"],
        "lang": "Rust",
        "accent": "rust",
        "icon": '''<rect x="27" y="25" width="22" height="7" rx="2" fill="none" stroke="{acc}" stroke-width="1.7" />
      <rect x="27" y="36" width="22" height="7" rx="2" fill="none" stroke="{acc}" stroke-width="1.7" />
      <circle cx="31.5" cy="28.5" r="1.4" fill="{acc}" />
      <circle cx="31.5" cy="39.5" r="1.4" fill="{acc}" />
      <line x1="36" y1="28.5" x2="45" y2="28.5" stroke="{acc}" stroke-width="1.5" stroke-linecap="round" />
      <line x1="36" y1="39.5" x2="45" y2="39.5" stroke="{acc}" stroke-width="1.5" stroke-linecap="round" />''',
    },
    {
        "slug": "mashiro-android",
        "title": "mashiro-android",
        "badge": "TAURI 2 MOBILE · MEDIA3",
        "line1": "Unofficial Android client for Yandex Music",
        "line2": "Vue 3 UI + Rust core + native ExoPlayer audio",
        "tags": ["Vue 3", "Rust", "Tauri 2", "Android"],
        "lang": "Vue / Rust",
        "accent": "violet",
        "icon": '''<rect x="28" y="34" width="3.5" height="10" rx="1.7" fill="{acc}" />
      <rect x="34" y="26" width="3.5" height="18" rx="1.7" fill="{acc}" />
      <rect x="40" y="30" width="3.5" height="14" rx="1.7" fill="{acc}" />
      <rect x="46" y="24" width="3.5" height="20" rx="1.7" fill="{acc}" opacity="0.8" />''',
    },
    {
        "slug": "buwashc",
        "title": "buwashc",
        "badge": "TELEGRAM EXTENSION",
        "line1": "Short commands & macros for regular Telegram",
        "line2": "Lightweight GramJS userbot with i18n & Pino logs",
        "tags": ["TypeScript", "GramJS", "Telegram"],
        "lang": "TypeScript",
        "accent": "blue",
        "icon": '''<polyline points="29,29 35,34 29,39" fill="none" stroke="{acc}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" />
      <line x1="38" y1="39" x2="47" y2="39" stroke="{acc}" stroke-width="1.9" stroke-linecap="round" />''',
    },
]


def render_featured_max_rust(mode: str) -> str:
    t = THEMES[mode]
    pills_data = ["Rust", "TCP+TLS", "sans-I/O", "192 Opcodes", "Ratatui", "E2EE"]
    pills = []
    px = 26
    for tag in pills_data:
        pw = int(len(tag) * 6.4 + 16)
        pills.append(
            f'<rect x="{px}" y="124" width="{pw}" height="22" rx="6" fill="{t["pill_bg"]}" stroke="{t["pill_border"]}" stroke-width="1" />'
            f'<text class="mono" x="{px + pw / 2:.1f}" y="138.5" font-size="10" fill="{t["pill_text"]}" text-anchor="middle">{html.escape(tag)}</text>'
        )
        px += pw + 7
    pills_block = "\n    ".join(pills)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="164" viewBox="0 0 900 164" role="img" aria-label="max-rust flagship project">
  <defs>
    <linearGradient id="fmrBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t['surface']}" />
      <stop offset="100%" stop-color="{t['surface2']}" />
    </linearGradient>
    <linearGradient id="fmrTop" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t['rust']}" />
      <stop offset="50%" stop-color="{t['cyan']}" />
      <stop offset="100%" stop-color="{t['violet']}" />
    </linearGradient>
    <radialGradient id="fmrGlow" cx="18%" cy="15%" r="55%">
      <stop offset="0%" stop-color="{t['rust']}" stop-opacity="{t['glow_opacity']}" />
      <stop offset="100%" stop-color="{t['rust']}" stop-opacity="0" />
    </radialGradient>
    <radialGradient id="fmrGlowR" cx="92%" cy="85%" r="45%">
      <stop offset="0%" stop-color="{t['cyan']}" stop-opacity="{t['glow_opacity']}" />
      <stop offset="100%" stop-color="{t['cyan']}" stop-opacity="0" />
    </radialGradient>
    <clipPath id="fmrClip">
      <rect x="1" y="1" width="898" height="162" rx="16" />
    </clipPath>
  </defs>
  <style><![CDATA[
    .mono {{ font-family: {FONT_MONO}; }}
    .sans {{ font-family: {FONT_SANS}; }}
    @keyframes pulseFmr {{
      0%, 100% {{ opacity: 1; transform: scale(1); }}
      50% {{ opacity: 0.45; transform: scale(0.8); }}
    }}
    @keyframes wireFlow {{
      0% {{ stroke-dashoffset: 24; }}
      100% {{ stroke-dashoffset: 0; }}
    }}
    .fmr-dot {{ transform-box: fill-box; transform-origin: center; animation: pulseFmr 2.1s ease-in-out infinite; }}
    .wire {{ stroke-dasharray: 4 8; animation: wireFlow 1.8s linear infinite; }}
  ]]></style>

  <g clip-path="url(#fmrClip)">
    <rect x="0" y="0" width="900" height="164" fill="url(#fmrBg)" />
    <rect x="0" y="0" width="900" height="164" fill="url(#fmrGlow)" />
    <rect x="0" y="0" width="900" height="164" fill="url(#fmrGlowR)" />
    <rect x="0" y="0" width="900" height="3" fill="url(#fmrTop)" />

    <!-- Left Flagship Details -->
    <rect x="26" y="18" width="218" height="20" rx="10" fill="{t['pill_bg']}" stroke="{t['pill_border']}" stroke-width="1" />
    <circle class="fmr-dot" cx="39" cy="28" r="3.4" fill="{t['rust']}" />
    <text class="mono" x="50" y="31.5" font-size="9.5" font-weight="600" fill="{t['rust']}" letter-spacing="0.8">FLAGSHIP · NATIVE RUST SDK</text>

    <text class="sans" x="26" y="70" font-size="27" font-weight="800" letter-spacing="-0.6" fill="{t['text']}">max-rust</text>
    <text class="mono" x="158" y="67" font-size="10.5" fill="{t['muted']}">v0.1.0 · 7-crate workspace</text>

    <text class="sans" x="26" y="93" font-size="13.2" font-weight="500" fill="{t['text']}">Native binary mobile protocol SDK &amp; Ratatui TUI for MAX</text>
    <text class="sans" x="26" y="111" font-size="11.8" fill="{t['sub']}">Direct TCP+TLS · sans-I/O core · 96B attestation · SQLite &amp; E2EE</text>

    {pills_block}

    <!-- Right 7-Crate Architecture Stack -->
    <rect x="554" y="18" width="320" height="128" rx="12" fill="{t['inset']}" stroke="{t['border_hi']}" stroke-width="1" />
    <text class="mono" x="568" y="35" font-size="9.2" font-weight="600" fill="{t['muted']}" letter-spacing="1.0">WORKSPACE ARCHITECTURE</text>
    <text class="mono" x="860" y="35" font-size="13" fill="{t['muted']}" text-anchor="end">&#x2197;</text>

    <!-- Tier 1 -->
    <rect x="568" y="45" width="136" height="23" rx="6" fill="{t['surface']}" stroke="{t['violet']}" stroke-width="1.1" />
    <text class="mono" x="636" y="60" font-size="9.5" font-weight="600" fill="{t['text']}" text-anchor="middle">max-cli (TUI)</text>

    <rect x="714" y="45" width="146" height="23" rx="6" fill="{t['surface']}" stroke="{t['border_hi']}" stroke-width="1" />
    <text class="mono" x="787" y="60" font-size="9.5" fill="{t['sub']}" text-anchor="middle">max-android-ffi</text>

    <line x1="636" y1="68" x2="636" y2="78" stroke="{t['violet']}" stroke-width="1.4" class="wire" />
    <line x1="787" y1="68" x2="787" y2="78" stroke="{t['cyan']}" stroke-width="1.4" class="wire" />

    <!-- Tier 2 -->
    <rect x="568" y="78" width="292" height="23" rx="6" fill="{t['surface']}" stroke="{t['rust']}" stroke-width="1.3" />
    <text class="mono" x="714" y="93" font-size="9.6" font-weight="700" fill="{t['text']}" text-anchor="middle">max-client (async SDK · cache · SQLite · E2EE)</text>

    <line x1="614" y1="101" x2="614" y2="111" stroke="{t['rust']}" stroke-width="1.4" class="wire" />
    <line x1="714" y1="101" x2="714" y2="111" stroke="{t['cyan']}" stroke-width="1.4" class="wire" />
    <line x1="814" y1="101" x2="814" y2="111" stroke="{t['emerald']}" stroke-width="1.4" class="wire" />

    <!-- Tier 3 -->
    <rect x="568" y="111" width="92" height="23" rx="6" fill="{t['surface']}" stroke="{t['cyan']}" stroke-width="1.1" />
    <text class="mono" x="614" y="126" font-size="9.2" font-weight="600" fill="{t['text']}" text-anchor="middle">max-core</text>

    <rect x="668" y="111" width="92" height="23" rx="6" fill="{t['surface']}" stroke="{t['cyan']}" stroke-width="1.1" />
    <text class="mono" x="714" y="126" font-size="9.2" font-weight="600" fill="{t['text']}" text-anchor="middle">max-proto</text>

    <rect x="768" y="111" width="92" height="23" rx="6" fill="{t['surface']}" stroke="{t['emerald']}" stroke-width="1.1" />
    <text class="mono" x="814" y="126" font-size="9.2" font-weight="600" fill="{t['text']}" text-anchor="middle">tls+integr.</text>
  </g>

  <rect x="1" y="1" width="898" height="162" rx="16" fill="none" stroke="{t['border_hi']}" stroke-width="1.2" />
</svg>
'''


def render_card(proj: dict, mode: str) -> str:
    t = THEMES[mode]
    acc = t[proj["accent"]]
    slug = proj["slug"]
    pills = []
    px = 20
    for tag in proj["tags"]:
        pw = int(len(tag) * 6.5 + 16)
        pills.append(
            f'<rect x="{px}" y="118" width="{pw}" height="22" rx="6" fill="{t["pill_bg"]}" stroke="{t["pill_border"]}" stroke-width="1" />'
            f'<text class="mono" x="{px + pw / 2:.1f}" y="132.5" font-size="10" fill="{t["pill_text"]}" text-anchor="middle">{html.escape(tag)}</text>'
        )
        px += pw + 7
    pills_block = "\n    ".join(pills)
    icon_svg = proj["icon"].format(acc=acc)
    dot_x = 420 - len(proj["lang"]) * 6.3 - 10

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="440" height="158" viewBox="0 0 440 158" role="img" aria-label="{html.escape(proj['title'])}">
  <defs>
    <linearGradient id="cbg-{slug}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t['surface']}" />
      <stop offset="100%" stop-color="{t['surface2']}" />
    </linearGradient>
    <radialGradient id="cglow-{slug}" cx="92%" cy="10%" r="52%">
      <stop offset="0%" stop-color="{acc}" stop-opacity="{t['glow_opacity']}" />
      <stop offset="100%" stop-color="{acc}" stop-opacity="0" />
    </radialGradient>
    <clipPath id="cclip-{slug}">
      <rect x="1" y="1" width="438" height="156" rx="14" />
    </clipPath>
  </defs>
  <style><![CDATA[
    .mono {{ font-family: {FONT_MONO}; }}
    .sans {{ font-family: {FONT_SANS}; }}
  ]]></style>

  <g clip-path="url(#cclip-{slug})">
    <rect x="0" y="0" width="440" height="158" fill="url(#cbg-{slug})" />
    <rect x="0" y="0" width="440" height="158" fill="url(#cglow-{slug})" />
    <rect x="0" y="0" width="440" height="2.5" fill="{acc}" opacity="0.75" />

    <!-- Icon Container -->
    <rect x="20" y="16" width="36" height="36" rx="10" fill="{t['inset']}" stroke="{t['border_hi']}" stroke-width="1" />
    <g>
      {icon_svg}
    </g>

    <!-- Title & Micro Badge -->
    <text class="sans" x="68" y="33" font-size="16.5" font-weight="700" fill="{t['text']}">{html.escape(proj['title'])}</text>
    <text class="mono" x="68" y="48.5" font-size="9.5" font-weight="600" fill="{acc}" letter-spacing="0.8">{html.escape(proj['badge'])}</text>

    <!-- External Arrow -->
    <text class="mono" x="418" y="34" font-size="15" fill="{t['muted']}" text-anchor="end">&#x2197;</text>

    <!-- Description -->
    <text class="sans" x="20" y="79" font-size="12.5" font-weight="500" fill="{t['text']}">{html.escape(proj['line1'])}</text>
    <text class="sans" x="20" y="98" font-size="11.8" fill="{t['sub']}">{html.escape(proj['line2'])}</text>

    <!-- Pills -->
    {pills_block}

    <!-- Language Dot -->
    <circle cx="{dot_x:.1f}" cy="129" r="3.6" fill="{acc}" />
    <text class="mono" x="420" y="132.5" font-size="10.2" fill="{t['sub']}" text-anchor="end">{html.escape(proj['lang'])}</text>
  </g>

  <rect x="1" y="1" width="438" height="156" rx="14" fill="none" stroke="{t['border_hi']}" stroke-width="1" />
</svg>
'''


def render_footer(mode: str) -> str:
    t = THEMES[mode]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="62" viewBox="0 0 900 62" role="img" aria-label="stipic159 footer">
  <defs>
    <linearGradient id="fbg" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t['surface']}" />
      <stop offset="100%" stop-color="{t['surface2']}" />
    </linearGradient>
    <linearGradient id="sweepGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t['cyan']}" stop-opacity="0" />
      <stop offset="50%" stop-color="{t['violet']}" stop-opacity="0.95" />
      <stop offset="100%" stop-color="{t['rust']}" stop-opacity="0" />
    </linearGradient>
    <clipPath id="fclip">
      <rect x="1" y="1" width="898" height="60" rx="12" />
    </clipPath>
  </defs>
  <style><![CDATA[
    .mono {{ font-family: {FONT_MONO}; }}
    @keyframes sweep {{
      0% {{ transform: translateX(-260px); }}
      100% {{ transform: translateX(920px); }}
    }}
    .sweeper {{ animation: sweep 5.2s linear infinite; }}
  ]]></style>
  <g clip-path="url(#fclip)">
    <rect x="0" y="0" width="900" height="62" fill="url(#fbg)" />
    <rect class="sweeper" x="0" y="0" width="240" height="2.2" fill="url(#sweepGrad)" />
    <circle cx="24" cy="31" r="3.5" fill="{t['violet']}" />
    <text class="mono" x="38" y="34.5" font-size="11" fill="{t['sub']}">OSS CONTRIBUTION · <tspan fill="{t['text']}" font-weight="600">aeviww/yandex-music-client</tspan> (PR #12 merged)</text>
    <text class="mono" x="876" y="34.5" font-size="10.8" fill="{t['muted']}" text-anchor="end">stipic159 // crafted svgs · 2026</text>
  </g>
  <rect x="1" y="1" width="898" height="60" rx="12" fill="none" stroke="{t['border_hi']}" stroke-width="1" />
</svg>
'''


def write_and_validate(path: Path, content: str) -> None:
    ET.fromstring(content.encode("utf-8"))
    path.write_text(content, encoding="utf-8", newline="\n")


def main() -> None:
    for mode in ("dark", "light"):
        write_and_validate(ASSETS / f"hero-{mode}.svg", render_hero(mode))
        write_and_validate(ASSETS / f"featured-max-rust-{mode}.svg", render_featured_max_rust(mode))
        write_and_validate(ASSETS / f"footer-{mode}.svg", render_footer(mode))
        for proj in PROJECTS:
            write_and_validate(CARDS / f"{proj['slug']}-{mode}.svg", render_card(proj, mode))
    print("Generated and validated all SVGs successfully.")


if __name__ == "__main__":
    main()
