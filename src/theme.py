"""Sistem desain klinis, tipografi, dan transisi halus GlucoSense.

Terinspirasi dari pola antarmuka diagnostik klinis modern dengan hierarki tipografi tegas,
permukaan porcelain hangat, aksen clinical teal terukur (WCAG AA), dan gerak exponential
ease-out yang menghormati `prefers-reduced-motion`.
"""

from __future__ import annotations

import streamlit as st

BRAND_LOGO_SVG = """
<svg width="36" height="36" viewBox="0 0 36 36" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
  <rect width="36" height="36" rx="10" fill="#0B6E66"/>
  <path d="M18 7.5C18 7.5 11.2 15.1 11.2 20.4C11.2 24.2 14.2 27.2 18 27.2C21.8 27.2 24.8 24.2 24.8 20.4C24.8 15.1 18 7.5 18 7.5Z" stroke="#FFFFFF" stroke-width="2" stroke-linejoin="round"/>
  <path d="M13.8 20.5H16.1L17.4 17.6L19.1 22.8L20.3 20.5H22.2" stroke="#99F6E4" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>
</svg>
""".strip()

CLINICAL_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@500;600&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');

:root {
  --gs-canvas: #F7F9F8;
  --gs-surface: #FFFFFF;
  --gs-sidebar: #EFF4F2;
  --gs-border: #DCE5E2;
  --gs-border-strong: #B8C9C3;
  --gs-ink: #0F1F1C;
  --gs-ink-muted: #445A55;
  --gs-accent: #0B6E66;
  --gs-accent-hover: #085852;
  --gs-accent-soft: #E6F4F1;
  --gs-low-bg: #ECFDF3;
  --gs-low-ink: #15803D;
  --gs-mid-bg: #FFFBEB;
  --gs-mid-ink: #92400E;
  --gs-high-bg: #FEF2F2;
  --gs-high-ink: #B91C1C;
  --gs-radius-card: 14px;
  --gs-radius-control: 10px;
  --gs-ease-expo: cubic-bezier(0.16, 1, 0.3, 1);
}

/* Base typography & browser surface craft */
html, body, [class*="css"], .stApp {
  font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif !important;
  color: var(--gs-ink);
  background-color: var(--gs-canvas);
}

::selection {
  background: #CCFBF1;
  color: var(--gs-ink);
}

/* Trim noisy Streamlit toolbar clutter while keeping sidebar collapse/mobile toggle intact */
#MainMenu, footer, [data-testid="stDecoration"], [data-testid="stStatusWidget"], [data-testid="stHeaderActionElements"] {
  visibility: hidden;
  height: 0;
}

header[data-testid="stHeader"] {
  background: transparent !important;
  backdrop-filter: none !important;
  border-bottom: none !important;
  height: 2.75rem !important;
}

[data-testid="stAppDeployButton"] {
  display: none;
}

/* Main container: full-width responsive canvas with crisp 36px side gutters & unobstructed top margin */
.stMainBlockContainer,
section.main .block-container {
  max-width: 100% !important;
  width: 100% !important;
  padding-top: 2rem !important;
  padding-left: 2.25rem !important;
  padding-right: 2.25rem !important;
  padding-bottom: 3.5rem !important;
}

/* Headings hierarchy */
h1, h2, h3, h4 {
  font-family: 'Plus Jakarta Sans', sans-serif !important;
  color: var(--gs-ink) !important;
  letter-spacing: -0.02em;
  text-wrap: balance;
}

p, li {
  line-height: 1.6;
}

/* Accessible focus ring & pointer / disabled affordance */
a[href],
button:not(:disabled),
[role="tab"],
[role="button"]:not([aria-disabled="true"]),
[role="combobox"]:not([aria-disabled="true"]),
[data-testid="stRadio"] label,
summary {
  cursor: pointer !important;
}

button:disabled,
[aria-disabled="true"],
input:disabled {
  cursor: not-allowed !important;
  opacity: 0.55;
}

