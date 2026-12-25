"""Design tokens, Light/Dark CSS themes, inline Lucide SVG icons, and safe HTML renderers.
Built following ui-ux-pro-max-skill guidelines:
- Style: Minimalism & Swiss Bento Grid (crisp 1px borders, soft shadows, clean whitespace)
- Light Palette: Institutional Navy (#1E3A5F) + Royal Blue (#2563EB) on Slate canvas (#F8FAFC)
- Dark Palette: Calm Midnight Slate (#0B1120 / #111827) + Sky Blue headings (#93C5FD) + Royal Blue CTA (#2563EB)
- Typography: Be Vietnam Pro (Vietnamese native) + JetBrains Mono (code)
- Accessibility: WCAG AA 4.5:1+ contrast in BOTH themes, visible :focus-visible rings, prefers-reduced-motion
"""

from __future__ import annotations

import html
import re
from typing import Any

import streamlit as st

_ICONS: dict[str, str] = {
    "home": '<path d="M3 10.5 12 3l9 7.5"/><path d="M5 9.5V19a1 1 0 0 0 1 1h4v-6h4v6h4a1 1 0 0 0 1-1V9.5"/>',
    "book": '<path d="M4 19.5v-15A2.5 2.5 0 0 1 6.5 2H20v20H6.5a2.5 2.5 0 0 1 0-5H20"/>',
    "target": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1.5"/>',
    "file-text": '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6"/><path d="M16 13H8"/><path d="M16 17H8"/><path d="M10 9H8"/>',
    "bookmark": '<path d="m19 21-7-4-7 4V5a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2z"/>',
    "check": '<path d="M20 6 9 17l-5-5"/>',
    "check-circle": '<circle cx="12" cy="12" r="9"/><path d="m9 12 2 2 4-4"/>',
    "x-circle": '<circle cx="12" cy="12" r="9"/><path d="m15 9-6 6"/><path d="m9 9 6 6"/>',
    "alert": '<path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3Z"/><path d="M12 9v4"/><path d="M12 17h.01"/>',
    "globe": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18"/><path d="M12 3a14 14 0 0 1 0 18 14 14 0 0 1 0-18"/>',
    "code": '<polyline points="16 18 22 12 16 6"/><polyline points="8 6 2 12 8 18"/>',
    "palette": '<circle cx="13.5" cy="6.5" r=".8"/><circle cx="17.5" cy="10.5" r=".8"/><circle cx="8.5" cy="7.5" r=".8"/><circle cx="6.5" cy="12.5" r=".8"/><path d="M12 2C6.5 2 2 6.5 2 12s4.5 10 10 10c.926 0 1.648-.746 1.648-1.688 0-.437-.18-.835-.437-1.125-.29-.289-.438-.652-.438-1.125a1.64 1.64 0 0 1 1.668-1.668h1.996c3.051 0 5.555-2.503 5.555-5.554C21.965 6.012 17.461 2 12 2z"/>',
    "terminal": '<polyline points="4 17 10 11 4 5"/><line x1="12" x2="20" y1="19" y2="19"/>',
    "server": '<rect width="20" height="8" x="2" y="2" rx="2"/><rect width="20" height="8" x="2" y="14" rx="2"/><line x1="6" x2="6.01" y1="6" y2="6"/><line x1="6" x2="6.01" y1="18" y2="18"/>',
    "database": '<ellipse cx="12" cy="5" rx="8" ry="3"/><path d="M4 5v14c0 1.66 3.58 3 8 3s8-1.34 8-3V5"/><path d="M4 12c0 1.66 3.58 3 8 3s8-1.34 8-3"/>',
    "layers": '<polygon points="12 2 2 7 12 12 22 7 12 2"/><polyline points="2 17 12 22 22 17"/><polyline points="2 12 12 17 22 12"/>',
    "cookie": '<path d="M12 2a10 10 0 1 0 10 10 4 4 0 0 1-5-5 4 4 0 0 1-5-5"/><path d="M8.5 8.5v.01"/><path d="M16 15.5v.01"/><path d="M12 12v.01"/><path d="M11 17v.01"/><path d="M7 14v.01"/>',
    "webhook": '<path d="M18 16.98h-5.99c-1.1 0-1.95.94-2.48 1.9A4 4 0 0 1 2 17c.01-.7.2-1.4.57-2"/><path d="m6 17 3.13-5.78c.53-.97.1-2.18-.5-3.1a4 4 0 1 1 6.89-4.06"/><path d="m12 6 3.13 5.73C15.66 12.7 16.9 13 18 13a4 4 0 0 1 0 8"/>',
    "search": '<circle cx="11" cy="11" r="7"/><path d="m21 21-4.3-4.3"/>',
    "git-branch": '<line x1="6" x2="6" y1="3" y2="15"/><circle cx="18" cy="6" r="3"/><circle cx="6" cy="18" r="3"/><path d="M18 9a9 9 0 0 1-9 9"/>',
    "shield": '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="m9 12 2 2 4-4"/>',
    "clock": '<circle cx="12" cy="12" r="9"/><polyline points="12 7 12 12 15 15"/>',
    "award": '<circle cx="12" cy="8" r="6"/><path d="M15.477 12.89 17 22l-5-3-5 3 1.523-9.11"/>',
    "lightbulb": '<path d="M15 14c.2-1 .7-1.7 1.5-2.5 1-.9 1.5-2.2 1.5-3.5A6 6 0 0 0 6 8c0 1 .2 2.2 1.5 3.5.7.7 1.3 1.5 1.5 2.5"/><path d="M9 18h6"/><path d="M10 22h4"/>',
    "info": '<circle cx="12" cy="12" r="9"/><path d="M12 16v-4"/><path d="M12 8h.01"/>',
    "sun": '<circle cx="12" cy="12" r="4"/><path d="M12 2v2"/><path d="M12 20v2"/><path d="m4.93 4.93 1.41 1.41"/><path d="m17.66 17.66 1.41 1.41"/><path d="M2 12h2"/><path d="M20 12h2"/><path d="m6.34 17.66-1.41 1.41"/><path d="m19.07 4.93-1.41 1.41"/>',
    "moon": '<path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/>',
}

