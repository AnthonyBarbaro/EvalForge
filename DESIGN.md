---
name: EvalForge
description: Human feedback and LLM evaluation operations dashboard
colors:
  bg: "#f6f8fb"
  surface: "#ffffff"
  surface-raised: "#f8fafc"
  surface-nav: "#f1f5f9"
  surface-tint: "#eef6f4"
  text: "#152033"
  text-strong: "#0f172a"
  text-secondary: "#334155"
  muted: "#64748b"
  line: "#d8e0ea"
  line-strong: "#b8c3d1"
  bar-bg: "#e5edf5"
  logo-bg: "#122033"
  teal: "#0e9488"
  teal-hover: "#0b7d74"
  teal-dark: "#075e58"
  teal-border: "#8bdad1"
  teal-border-strong: "#0faaa0"
  teal-bg: "#e3f7f4"
  indigo: "#4054d6"
  indigo-bg: "#eef2ff"
  indigo-border: "#c7d2fe"
  amber: "#a65f00"
  amber-strong: "#7a4300"
  amber-bg: "#fff7e8"
  amber-border: "#f3c978"
  red: "#b42318"
  red-bg: "#fff0ee"
  red-border: "#f3aaa4"
  green: "#137a45"
  green-bg: "#eaf8ef"
  green-border: "#9bdcb7"
typography:
  headline:
    fontFamily: "Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, Segoe UI, sans-serif"
    fontSize: "28px"
    fontWeight: 760
    lineHeight: 1.15
    letterSpacing: "0"
  title:
    fontFamily: "Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, Segoe UI, sans-serif"
    fontSize: "15px"
    fontWeight: 760
    lineHeight: 1.25
    letterSpacing: "0"
  body:
    fontFamily: "Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, Segoe UI, sans-serif"
    fontSize: "13px"
    fontWeight: 400
    lineHeight: 1.5
    letterSpacing: "0"
  label:
    fontFamily: "Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, Segoe UI, sans-serif"
    fontSize: "12px"
    fontWeight: 650
    lineHeight: 1.25
    letterSpacing: "0"
  mono:
    fontFamily: "SFMono-Regular, Consolas, Liberation Mono, monospace"
    fontSize: "12px"
    fontWeight: 400
    lineHeight: 1.45
    letterSpacing: "0"
rounded:
  sm: "6px"
  md: "8px"
  pill: "999px"
spacing:
  xs: "6px"
  sm: "8px"
  md: "12px"
  lg: "16px"
  xl: "28px"
components:
  button-primary:
    backgroundColor: "{colors.teal}"
    textColor: "{colors.surface}"
    rounded: "{rounded.md}"
    padding: "8px 12px"
    height: "38px"
  button-secondary:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.text}"
    rounded: "{rounded.md}"
    padding: "8px 12px"
    height: "38px"
  panel:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.text}"
    rounded: "{rounded.md}"
    padding: "16px"
  input:
    backgroundColor: "{colors.surface-raised}"
    textColor: "{colors.text}"
    rounded: "{rounded.md}"
    padding: "8px 10px"
    height: "40px"
---

# Design System: EvalForge

## 1. Overview

**Creative North Star: "Light Evaluation Workspace"**

EvalForge is a product UI for expert evaluation work. The interface should feel like a clean workspace: light surfaces, horizontal navigation, precise controls, and enough contrast to make datasets, labels, failures, and regression status easy to scan.

The system avoids dark-console styling, decorative gradients, glassmorphism, oversized rounded cards, and marketing-style composition. It should feel simple, calm, and trustworthy.

**Key Characteristics:**

- Light top bar and horizontal tab rail instead of a dark command sidebar.
- Compact metrics and tables with clear borders.
- Teal reserved for primary action and measured progress.
- Indigo reserved for current navigation state.
- Standard product controls: tables, tabs, buttons, fields, chips, and status pills.
- Explicit labels and icons for state; color is never the only signal.

## 2. Colors

The palette is a restrained light workspace: cool neutral background, white work surfaces, dark ink, teal actions, and indigo selection.

### Primary