a[href]:focus-visible,
button:focus-visible,
input:focus-visible,
select:focus-visible,
[role="tab"]:focus-visible,
[role="combobox"]:focus-visible,
[data-testid="stRadio"] label:has(input:focus-visible),
summary:focus-visible {
  outline: 2px solid var(--gs-accent) !important;
  outline-offset: 2px !important;
}

/* Sidebar styling */
[data-testid="stSidebar"] {
  background-color: var(--gs-sidebar) !important;
  border-right: 1px solid var(--gs-border);
}

[data-testid="stSidebar"] > div:first-child {
  padding-top: 1.25rem;
}

.gs-sidebar-brand {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 4px 0 8px 0;
}

.gs-sidebar-brand-title {
  font-size: 1.2rem;
  font-weight: 700;
  color: var(--gs-ink);
  letter-spacing: -0.025em;
  line-height: 1.15;
}

.gs-sidebar-brand-sub {
  font-size: 0.79rem;
  color: var(--gs-ink-muted);
  margin-top: 2px;
  line-height: 1.35;
}

.gs-sidebar-card {
  background: var(--gs-surface);
  border: 1px solid var(--gs-border);
  border-radius: 12px;
  padding: 14px 15px;
  margin-top: 6px;
}

.gs-sidebar-card-title {
  font-size: 0.78rem;
  font-weight: 700;
  color: var(--gs-ink-muted);
  letter-spacing: 0.015em;
  margin-bottom: 10px;
}

.gs-spec-row {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  gap: 8px;
  padding: 5px 0;
  border-bottom: 1px solid #EEF3F1;
  font-size: 0.82rem;
}

.gs-spec-row:last-of-type {
  border-bottom: none;
  padding-bottom: 0;
}

.gs-spec-label {
  color: var(--gs-ink-muted);
}

.gs-spec-val {
  font-family: 'IBM Plex Mono', ui-monospace, SFMono-Regular, monospace;
  font-weight: 600;
  color: var(--gs-ink);
  font-variant-numeric: tabular-nums;
}

.gs-integrity-row {
  margin-top: 10px;
  padding-top: 9px;
  border-top: 1px solid #EEF3F1;
  font-size: 0.78rem;
  color: var(--gs-accent);
  font-weight: 600;
  display: flex;
  align-items: center;
  gap: 7px;
  line-height: 1.4;
}

.gs-integrity-dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: #15803D;
  flex-shrink: 0;
}

.gs-integrity-dot--warn {
  background: #B91C1C;
}

/* Editorial Clinical Header */
.gs-hero {
  background: var(--gs-surface);
  border: 1px solid var(--gs-border);
  border-radius: var(--gs-radius-card);
  padding: 24px 28px 20px 28px;
  margin-bottom: 18px;
}

.gs-hero-title {
  margin: 0 !important;
  padding: 0 !important;
  font-size: clamp(1.42rem, 2.15vw, 1.9rem) !important;
  font-weight: 700 !important;
  letter-spacing: -0.03em !important;
  color: var(--gs-ink) !important;
  line-height: 1.22 !important;
}

.gs-hero-desc {
  margin: 8px 0 0 0;
  font-size: 0.94rem;
  color: var(--gs-ink-muted);
  max-width: 70ch;
  line-height: 1.58;
}

.gs-hero-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 12px 28px;
  margin-top: 16px;
  padding-top: 14px;
  border-top: 1px solid #EEF3F1;
}