_LIGHT_TOKENS = """
    color-scheme: light;
    --ltw-bg: #F8FAFC;
    --ltw-header-bg: rgba(248, 250, 252, 0.88);
    --ltw-surface: #FFFFFF;
    --ltw-surface-alt: #FAFCFF;
    --ltw-muted: #F1F5F9;
    --ltw-hover-row: #F8FAFC;
    --ltw-border: #E2E8F0;
    --ltw-border-strong: #CBD5E1;
    --ltw-primary: #1E3A5F;
    --ltw-primary-solid: #1E3A5F;
    --ltw-accent: #2563EB;
    --ltw-accent-hover: #1D4ED8;
    --ltw-accent-soft: #EFF6FF;
    --ltw-accent-border: #BFDBFE;
    --ltw-accent-border-strong: #93C5FD;
    --ltw-text: #0F172A;
    --ltw-text-secondary: #475569;
    --ltw-text-muted: #64748B;
    --ltw-code-bg: #F1F5F9;
    --ltw-code-text: #0F172A;
    --ltw-code-border: #E2E8F0;
    --ltw-code-block-bg: #F1F5F9;
    --ltw-track: #E2E8F0;
    --ltw-success: #047857;
    --ltw-success-bg: #ECFDF5;
    --ltw-success-border: #6EE7B7;
    --ltw-success-bar: #059669;
    --ltw-error: #B91C1C;
    --ltw-error-bg: #FEF2F2;
    --ltw-error-border: #FCA5A5;
    --ltw-error-bar: #DC2626;
    --ltw-warn: #92400E;
    --ltw-warn-bg: #FFFBEB;
    --ltw-warn-border: #FCD34D;
    --ltw-warn-bar: #D97706;
    --ltw-navy-bg: #EBF1F8;
    --ltw-navy-text: #1E3A5F;
    --ltw-navy-border: #C7D7EA;
    --ltw-blue-bg: #EFF6FF;
    --ltw-blue-text: #1D4ED8;
    --ltw-blue-border: #BFDBFE;
    --ltw-slate-bg: #F1F5F9;
    --ltw-slate-text: #334155;
    --ltw-slate-border: #E2E8F0;
    --ltw-shadow: 0 1px 3px rgba(15, 23, 42, 0.05), 0 1px 2px rgba(15, 23, 42, 0.03);
    --ltw-hero-shadow: 0 10px 25px -10px rgba(30, 58, 95, 0.35);
    --ltw-radio-hover-bg: #F8FAFF;
    --ltw-wrong-bar: #94A3B8;
"""

_DARK_TOKENS = """
    color-scheme: dark;
    --ltw-bg: #0B1120;
    --ltw-header-bg: rgba(11, 17, 32, 0.88);
    --ltw-surface: #111827;
    --ltw-surface-alt: #0F172A;
    --ltw-muted: #1E293B;
    --ltw-hover-row: #1E293B;
    --ltw-border: #1F2937;
    --ltw-border-strong: #334155;
    --ltw-primary: #93C5FD;
    --ltw-primary-solid: #2563EB;
    --ltw-accent: #60A5FA;
    --ltw-accent-hover: #3B82F6;
    --ltw-accent-soft: #172554;
    --ltw-accent-border: #1E40AF;
    --ltw-accent-border-strong: #3B82F6;
    --ltw-text: #F8FAFC;
    --ltw-text-secondary: #CBD5E1;
    --ltw-text-muted: #94A3B8;
    --ltw-code-bg: #1E293B;
    --ltw-code-text: #E2E8F0;
    --ltw-code-border: #334155;
    --ltw-code-block-bg: #0F172A;
    --ltw-track: #1E293B;
    --ltw-success: #6EE7B7;
    --ltw-success-bg: #052E16;
    --ltw-success-border: #047857;
    --ltw-success-bar: #10B981;
    --ltw-error: #FCA5A5;
    --ltw-error-bg: #450A0A;
    --ltw-error-border: #991B1B;
    --ltw-error-bar: #EF4444;
    --ltw-warn: #FCD34D;
    --ltw-warn-bg: #422006;
    --ltw-warn-border: #92400E;
    --ltw-warn-bar: #F59E0B;
    --ltw-navy-bg: #172554;
    --ltw-navy-text: #BFDBFE;
    --ltw-navy-border: #1E40AF;
    --ltw-blue-bg: #1E293B;
    --ltw-blue-text: #93C5FD;
    --ltw-blue-border: #2563EB;
    --ltw-slate-bg: #1E293B;
    --ltw-slate-text: #CBD5E1;
    --ltw-slate-border: #334155;
    --ltw-shadow: 0 2px 6px rgba(0, 0, 0, 0.35);
    --ltw-hero-shadow: 0 12px 30px -10px rgba(0, 0, 0, 0.65);
    --ltw-radio-hover-bg: #1E293B;
    --ltw-wrong-bar: #475569;
"""

