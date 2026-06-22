---
name: EvalForge
description: Human feedback and LLM evaluation operations dashboard
colors:
  bg: "#eef4f2"
  surface: "#ffffff"
  surface-raised: "#f8fbfa"
  surface-sidebar: "#111817"
  surface-sidebar-2: "#18211f"
  surface-2: "#e8f0ed"
  text: "#101615"
  text-inverse: "#f4fbf8"
  text-strong: "#1d2925"
  text-secondary: "#354640"
  table-head-text: "#4e625b"
  muted: "#66756f"
  muted-inverse: "#9fb1ab"
  line: "#cfdbd7"
  line-strong: "#b9c8c3"
  line-inverse: "#263632"
  bar-bg: "#dce7e3"
  teal: "#009f8a"
  teal-hover: "#007f70"
  teal-dark: "#003d36"
  teal-border: "#6fd9ca"
  teal-border-strong: "#00b39b"
  teal-bg: "#dff8f4"
  blue: "#2563eb"
  blue-bg: "#eaf1ff"
  blue-border: "#b9ccff"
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
    fontSize: "26px"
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
  xl: "24px"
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

**Creative North Star: "Futuristic Evaluation Console"**

EvalForge is a product UI for expert evaluation work. The interface should feel like a focused operations console: dark command chrome, clean data surfaces, crisp borders, and restrained signal color. It should look modern without becoming theatrical.

The system rejects flashy AI SaaS gradients, glassmorphism, decorative glows, oversized hero layouts, and marketing-card composition. It uses a dense, predictable product layout so metrics, labels, failures, and run status stay easy to scan.

**Key Characteristics:**

- Dark navigation and header chrome around light working surfaces.
- Dense but readable operational layout.
- Teal reserved for primary action, active navigation, and measured progress.
- Semantic state colors for success, warning, error, and selected state.
- Standard product controls: tables, tabs, buttons, fields, chips, and status pills.
- Explicit labels and icons for status rather than color-only communication.

## 2. Colors

The palette is a simple console system: a cool green-gray workspace, near-black app chrome, white data surfaces, and controlled teal accents.

### Primary

- **Operational Teal** (#009f8a): Primary actions, active navigation, progress bars, and the brand mark. Use sparingly.
- **Deep Teal** (#003d36): Dark selected or high-contrast teal surfaces.

### Secondary

- **Selection Blue** (#2563eb): Reserved for link-like emphasis or imported semantic states. Do not use it as a broad decorative accent.

### Tertiary

- **Warning Amber** (#a65f00): Warning pills, CI gate failures, and caution notices.
- **Failure Red** (#b42318): Destructive or error states.
- **Pass Green** (#137a45): Healthy states and successful checks.

### Neutral

- **Workspace Background** (#eef4f2): App body background.
- **Surface White** (#ffffff): Panels, tables, controls, and output cards.
- **Raised Surface** (#f8fbfa): Inputs and subtle row hover.
- **Command Chrome** (#111817): Top bar and navigation rail.
- **Command Chrome Raised** (#18211f): Dark hover and secondary header controls.
- **Raised Neutral** (#e8f0ed): Table headers and secondary surface bands.
- **Ink** (#101615): Primary text.
- **Inverse Ink** (#f4fbf8): Text on dark chrome.
- **Strong Text** (#1d2925): Failure excerpts and generated output text.
- **Secondary Text** (#354640): Field labels and navigation labels.
- **Muted Text** (#66756f): Secondary labels and supporting copy.
- **Muted Inverse** (#9fb1ab): Supporting text on dark chrome.
- **Rule Line** (#cfdbd7): Borders and dividers.
- **Strong Rule Line** (#b9c8c3): Hover borders.
- **Inverse Rule Line** (#263632): Dark chrome borders.
- **Track Neutral** (#dce7e3): Progress bar tracks.

### Named Rules

**The Signal Color Rule.** Teal is for primary action, active context, or measured progress, not decoration. State colors must be paired with labels or icons.

## 3. Typography

**Display Font:** Inter/system sans stack.
**Body Font:** Inter/system sans stack.
**Label/Mono Font:** SFMono-Regular, Consolas, Liberation Mono for data snippets and JSONL.

**Character:** The type system is compact and utilitarian. It avoids display drama so tables, form labels, metrics, and failure excerpts stay legible.

### Hierarchy

- **Headline** (760, 26px, 1.15): Page section titles.
- **Title** (760, 15px, 1.25): Panel, table, and card headings.
- **Body** (400, 13px, 1.5): Tables, output text, failure text, and secondary content.
- **Label** (650, 12px, 1.25): Form labels, metadata, status labels, and table headers.

### Named Rules

**The No Display Drama Rule.** Product screens use fixed type sizes, not fluid hero typography.

## 4. Elevation

EvalForge uses flat tonal layering with a small structural shadow. Depth is conveyed mostly through borders, surface color, and layout position. Shadows should never compete with data.

### Shadow Vocabulary

- **Structural Low** (`0 2px 8px rgba(17, 24, 28, 0.08)`): Panels and repeated operational surfaces only.

### Named Rules

**The Quiet Surface Rule.** A component may use a border and the low structural shadow, but only at the current restrained value.

## 5. Components

### Logo

- **Mark:** Hexagonal signal mark with comparison brackets and a center evaluation point.
- **Meaning:** Hex frame for forging/evaluation infrastructure, brackets for A/B comparison, center point for scored preference signal.
- **Style:** Deep teal surface, teal strokes, 8px radius container. Do not reuse workflow icons as the brand logo.

### Buttons

- **Shape:** Medium radius (8px).
- **Primary:** Operational teal background, white text, 38px minimum height, icon plus label when the action benefits from recognition.
- **Hover / Focus:** Use clear focus outlines and subtle background or border shifts. Do not add glow or bounce.
- **Secondary:** White surface, ink text, line border. Header controls use the dark raised chrome token.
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

### Navigation

- **Style:** Dark left command rail on desktop, horizontal scroll nav on tablet/mobile. Active state uses deep teal with a teal border and inverse text.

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

- **Don't** use flashy AI SaaS gradients, glassmorphism, or glow-heavy dark mode.
- **Don't** turn the dashboard into a marketing-card layout.
- **Don't** use color as the only status signal.
- **Don't** invent unusual controls where standard product UI is clearer.
- **Don't** introduce large rounded cards, side-stripe borders, or decorative gradient text.