.gs-meta-item {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.gs-meta-label {
  font-size: 0.75rem;
  font-weight: 600;
  color: var(--gs-ink-muted);
}

.gs-meta-value {
  font-family: 'IBM Plex Mono', ui-monospace, monospace;
  font-size: 0.92rem;
  font-weight: 600;
  color: var(--gs-ink);
  font-variant-numeric: tabular-nums;
}

/* Tabs: Streamlit 1.68 semantic [role="tablist"] clinical segmented navigation */
[data-testid="stTabs"] [role="tablist"] {
  gap: 6px !important;
  background: #E9F0ED !important;
  padding: 5px !important;
  border-radius: 12px !important;
  border: 1px solid var(--gs-border) !important;
  margin-bottom: 16px !important;
  width: fit-content;
  max-width: 100%;
  flex-wrap: wrap;
}

[data-testid="stTabs"] [role="tab"] {
  min-height: 44px !important;
  padding: 8px 18px !important;
  border-radius: 8px !important;
  font-weight: 600 !important;
  font-size: 0.9rem !important;
  color: var(--gs-ink-muted) !important;
  border: 1px solid transparent !important;
  background: transparent !important;
  box-shadow: none !important;
  transition: background-color 180ms var(--gs-ease-expo), color 180ms var(--gs-ease-expo), border-color 180ms var(--gs-ease-expo);
}

[data-testid="stTabs"] [role="tab"]:focus,
[data-testid="stTabs"] [role="tab"]:focus-visible {
  box-shadow: none !important;
}

[data-testid="stTabs"] [role="tab"]:hover {
  color: var(--gs-ink) !important;
  background: rgba(255, 255, 255, 0.72) !important;
}

[data-testid="stTabs"] [role="tab"][aria-selected="true"] {
  background: var(--gs-surface) !important;
  color: var(--gs-accent) !important;
  border-color: var(--gs-border) !important;
}

[data-testid="stTabs"] .react-aria-SelectionIndicator,
[data-testid="stTabs"] [data-testid="stTabHighlight"],
[data-testid="stTabs"] [data-baseweb="tab-highlight"],
[data-testid="stTabs"] [data-baseweb="tab-border"] {
  display: none !important;
}

/* Form container stays flat & transparent so bordered intake cards sit directly on canvas (no nested cards) */
[data-testid="stForm"] {
  background: transparent !important;
  border: none !important;
  padding: 0 !important;
}

/* Bordered cards & equal-height column stretch (Streamlit 1.68 layout wrapper) */
[data-testid="stVerticalBlockBorderWrapper"] {
  background: var(--gs-surface);
  border-color: var(--gs-border) !important;
  border-radius: var(--gs-radius-card) !important;
}

[data-testid="stHorizontalBlock"] {
  align-items: stretch !important;
}

[data-testid="stColumn"] > [data-testid="stVerticalBlock"] {
  height: 100%;
}

[data-testid="stColumn"] > [data-testid="stVerticalBlock"] > [data-testid="stLayoutWrapper"]:only-child {
  flex: 1 1 auto !important;
  height: 100% !important;
}

[data-testid="stColumn"] > [data-testid="stVerticalBlock"] > [data-testid="stLayoutWrapper"]:only-child > [data-testid="stVerticalBlock"] {
  height: 100% !important;
  background: var(--gs-surface);
  border-color: var(--gs-border) !important;
  border-radius: var(--gs-radius-card) !important;
}

[data-testid="stMainBlockContainer"] [data-testid="stLayoutWrapper"] > [data-testid="stVerticalBlock"][class*="stVerticalBlock"] {
  border-color: var(--gs-border);
  border-radius: var(--gs-radius-card);
}

/* Section headers inside intake cards */
.gs-section-head {
  font-size: 0.95rem;
  font-weight: 700;
  color: var(--gs-ink);
  letter-spacing: -0.015em;
  padding-bottom: 8px;
  margin-bottom: 8px;
  border-bottom: 1px solid #E4ECE9;
}

.gs-trias-note {
  margin-top: 14px;
  padding: 10px 12px;
  border-radius: 10px;
  background: var(--gs-accent-soft);
  color: var(--gs-accent);
  font-size: 0.82rem;
  line-height: 1.5;
}

/* Tactile segmented pill radio controls */
[data-testid="stRadio"] > label p {
  font-size: 0.87rem !important;
  font-weight: 600 !important;
  color: var(--gs-ink) !important;
}

[data-testid="stElementContainer"]:has([data-testid="stRadio"]),
[data-testid="stRadio"] {
  width: 100% !important;
}

[data-testid="stRadio"] [role="radiogroup"] {
  display: grid !important;
  grid-template-columns: repeat(2, minmax(0, 1fr)) !important;
  gap: 10px !important;
  width: 100% !important;
}

[data-testid="stRadio"] [role="radiogroup"] label {
  background: var(--gs-canvas);
  border: 1px solid var(--gs-border);
  border-radius: 9px;
  padding: 8px 14px !important;
  min-height: 44px !important;
  width: 100% !important;
  margin-right: 0 !important;
  box-sizing: border-box !important;
  display: inline-flex !important;
  align-items: center !important;
  justify-content: center !important;
  transition: border-color 160ms var(--gs-ease-expo), background-color 160ms var(--gs-ease-expo);
}

[data-testid="stRadio"] [role="radiogroup"] label:hover {
  border-color: var(--gs-accent);
  background: var(--gs-accent-soft);
}

[data-testid="stRadio"] [role="radiogroup"] label:has(input:checked) {
  border-color: var(--gs-accent);
  background: var(--gs-accent-soft);
}

[data-testid="stRadio"] [role="radiogroup"] label:has(input:checked) p {
  color: var(--gs-accent) !important;
  font-weight: 600 !important;
}

/* Primary & Secondary Buttons: matte solid surfaces, zero colored glow, 44px min tap target */
.stButton > button,
[data-testid="stFormSubmitButton"] > button {
  min-height: 44px !important;
  border-radius: var(--gs-radius-control) !important;
  font-weight: 600 !important;
  font-size: 0.92rem !important;
  box-shadow: none !important;
  transition: background-color 180ms var(--gs-ease-expo), border-color 180ms var(--gs-ease-expo), transform 140ms var(--gs-ease-expo) !important;
}

.stButton > button[kind="secondary"] {
  background: var(--gs-surface) !important;
  color: var(--gs-ink) !important;
  border: 1px solid var(--gs-border-strong) !important;
}

.stButton > button[kind="secondary"]:hover {
  border-color: var(--gs-accent) !important;
  color: var(--gs-accent) !important;
  background: var(--gs-accent-soft) !important;
}

[data-testid="stFormSubmitButton"] > button[kind="primaryFormSubmit"],
[data-testid="stFormSubmitButton"] > button[kind="primary"],
.stButton > button[kind="primary"] {
  background: var(--gs-accent) !important;
  border: 1px solid var(--gs-accent) !important;
  color: #FFFFFF !important;
}

[data-testid="stFormSubmitButton"] > button[kind="primaryFormSubmit"]:hover,
[data-testid="stFormSubmitButton"] > button[kind="primary"]:hover,
.stButton > button[kind="primary"]:hover {
  background: var(--gs-accent-hover) !important;
  border-color: var(--gs-accent-hover) !important;
}

[data-testid="stFormSubmitButton"] > button:active,
.stButton > button:active {
  transform: scale(0.995);
}

/* KPI Metric cards */
[data-testid="stMetric"] {
  background: var(--gs-surface);
  border: 1px solid var(--gs-border);
  border-radius: 12px;
  padding: 14px 16px;
}

[data-testid="stMetricLabel"] p {
  font-size: 0.8rem !important;
  font-weight: 600 !important;
  color: var(--gs-ink-muted) !important;
}

[data-testid="stMetricValue"] {
  font-family: 'IBM Plex Mono', ui-monospace, monospace !important;
  font-size: 1.5rem !important;
  font-weight: 600 !important;
  color: var(--gs-ink) !important;
  font-variant-numeric: tabular-nums;
}

/* Empty state prompt before screening submission */
.gs-empty-state {
  background: var(--gs-surface);
  border: 1px dashed var(--gs-border-strong);
  border-radius: var(--gs-radius-card);
  padding: 18px 22px;
  margin-top: 14px;
}

.gs-empty-title {
  font-size: 0.94rem;
  font-weight: 700;
  color: var(--gs-ink);
  margin: 0 0 4px 0;
}

.gs-empty-body {
  font-size: 0.88rem;
  color: var(--gs-ink-muted);
  margin: 0;
  line-height: 1.55;
  max-width: 68ch;
}

/* Expanders & alerts */
[data-testid="stExpander"] {
  background: var(--gs-surface);
  border: 1px solid var(--gs-border) !important;
  border-radius: 12px !important;
  overflow: hidden;
}

[data-testid="stAlert"] {
  border-radius: 12px !important;
}

/* Counterfactual driver rows */
.gs-driver-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 8px 0;
  border-bottom: 1px solid #EEF3F1;
  font-size: 0.88rem;
}