_DARK_WIDGET_OVERRIDES = """
    /* Ensure native Streamlit widgets match Dark Mode cleanly */
    .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] {
        background-color: var(--ltw-bg) !important;
        color: var(--ltw-text) !important;
    }
    [data-testid="stMarkdownContainer"],
    [data-testid="stMarkdownContainer"] p,
    [data-testid="stMarkdownContainer"] li,
    [data-testid="stWidgetLabel"] p,
    [data-testid="stWidgetLabel"] label,
    .stCaption, [data-testid="stCaptionContainer"] p,
    [data-testid="stCheckbox"] label span {
        color: var(--ltw-text) !important;
    }
    .stCaption, [data-testid="stCaptionContainer"] p {
        color: var(--ltw-text-muted) !important;
    }

    /* Inputs, Text, Number, Selectboxes, Multiselects */
    [data-baseweb="input"],
    [data-baseweb="input"] > div,
    [data-baseweb="base-input"],
    [data-baseweb="textarea"],
    [data-baseweb="select"] > div {
        background-color: var(--ltw-surface) !important;
        border-color: var(--ltw-border-strong) !important;
        color: var(--ltw-text) !important;
    }
    [data-baseweb="input"] input,
    [data-baseweb="textarea"] textarea,
    [data-baseweb="select"] span,
    [data-baseweb="select"] div {
        color: var(--ltw-text) !important;
    }
    [data-baseweb="input"] input::placeholder {
        color: var(--ltw-text-muted) !important;
    }
    [data-baseweb="select"] svg {
        fill: var(--ltw-text-secondary) !important;
        color: var(--ltw-text-secondary) !important;
    }
    /* Dropdown popovers & menus */
    [data-baseweb="popover"],
    [data-baseweb="popover"] > div,
    ul[role="listbox"],
    ul[role="listbox"] li {
        background-color: var(--ltw-surface) !important;
        color: var(--ltw-text) !important;
        border-color: var(--ltw-border-strong) !important;
    }
    ul[role="listbox"] li:hover,
    ul[role="listbox"] li[aria-selected="true"] {
        background-color: var(--ltw-muted) !important;
    }
    /* Multiselect tags */
    [data-baseweb="tag"] {
        background-color: var(--ltw-accent-soft) !important;
        color: var(--ltw-primary) !important;
        border: 1px solid var(--ltw-accent-border) !important;
    }

    /* Containers with border & Expanders */
    [data-testid="stVerticalBlockBorderWrapper"],
    [data-testid="stExpander"] details {
        background-color: var(--ltw-surface) !important;
        border-color: var(--ltw-border-strong) !important;
    }
    [data-testid="stExpander"] summary,
    [data-testid="stExpander"] summary p,
    [data-testid="stExpander"] summary svg {
        color: var(--ltw-text) !important;
        fill: var(--ltw-text) !important;
    }
    [data-testid="stExpander"] summary:hover {
        background-color: var(--ltw-muted) !important;
    }

    /* Secondary buttons */
    .stButton > button[kind="secondary"],
    .stDownloadButton > button {
        background-color: var(--ltw-surface) !important;
        border-color: var(--ltw-border-strong) !important;
        color: var(--ltw-text) !important;
    }
    .stButton > button[kind="secondary"]:hover,
    .stDownloadButton > button:hover {
        background-color: var(--ltw-muted) !important;
        border-color: var(--ltw-accent) !important;
        color: var(--ltw-accent) !important;
    }
    .stButton > button:disabled {
        background-color: #0F172A !important;
        border-color: #1F2937 !important;
        color: #475569 !important;
    }

    /* Code blocks */
    [data-testid="stCode"],
    [data-testid="stCode"] pre,
    [data-testid="stCodeBlock"],
    [data-testid="stCodeBlock"] pre {
        background-color: var(--ltw-code-block-bg) !important;
        border: 1px solid var(--ltw-code-border) !important;
        color: #E2E8F0 !important;
    }
    [data-testid="stCode"] code span,
    [data-testid="stCodeBlock"] code span {
        filter: brightness(1.38) saturate(1.1);
    }

    /* Tabs */
    button[data-baseweb="tab"] {
        color: var(--ltw-text-secondary) !important;
    }
    button[data-baseweb="tab"][aria-selected="true"] {
        color: var(--ltw-primary) !important;
    }

    /* Alerts & info/warning/success boxes */
    [data-testid="stAlert"] {
        background-color: var(--ltw-surface) !important;
        border: 1px solid var(--ltw-border-strong) !important;
    }
    [data-testid="stAlert"] p {
        color: var(--ltw-text) !important;
    }

    /* Sidebar collapse button & toolbar icons */
    header[data-testid="stHeader"] button,
    header[data-testid="stHeader"] svg {
        color: var(--ltw-text-secondary) !important;
        fill: var(--ltw-text-secondary) !important;
    }
    /* Radio dot inner/outer subtle polish */
    [data-testid="stRadio"] div[role="radiogroup"] label div[data-testid="stMarkdownContainer"] p {
        color: var(--ltw-text) !important;
    }
"""


def icon_svg(name: str, size: int = 18, color: str = "currentColor", extra_class: str = "") -> str:
    body = _ICONS.get(name, _ICONS["book"])
    cls = f' class="{extra_class}"' if extra_class else ""
    return (
        f'<svg{cls} xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" '
        f'viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="1.85" '
        f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" '
        f'style="flex-shrink:0;display:inline-block;vertical-align:middle;">{body}</svg>'
    )