- **Operational Teal** (#0e9488): Primary actions, progress bars, and evaluation signal.
- **Deep Teal** (#075e58): Icon emphasis and high-contrast teal details.

### Secondary

- **Navigation Indigo** (#4054d6): Active navigation and selected state only.

### Tertiary

- **Warning Amber** (#a65f00): Warning pills, CI gate failures, and caution notices.
- **Failure Red** (#b42318): Destructive or error states.
- **Pass Green** (#137a45): Healthy states and successful checks.

### Neutral

- **Workspace Background** (#f6f8fb): App body background.
- **Surface White** (#ffffff): Panels, tables, controls, and output cards.
- **Raised Surface** (#f8fafc): Inputs and row hover.
- **Navigation Surface** (#f1f5f9): Table headers and subtle nav bands.
- **Tint Surface** (#eef6f4): Quiet teal-tinted supporting surface.
- **Logo Ink** (#122033): Logo mark background only.
- **Ink** (#152033): Primary text.
- **Strong Ink** (#0f172a): Headings, metric values, and important data.
- **Secondary Text** (#334155): Labels and navigation.
- **Muted Text** (#64748b): Supporting copy.
- **Rule Line** (#d8e0ea): Borders and dividers.
- **Strong Rule Line** (#b8c3d1): Hover borders.
- **Track Neutral** (#e5edf5): Progress bar tracks.

### Named Rules

**The Signal Color Rule.** Teal is for primary action, progress, and evaluation signal. Indigo marks navigation state. Neither color is decorative.

## 3. Typography

**Display Font:** Inter/system sans stack.
**Body Font:** Inter/system sans stack.
**Label/Mono Font:** SFMono-Regular, Consolas, Liberation Mono for data snippets and JSONL.

**Character:** The type system is compact and utilitarian. It avoids display drama so tables, forms, metrics, and failure excerpts remain legible.

### Hierarchy

- **Headline** (760, 28px, 1.15): Page section titles.
- **Title** (760, 15px, 1.25): Panel, table, and card headings.
- **Body** (400, 13px, 1.5): Tables, output text, failure text, and secondary content.
- **Label** (650, 12px, 1.25): Form labels, metadata, status labels, and table headers.

### Named Rules

**The No Display Drama Rule.** Product screens use fixed type sizes, not fluid hero typography.

## 4. Elevation

EvalForge uses flat tonal layering with a small structural shadow. Depth is conveyed mostly through borders, surface color, and layout position.

### Shadow Vocabulary

- **Structural Low** (`0 2px 8px rgba(15, 23, 42, 0.08)`): Panels and repeated operational surfaces only.

### Named Rules

**The Quiet Surface Rule.** A component may use a border and the low structural shadow, but only at the current restrained value.

## 5. Components

### Logo

- **Mark:** Hexagonal signal mark with comparison brackets and a center evaluation point.
- **Meaning:** Hex frame for evaluation infrastructure, brackets for A/B comparison, center point for scored preference signal.
- **Style:** Compact dark mark on a light top bar. Do not reuse workflow icons as the brand logo.

### Navigation

- **Style:** Horizontal tab rail under the top bar on all screen sizes.
- **Active State:** Indigo tint, indigo border, and icon plus label.
- **Responsive:** Rail scrolls horizontally on narrow screens without exposing a bulky scrollbar.

### Buttons

- **Shape:** Medium radius (8px).
- **Primary:** Operational teal background, white text, 38px minimum height, icon plus label when useful.
- **Hover / Focus:** Use visible focus outlines and subtle background or border shifts.
- **Secondary:** White surface, ink text, line border.
- **Danger:** Pale red surface, red text, red-tinted border.

### Chips

- **Style:** Pills use 999px radius, compact padding, icon plus text for status.
- **State:** Good, warning, and neutral states use semantic tint plus text. Do not rely on color alone.

### Cards / Containers

- **Corner Style:** 8px radius.
- **Background:** Surface white with line border.
- **Shadow Strategy:** Low structural shadow only.
- **Border:** 1px rule line.
- **Internal Padding:** 14-16px for operational panels.

### Inputs / Fields

- **Style:** Raised surface background, rule-line border, 8px radius, compact padding.
- **Focus:** Use visible outlines or stronger border treatment.
- **Error / Disabled:** Preserve text contrast; disabled state may reduce opacity but must remain understandable.

### Tables

- **Style:** Dense rows, 13px body text, 12px headers, subtle header band, and clear row dividers. Tables should scan before they decorate.

## 6. Do's and Don'ts

### Do:

- **Do** keep operational surfaces quiet and compact.
- **Do** pair status color with labels or icons.
- **Do** make version, run, and failure state explicit.
- **Do** use tables for comparison and review workflows.
- **Do** preserve WCAG AA contrast for text and controls.

### Don't:

- **Don't** use dark-console styling for the main shell.
- **Don't** use flashy AI SaaS gradients, glassmorphism, or decorative glow.
- **Don't** turn the dashboard into a marketing-card layout.
- **Don't** use color as the only status signal.
- **Don't** invent unusual controls where standard product UI is clearer.
- **Don't** introduce large rounded cards, side-stripe borders, or decorative gradient text.