.gs-driver-row:last-child {
  border-bottom: none;
}

.gs-driver-meta {
  font-size: 0.8rem;
  color: var(--gs-ink-muted);
}

.gs-driver-delta {
  font-family: 'IBM Plex Mono', ui-monospace, monospace;
  font-size: 0.81rem;
  font-weight: 600;
  padding: 4px 8px;
  border-radius: 6px;
  white-space: nowrap;
  font-variant-numeric: tabular-nums;
}

.gs-driver-delta--pos {
  background: var(--gs-high-bg);
  color: var(--gs-high-ink);
}

.gs-driver-delta--neutral {
  background: #F1F5F9;
  color: var(--gs-ink-muted);
}

/* GSAP-inspired smooth exponential ease-out reveal (respects reduced motion) */
@media (prefers-reduced-motion: no-preference) {
  @keyframes gsRevealUp {
    from {
      opacity: 0;
      transform: translateY(8px);
    }
    to {
      opacity: 1;
      transform: translateY(0);
    }
  }

  .gs-hero {
    animation: gsRevealUp 400ms var(--gs-ease-expo) both;
  }

  .gs-result-anchor {
    animation: gsRevealUp 360ms var(--gs-ease-expo) both;
  }
}

/* Tablet & small-laptop breakpoint (641px - 1080px): prevent cramped 3-column pileups */
@media (max-width: 1080px) {
  .stMainBlockContainer,
  section.main .block-container {
    padding-top: 2rem !important;
    padding-left: 1.5rem !important;
    padding-right: 1.5rem !important;
  }

  .gs-hero {
    padding: 20px 22px 18px 22px;
  }

  .gs-hero-meta {
    gap: 10px 20px;
  }

  [data-testid="stForm"] [data-testid="stHorizontalBlock"],
  [data-testid="stMainBlockContainer"] [data-testid="stHorizontalBlock"] {
    flex-wrap: wrap !important;
  }

  [data-testid="stForm"] [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {
    min-width: 280px !important;
    flex: 1 1 300px !important;
  }

  [data-testid="stMainBlockContainer"] [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {
    min-width: 220px;
  }
}

/* Mobile breakpoint (<= 640px): single stacked column, 1-row 3-tab grid, 44px tap targets */
@media (max-width: 640px) {
  .stMainBlockContainer,
  section.main .block-container {
    padding-top: 2.5rem !important;
    padding-left: 0.9rem !important;
    padding-right: 0.9rem !important;
    padding-bottom: 2.5rem !important;
  }

  .gs-hero {
    padding: 16px 16px 14px 16px;
  }

  .gs-hero-meta {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 10px 12px;
  }

  [data-testid="stTabs"] [role="tablist"] {
    width: 100%;
    display: grid !important;
    grid-template-columns: repeat(3, minmax(0, 1fr)) !important;
    gap: 4px !important;
  }

  [data-testid="stTabs"] [role="tab"] {
    width: 100% !important;
    justify-content: center;
    text-align: center;
    white-space: normal !important;
    line-height: 1.25 !important;
    padding: 8px 6px !important;
    font-size: 0.78rem !important;
  }

  [data-testid="stForm"] [data-testid="stHorizontalBlock"] > [data-testid="stColumn"],
  [data-testid="stMainBlockContainer"] [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {
    min-width: 100% !important;
    flex: 1 1 100% !important;
  }
}
</style>
""".strip()


def inject_clinical_theme() -> None:
    """Suntikkan stylesheet klinis GlucoSense sekali per render halaman."""
    st.markdown(CLINICAL_CSS, unsafe_allow_html=True)