def rich_html(text: str) -> str:
    """Safely escape raw HTML first, then render inline `code`, **bold**, *italic*, and linebreaks."""
    if not text:
        return ""
    escaped = html.escape(str(text))
    code_tokens: list[str] = []

    def _save_code(match: re.Match[str]) -> str:
        idx = len(code_tokens)
        code_tokens.append(f'<code class="ltw-inline-code">{match.group(1)}</code>')
        return f"@@CODE_{idx}@@"

    escaped = re.sub(r"`([^`]+)`", _save_code, escaped)
    escaped = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", escaped)
    escaped = re.sub(r"(?<!\*)\*([^*\n]+)\*(?!\*)", r"<em>\1</em>", escaped)
    escaped = escaped.replace("\n", "<br/>")
    for idx, token in enumerate(code_tokens):
        escaped = escaped.replace(f"@@CODE_{idx}@@", token)
    return escaped


def format_radio_label(key: str, text: str) -> str:
    """Safely format MCQ option text for Streamlit st.radio so $, _, and HTML tags never break."""
    clean = str(text)
    if ("<" in clean and ">" in clean) or ("$" in clean and "`" not in clean):
        if "`" not in clean:
            return f"{key}. `{clean}`"
    parts = re.split(r"(`[^`]*`)", clean)
    out = []
    for i, part in enumerate(parts):
        if i % 2 == 1:
            out.append(part)
        else:
            out.append(part.replace("$", r"\$").replace("<", r"\<").replace(">", r"\>"))
    return f"{key}. " + "".join(out)


