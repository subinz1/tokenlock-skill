# 📐 TokenLock — Token Taxonomy & Anti-Drift Scale

This reference defines the authorized design token scale. When AI agents write UI, all measurements must align with these standard tokens.

---

## 1. 📏 Spacing Scale (4px Base Grid)

| Pixel Value | Tailwind Token | CSS Variable Token | Permitted Use |
|---|---|---|---|
| 0px | `0` | `--space-0` | Zero margin/padding |
| 4px | `1` | `--space-1` | Tight badge padding, micro-gap |
| 8px | `2` | `--space-2` | Icon gaps, tight list items |
| 12px | `3` | `--space-3` | Standard button padding-y, card gap |
| 14px | `3.5` | `--space-3-5` | Input vertical padding |
| 16px | `4` | `--space-4` | Standard card padding, standard gap |
| 20px | `5` | `--space-5` | Medium container padding |
| 24px | `6` | `--space-6` | Large card padding, section gap |
| 32px | `8` | `--space-8` | Modal padding, layout spacing |
| 48px | `12` | `--space-12` | Major section separation |

> 🚫 **Rule**: Never emit arbitrary pixel brackets like `p-[13px]`, `gap-[11px]`, or `m-[18px]`. Round to the nearest standard token (`p-3`, `gap-3`, `m-4`).

---

## 2. 🎨 Semantic Color Tokens

Never write hardcoded hex codes inside components. Use semantic abstractions:

| Semantic Purpose | Token Class | Typical Resolved Color |
|---|---|---|
| Background Canvas | `bg-background` | `#FFFFFF` (Light) / `#020617` (Dark) |
| Elevated Cards | `bg-card` | `#FFFFFF` (Light) / `#0F172A` (Dark) |
| Primary Text | `text-foreground` | `#0F172A` (Light) / `#F8FAFC` (Dark) |
| Muted / Secondary Text | `text-muted-foreground` | `#64748B` (Slate-500) |
| Primary Accent | `bg-primary`, `text-primary` | Brand Color (e.g. Blue-600) |
| Success / Safe | `text-emerald-600`, `bg-emerald-50` | Emerald-600 |
| Destructive / Danger | `text-destructive`, `bg-destructive` | Red-600 |

---

## 3. 🔘 Border Radius Scale

| Pixel Value | Token Class | Component Standard |
|---|---|---|
| 2px | `rounded-sm` | Badges, small tags |
| 4px | `rounded` | Input fields, small buttons |
| 6px | `rounded-md` | Standard buttons, tooltips |
| 8px | `rounded-lg` | Standard cards, dropdown menus |
| 12px | `rounded-xl` | Modals, prominent hero cards |
| 16px | `rounded-2xl` | Bottom sheets, dialog containers |
| 9999px | `rounded-full` | Avatars, pills, circular buttons |
