---
name: tokenlock
description: Check frontend changes for design-token drift when working within an existing design system.
license: MIT
metadata:
  author: Subin George
  version: "1.0.0"
  tags: design-system, tokens, tailwind, css, frontend, ui-ux
---

# TokenLock: The AI Design System & Token Drift Enforcer

## 🎯 Purpose & Scope
AI models frequently "vibe-code" interfaces by hallucinating arbitrary pixel sizes (`p-[13px]`, `m-[7px]`), approximate hex colors (`#3568F8` vs design `#3B82F6`), and re-implementing base components from scratch.

TokenLock helps identify styles that may drift from an existing design system.
Treat findings as suggestions: the scanner uses a fixed token scale and does
not know whether a project's design requires an exception.

---

## ⚡ Activation Triggers
Activate this skill whenever:
- Creating or editing frontend components (`.tsx`, `.jsx`, `.vue`, `.svelte`, `.html`, `.dart`).
- Adding or modifying CSS/styling rules.
- Reviewing UI pull requests for design consistency.

---

## 🛡️ The 4 Laws of TokenLock

### 1. The Token First Rule
Before emitting ANY style rule or class:
1. Locate the project's token source of truth:
   - `tailwind.config.*`
   - `globals.css` / `:root { --color-... }`
   - `theme.ts` / `theme.dart`
2. **Never invent a new style or color.** If a brand color is defined, use its token name (e.g. `bg-primary`, `var(--color-primary)`).

### 2. The Ban on Arbitrary Brackets
- **FORBIDDEN**: Arbitrary Tailwind brackets for spacing, radii, or typography:
  - ❌ `p-[14px]`, `m-[7px]`, `w-[310px]`, `rounded-[9px]`
- Prefer an equivalent project token when one exists. Nearest-token suggestions
  may change the layout; verify the design before applying them.

### 3. The Hex Code Prohibition in Components
- **FORBIDDEN**: Hardcoded hex strings inside component markup (`style={{ color: '#1E293B' }}` or `text-[#1E293B]`).
- **MANDATORY**: Use semantic theme classes (`text-slate-800`, `text-foreground`).

### 4. Component Primitive Reuse Gate
Before creating a button, input, badge, or modal:
1. Search `components/ui/`, `src/components/`, or `lib/widgets/`.
2. Reuse existing primitives `<Button variant="outline">` rather than writing `<button className="px-4 py-2 bg-blue-500...">`.

---

## 🛠️ Verification & Auto-Healing Commands
Run the auditor from this skill's directory against the changed project path:
```bash
# 1. Audit for violations
python3 /path/to/tokenlock/scripts/tokenlock.py --path <modified-file-or-dir>
```
Review each finding against the project's tokens. Run `--fix` only when its
design changes are authorized. Install a Git hook only when requested; the
installer leaves an existing hook untouched.