def inject_css(theme: str = "light") -> None:
    is_dark = theme == "dark"
    tokens = _DARK_TOKENS if is_dark else _LIGHT_TOKENS
    extra_dark = _DARK_WIDGET_OVERRIDES if is_dark else ""

    st.markdown(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap');

        :root {{
            {tokens}
            --ltw-radius: 14px;
            --ltw-radius-sm: 10px;
            --ltw-font: 'Be Vietnam Pro', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            --ltw-mono: 'JetBrains Mono', Consolas, 'Courier New', monospace;
        }}

        html, body, [class*="css"], .stApp {{
            font-family: var(--ltw-font) !important;
            color: var(--ltw-text);
            background-color: var(--ltw-bg);
        }}

        .main .block-container {{
            max-width: 1120px;
            padding-top: 1.5rem;
            padding-bottom: 3rem;
        }}

        footer, #MainMenu {{ visibility: hidden; }}
        header[data-testid="stHeader"] {{
            background: var(--ltw-header-bg);
            backdrop-filter: blur(8px);
        }}

        /* Sidebar */
        section[data-testid="stSidebar"] {{
            background-color: var(--ltw-surface);
            border-right: 1px solid var(--ltw-border);
        }}
        section[data-testid="stSidebar"] > div:first-child {{
            padding-top: 1.2rem;
        }}

        /* Focus visibility (WCAG AA) */
        button:focus-visible, a:focus-visible, input:focus-visible,
        textarea:focus-visible, select:focus-visible, [tabindex]:focus-visible {{
            outline: 2px solid var(--ltw-accent) !important;
            outline-offset: 2px !important;
        }}

        /* Sidebar navigation radio (vertical only — keep horizontal theme toggle crisp!) */
        section[data-testid="stSidebar"] .stRadio > div[role="radiogroup"]:not([aria-orientation="horizontal"]) {{
            gap: 0.3rem;
        }}
        section[data-testid="stSidebar"] .stRadio > div[role="radiogroup"]:not([aria-orientation="horizontal"]) label {{
            display: flex;
            align-items: center;
            width: 100%;
            padding: 0.62rem 0.85rem;
            border-radius: var(--ltw-radius-sm);
            border: 1px solid transparent;
            color: var(--ltw-text-secondary);
            font-weight: 500;
            font-size: 0.94rem;
            cursor: pointer;
            transition: background-color 180ms ease, border-color 180ms ease, color 180ms ease;
        }}
        section[data-testid="stSidebar"] .stRadio > div[role="radiogroup"]:not([aria-orientation="horizontal"]) label:hover {{
            background-color: var(--ltw-muted);
            color: var(--ltw-text);
        }}
        section[data-testid="stSidebar"] .stRadio > div[role="radiogroup"]:not([aria-orientation="horizontal"]) label:has(input:checked) {{
            background-color: var(--ltw-accent-soft);
            border-color: var(--ltw-accent-border);
            color: var(--ltw-primary);
            font-weight: 700;
        }}
        section[data-testid="stSidebar"] .stRadio > div[role="radiogroup"]:not([aria-orientation="horizontal"]) label > div:first-child {{
            display: none;
        }}

        /* Buttons */
        .stButton > button {{
            font-family: var(--ltw-font) !important;
            border-radius: var(--ltw-radius-sm);
            font-weight: 600;
            min-height: 42px;
            border: 1px solid var(--ltw-border-strong);
            transition: background-color 180ms ease, border-color 180ms ease, color 180ms ease, box-shadow 180ms ease;
            cursor: pointer;
        }}
        .stButton > button:hover {{
            border-color: var(--ltw-accent);
            color: var(--ltw-accent);
        }}
        .stButton > button[kind="primary"] {{
            background-color: var(--ltw-primary-solid);
            border-color: var(--ltw-primary-solid);
            color: #FFFFFF;
        }}
        .stButton > button[kind="primary"]:hover {{
            background-color: var(--ltw-accent-hover);
            border-color: var(--ltw-accent-hover);
            color: #FFFFFF;
            box-shadow: 0 4px 12px rgba(37, 99, 235, 0.25);
        }}

        /* Theme switcher active pill polish */
        .ltw-theme-label {{
            display: flex;
            align-items: center;
            gap: 0.4rem;
            font-size: 0.78rem;
            font-weight: 700;
            color: var(--ltw-text-muted);
            text-transform: uppercase;
            letter-spacing: 0.05em;
            margin: 0.9rem 0 0.35rem 0.1rem;
        }}

        /* Quiz Radio Options */
        .main .stRadio > div[role="radiogroup"] {{
            gap: 0.55rem;
            margin-top: 0.35rem;
        }}
        .main .stRadio > div[role="radiogroup"] > label {{
            background-color: var(--ltw-surface);
            border: 1px solid var(--ltw-border);
            border-radius: var(--ltw-radius-sm);
            padding: 0.78rem 1rem;
            cursor: pointer;
            transition: border-color 160ms ease, background-color 160ms ease;
            width: 100%;
            box-shadow: 0 1px 2px rgba(15, 23, 42, 0.02);
        }}
        .main .stRadio > div[role="radiogroup"] > label:hover {{
            border-color: var(--ltw-accent-border-strong);
            background-color: var(--ltw-radio-hover-bg);
        }}
        .main .stRadio > div[role="radiogroup"] > label:has(input:checked) {{
            border-color: var(--ltw-accent);
            background-color: var(--ltw-accent-soft);
            box-shadow: 0 0 0 1px var(--ltw-accent);
        }}
        .main .stRadio > div[role="radiogroup"] > label p {{
            font-size: 0.96rem;
            line-height: 1.5;
            color: var(--ltw-text);
            margin: 0;
        }}
        .main .stRadio code, .ltw-inline-code, code {{
            font-family: var(--ltw-mono) !important;
            font-size: 0.87em;
            background-color: var(--ltw-code-bg);
            color: var(--ltw-code-text);
            padding: 0.12rem 0.38rem;
            border-radius: 5px;
            border: 1px solid var(--ltw-code-border);
        }}
        .stCodeBlock pre, .stCodeBlock code {{
            font-family: var(--ltw-mono) !important;
            font-size: 0.88rem !important;
            line-height: 1.55 !important;
            background: transparent !important;
            border: none !important;
            padding: 0 !important;
        }}

        /* Brand & Hero */
        .ltw-brand {{
            padding: 0.25rem 0.1rem 1rem 0.1rem;
            border-bottom: 1px solid var(--ltw-border);
            margin-bottom: 1rem;
            display: flex;
            align-items: center;
            gap: 0.7rem;
        }}
        .ltw-brand-mark {{
            width: 38px;
            height: 38px;
            border-radius: 10px;
            background: linear-gradient(135deg, #1E3A5F 0%, #2563EB 100%);
            color: #FFFFFF;
            display: flex;
            align-items: center;
            justify-content: center;
            flex-shrink: 0;
        }}
        .ltw-brand-title {{
            font-size: 1rem;
            font-weight: 800;
            color: var(--ltw-primary);
            line-height: 1.2;
            letter-spacing: -0.01em;
        }}
        .ltw-brand-sub {{
            font-size: 0.78rem;
            color: var(--ltw-text-secondary);
            font-weight: 500;
        }}

        .ltw-hero {{
            background: linear-gradient(135deg, #1E3A5F 0%, #1E40AF 65%, #2563EB 100%);
            color: #FFFFFF;
            border-radius: 18px;
            padding: 1.6rem 1.8rem;
            margin-bottom: 1.25rem;
            box-shadow: var(--ltw-hero-shadow);
            position: relative;
            overflow: hidden;
        }}
        .ltw-hero-eyebrow {{
            display: inline-flex;
            align-items: center;
            gap: 0.4rem;
            font-size: 0.76rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            background: rgba(255, 255, 255, 0.14);
            border: 1px solid rgba(255, 255, 255, 0.22);
            padding: 0.25rem 0.65rem;
            border-radius: 999px;
            margin-bottom: 0.7rem;
        }}
        .ltw-hero h1 {{
            font-size: 1.65rem !important;
            font-weight: 800 !important;
            color: #FFFFFF !important;
            margin: 0 0 0.4rem 0 !important;
            padding: 0 !important;
            letter-spacing: -0.02em;
            line-height: 1.25;
        }}
        .ltw-hero p {{
            color: rgba(255, 255, 255, 0.9);
            font-size: 0.96rem;
            line-height: 1.55;
            margin: 0;
            max-width: 720px;
        }}

        /* Section page header */
        .ltw-page-header {{
            margin-bottom: 1.15rem;
            padding-bottom: 0.85rem;
            border-bottom: 1px solid var(--ltw-border);
        }}
        .ltw-page-header h1 {{
            display: flex;
            align-items: center;
            gap: 0.55rem;
            font-size: 1.48rem !important;
            font-weight: 800 !important;
            color: var(--ltw-primary) !important;
            margin: 0 0 0.25rem 0 !important;
            padding: 0 !important;
            letter-spacing: -0.02em;
        }}
        .ltw-page-header p {{
            margin: 0;
            font-size: 0.93rem;
            color: var(--ltw-text-secondary);
        }}

        /* KPI Bento cards */
        .ltw-kpi {{
            background: var(--ltw-surface);
            border: 1px solid var(--ltw-border);
            border-radius: var(--ltw-radius);
            padding: 1.05rem 1.15rem;
            box-shadow: var(--ltw-shadow);
            height: 100%;
            transition: border-color 180ms ease;
        }}
        .ltw-kpi:hover {{
            border-color: var(--ltw-border-strong);
        }}
        .ltw-kpi-top {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            margin-bottom: 0.5rem;
        }}
        .ltw-kpi-label {{
            font-size: 0.82rem;
            font-weight: 600;
            color: var(--ltw-text-secondary);
        }}
        .ltw-kpi-icon {{
            width: 32px;
            height: 32px;
            border-radius: 8px;
            display: flex;
            align-items: center;
            justify-content: center;
        }}
        .ltw-kpi-icon.tone-blue {{ background: var(--ltw-blue-bg); color: var(--ltw-blue-text); }}
        .ltw-kpi-icon.tone-green {{ background: var(--ltw-success-bg); color: var(--ltw-success); }}
        .ltw-kpi-icon.tone-red {{ background: var(--ltw-error-bg); color: var(--ltw-error); }}
        .ltw-kpi-icon.tone-amber {{ background: var(--ltw-warn-bg); color: var(--ltw-warn); }}
        .ltw-kpi-icon.tone-navy {{ background: var(--ltw-navy-bg); color: var(--ltw-navy-text); }}

        .ltw-kpi-val {{
            font-family: var(--ltw-mono);
            font-size: 1.55rem;
            font-weight: 700;
            color: var(--ltw-text);
            line-height: 1.15;
        }}
        .ltw-kpi-sub {{
            font-size: 0.78rem;
            color: var(--ltw-text-secondary);
            margin-top: 0.28rem;
        }}

        /* Cards & Progress bars */
        .ltw-card {{
            background: var(--ltw-surface);
            border: 1px solid var(--ltw-border);
            border-radius: var(--ltw-radius);
            padding: 1.2rem 1.35rem;
            box-shadow: var(--ltw-shadow);
            margin-bottom: 0.9rem;
        }}
        .ltw-chapter-card {{
            background: var(--ltw-surface);
            border: 1px solid var(--ltw-border);
            border-radius: var(--ltw-radius);
            padding: 1rem 1.1rem;
            box-shadow: var(--ltw-shadow);
            margin-bottom: 0.5rem;
            transition: border-color 180ms ease;
        }}
        .ltw-chapter-card:hover {{
            border-color: var(--ltw-accent-border-strong);
        }}
        .ltw-progress-track {{
            width: 100%;
            height: 7px;
            background: var(--ltw-track);
            border-radius: 999px;
            overflow: hidden;
            margin: 0.55rem 0 0.35rem 0;
        }}
        .ltw-progress-fill {{
            height: 100%;
            background: linear-gradient(90deg, #1E3A5F 0%, #2563EB 100%);
            border-radius: 999px;
            transition: width 260ms ease;
        }}
        .ltw-progress-fill.good {{
            background: linear-gradient(90deg, #059669 0%, #10B981 100%);
        }}
        .ltw-progress-fill.warn {{
            background: linear-gradient(90deg, #D97706 0%, #F59E0B 100%);
        }}

        /* Badges */
        .ltw-badges {{
            display: flex;
            flex-wrap: wrap;
            gap: 0.4rem;
            align-items: center;
            margin-bottom: 0.65rem;
        }}
        .ltw-badge {{
            display: inline-flex;
            align-items: center;
            gap: 0.3rem;
            font-size: 0.75rem;
            font-weight: 600;
            padding: 0.2rem 0.58rem;
            border-radius: 999px;
            border: 1px solid transparent;
            line-height: 1.3;
        }}
        .ltw-badge-navy {{ background: var(--ltw-navy-bg); color: var(--ltw-navy-text); border-color: var(--ltw-navy-border); }}
        .ltw-badge-blue {{ background: var(--ltw-blue-bg); color: var(--ltw-blue-text); border-color: var(--ltw-blue-border); }}
        .ltw-badge-slate {{ background: var(--ltw-slate-bg); color: var(--ltw-slate-text); border-color: var(--ltw-slate-border); }}
        .ltw-badge-green {{ background: var(--ltw-success-bg); color: var(--ltw-success); border-color: var(--ltw-success-border); }}
        .ltw-badge-red {{ background: var(--ltw-error-bg); color: var(--ltw-error); border-color: var(--ltw-error-border); }}
        .ltw-badge-amber {{ background: var(--ltw-warn-bg); color: var(--ltw-warn); border-color: var(--ltw-warn-border); }}

        /* Question Card */
        .ltw-q-card {{
            background: var(--ltw-surface);
            border: 1px solid var(--ltw-border);
            border-radius: var(--ltw-radius);
            padding: 1.25rem 1.4rem;
            box-shadow: var(--ltw-shadow);
            margin-bottom: 0.6rem;
        }}
        .ltw-q-text {{
            font-size: 1.05rem;
            font-weight: 600;
            color: var(--ltw-text);
            line-height: 1.6;
            margin: 0.2rem 0 0 0;
        }}

        /* Explanation Box */
        .ltw-expl-wrap {{
            border: 1px solid var(--ltw-border);
            border-radius: var(--ltw-radius);
            background: var(--ltw-surface);
            padding: 1.1rem 1.25rem;
            margin-top: 0.85rem;
            margin-bottom: 1rem;
            box-shadow: var(--ltw-shadow);
        }}
        .ltw-verdict {{
            display: flex;
            align-items: center;
            gap: 0.55rem;
            font-size: 0.96rem;
            font-weight: 700;
            padding: 0.65rem 0.9rem;
            border-radius: var(--ltw-radius-sm);
            margin-bottom: 0.85rem;
        }}
        .ltw-verdict.correct {{
            background: var(--ltw-success-bg);
            color: var(--ltw-success);
            border: 1px solid var(--ltw-success-border);
        }}
        .ltw-verdict.wrong {{
            background: var(--ltw-error-bg);
            color: var(--ltw-error);
            border: 1px solid var(--ltw-error-border);
        }}
        .ltw-verdict.skipped {{
            background: var(--ltw-warn-bg);
            color: var(--ltw-warn);
            border: 1px solid var(--ltw-warn-border);
        }}
        .ltw-expl-section-title {{
            font-size: 0.8rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            color: var(--ltw-text-secondary);
            margin: 0.85rem 0 0.4rem 0;
        }}
        .ltw-expl-item {{
            padding: 0.62rem 0.85rem;
            border-radius: var(--ltw-radius-sm);
            margin-bottom: 0.42rem;
            font-size: 0.92rem;
            line-height: 1.55;
            color: var(--ltw-text);
            border: 1px solid var(--ltw-border);
            background: var(--ltw-surface-alt);
        }}
        .ltw-expl-item.is-correct {{
            background: var(--ltw-success-bg);
            border-color: var(--ltw-success-border);
            border-left: 4px solid var(--ltw-success-bar);
        }}
        .ltw-expl-item.is-user-wrong {{
            background: var(--ltw-error-bg);
            border-color: var(--ltw-error-border);
            border-left: 4px solid var(--ltw-error-bar);
        }}
        .ltw-expl-item.is-wrong {{
            background: var(--ltw-surface-alt);
            border-color: var(--ltw-border);
            border-left: 3px solid var(--ltw-wrong-bar);
        }}
        .ltw-expl-head {{
            display: flex;
            align-items: center;
            gap: 0.4rem;
            font-weight: 700;
            font-size: 0.87rem;
            margin-bottom: 0.2rem;
        }}
        .ltw-tip-box {{
            display: flex;
            gap: 0.55rem;
            align-items: flex-start;
            background: var(--ltw-warn-bg);
            border: 1px solid var(--ltw-warn-border);
            border-left: 4px solid var(--ltw-warn-bar);
            color: var(--ltw-warn);
            border-radius: var(--ltw-radius-sm);
            padding: 0.68rem 0.9rem;
            margin-top: 0.7rem;
            font-size: 0.89rem;
            line-height: 1.5;
        }}
        .ltw-tip-box.info {{
            background: var(--ltw-accent-soft);
            border-color: var(--ltw-accent-border);
            border-left-color: var(--ltw-accent);
            color: var(--ltw-primary);
        }}

        /* Theory Tables */
        .ltw-table-wrap {{
            overflow-x: auto;
            margin: 0.6rem 0 0.8rem 0;
            border: 1px solid var(--ltw-border);
            border-radius: var(--ltw-radius-sm);
        }}
        .ltw-table {{
            width: 100%;
            border-collapse: collapse;
            font-size: 0.89rem;
            line-height: 1.5;
            background: var(--ltw-surface);
        }}
        .ltw-table th {{
            background: var(--ltw-muted);
            color: var(--ltw-primary);
            font-weight: 700;
            text-align: left;
            padding: 0.6rem 0.8rem;
            border-bottom: 1px solid var(--ltw-border);
        }}
        .ltw-table td {{
            padding: 0.56rem 0.8rem;
            border-bottom: 1px solid var(--ltw-border);
            color: var(--ltw-text);
            vertical-align: top;
        }}
        .ltw-table tr:last-child td {{ border-bottom: none; }}
        .ltw-table tr:hover td {{ background: var(--ltw-hover-row); }}

        /* Theory bullets */
        .ltw-ul {{
            margin: 0.35rem 0 0.5rem 0;
            padding-left: 1.25rem;
        }}
        .ltw-ul li {{
            font-size: 0.94rem;
            line-height: 1.62;
            color: var(--ltw-text);
            margin-bottom: 0.35rem;
        }}

        /* Dividers */
        .ltw-divider {{
            height: 0.65rem;
            border-bottom: 1px solid var(--ltw-border);
            margin-bottom: 1rem;
        }}

        /* Heading helper classes */
        .ltw-sec-title {{
            font-size: 1.15rem;
            font-weight: 800;
            color: var(--ltw-primary);
            margin: 0.7rem 0 0.6rem 0;
            display: flex;
            align-items: center;
            gap: 0.45rem;
        }}

        {extra_dark}

        @media (prefers-reduced-motion: reduce) {{
            *, *::before, *::after {{
                transition: none !important;
                animation: none !important;
            }}
        }}

        @media (max-width: 768px) {{
            .main .block-container {{
                padding-left: 1rem;
                padding-right: 1rem;
                padding-top: 1rem;
            }}
            .ltw-hero {{ padding: 1.2rem 1.25rem; }}
            .ltw-hero h1 {{ font-size: 1.32rem !important; }}
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_page_header(icon: str, title: str, subtitle: str) -> None:
    st.markdown(
        f'<div class="ltw-page-header">'
        f'<h1>{icon_svg(icon, 24, "var(--ltw-primary)")}<span>{html.escape(title)}</span></h1>'
        f"<p>{html.escape(subtitle)}</p>"
        f"</div>",
        unsafe_allow_html=True,
    )


def render_kpi_card(
    label: str,
    value: str,
    sub: str,
    icon: str,
    tone: str = "blue",
) -> str:
    return (
        f'<div class="ltw-kpi">'
        f'  <div class="ltw-kpi-top">'
        f'    <span class="ltw-kpi-label">{html.escape(label)}</span>'
        f'    <span class="ltw-kpi-icon tone-{tone}">{icon_svg(icon, 18, "currentColor")}</span>'
        f"  </div>"
        f'  <div class="ltw-kpi-val">{html.escape(value)}</div>'
        f'  <div class="ltw-kpi-sub">{html.escape(sub)}</div>'
        f"</div>"
    )


def render_question_card(
    q: dict[str, Any],
    chapter_label: str,
    number_label: str,
    is_bookmarked: bool = False,
) -> None:
    src_badge = (
        f'<span class="ltw-badge ltw-badge-navy">{html.escape(q.get("exam_ref", "Đề thi"))}</span>'
        if q.get("source") == "past_exam"
        else f'<span class="ltw-badge ltw-badge-blue">Tự tạo · {html.escape(q.get("exam_ref", "Theo form đề"))}</span>'
    )
    diff = q.get("difficulty", "Cơ bản")
    diff_cls = {"Cơ bản": "ltw-badge-green", "Trung bình": "ltw-badge-amber", "Nâng cao": "ltw-badge-red"}.get(
        diff, "ltw-badge-slate"
    )
    bm_badge = (
        f'<span class="ltw-badge ltw-badge-amber">{icon_svg("bookmark", 12, "currentColor")} Đã đánh dấu</span>'
        if is_bookmarked
        else ""
    )

    st.markdown(
        f'<div class="ltw-q-card">'
        f'  <div class="ltw-badges">'
        f'    <span class="ltw-badge ltw-badge-slate">{html.escape(number_label)}</span>'
        f'    <span class="ltw-badge ltw-badge-navy">{html.escape(chapter_label)}</span>'
        f'    <span class="ltw-badge {diff_cls}">{html.escape(diff)}</span>'
        f"    {src_badge}"
        f"    {bm_badge}"
        f"  </div>"
        f'  <div class="ltw-q-text">{rich_html(q["question"])}</div>'
        f"</div>",
        unsafe_allow_html=True,
    )
    if q.get("code"):
        st.code(q["code"], language=q.get("code_lang") or None)


def render_detailed_explanation(q: dict[str, Any], user_choice: str | None) -> None:
    """ALWAYS render full explanation for the CORRECT option AND every WRONG option."""
    correct_key = q["correct"]
    is_skipped = user_choice is None or user_choice == ""
    is_correct = user_choice == correct_key

    if is_skipped:
        verdict_html = (
            f'<div class="ltw-verdict skipped">'
            f'{icon_svg("alert", 18, "currentColor")}'
            f"<span>Chưa chọn đáp án — Đáp án đúng là <strong>{correct_key}</strong></span>"
            f"</div>"
        )
    elif is_correct:
        verdict_html = (
            f'<div class="ltw-verdict correct">'
            f'{icon_svg("check-circle", 18, "currentColor")}'
            f"<span>Chính xác! Hai chọn <strong>{user_choice}</strong> — vẫn xem kỹ phân tích cả 4 đáp án bên dưới nhé.</span>"
            f"</div>"
        )
    else:
        verdict_html = (
            f'<div class="ltw-verdict wrong">'
            f'{icon_svg("x-circle", 18, "currentColor")}'
            f"<span>Chưa đúng! Hai chọn <strong>{user_choice}</strong> — Đáp án đúng là <strong>{correct_key}</strong>.</span>"
            f"</div>"
        )

    items_html = [
        '<div class="ltw-expl-section-title">Giải thích đáp án đúng</div>',
        '<div class="ltw-expl-item is-correct">'
        '  <div class="ltw-expl-head" style="color:var(--ltw-success);">'
        f'    {icon_svg("check-circle", 15, "currentColor")}'
        f"    <span>{correct_key}. {rich_html(q['options'][correct_key])}</span>"
        "  </div>"
        f'  <div>{rich_html(q["explanation_correct"])}</div>'
        "</div>",
        '<div class="ltw-expl-section-title">Vì sao các đáp án còn lại sai?</div>',
    ]

    for opt_key in ("A", "B", "C", "D"):
        if opt_key == correct_key:
            continue
        is_user_pick = user_choice == opt_key
        item_cls = "is-user-wrong" if is_user_pick else "is-wrong"
        head_color = "var(--ltw-error)" if is_user_pick else "var(--ltw-text-secondary)"
        tag = " · Hai đã chọn" if is_user_pick else ""
        wrong_text = q["explanations_wrong"].get(opt_key, "")
        items_html.append(
            f'<div class="ltw-expl-item {item_cls}">'
            f'  <div class="ltw-expl-head" style="color:{head_color};">'
            f'    {icon_svg("x-circle", 15, "currentColor")}'
            f"    <span>{opt_key}. {rich_html(q['options'][opt_key])}{tag}</span>"
            "  </div>"
            f"  <div>{rich_html(wrong_text)}</div>"
            "</div>"
        )

    tip_html = ""
    if q.get("tip"):
        tip_html = (
            f'<div class="ltw-tip-box">'
            f'{icon_svg("lightbulb", 17, "currentColor")}'
            f"<div><strong>Mẹo thi / Bẫy hay gặp:</strong> {rich_html(q['tip'])}</div>"
            f"</div>"
        )

    st.markdown(
        f'<div class="ltw-expl-wrap">{verdict_html}{"".join(items_html)}{tip_html}</div>',
        unsafe_allow_html=True,
    )


def render_theory_table(headers: list[str], rows: list[list[str]]) -> None:
    th_html = "".join(f"<th>{rich_html(h)}</th>" for h in headers)
    tr_list = []
    for row in rows:
        tds = "".join(f"<td>{rich_html(cell)}</td>" for cell in row)
        tr_list.append(f"<tr>{tds}</tr>")
    st.markdown(
        f'<div class="ltw-table-wrap"><table class="ltw-table"><thead><tr>{th_html}</tr></thead>'
        f'<tbody>{"".join(tr_list)}</tbody></table></div>',
        unsafe_allow_html=True,
    )
