---
name: tokenlock
description: Enforce design system token compliance and eliminate arbitrary AI CSS/hex drift in UI code.
version: 1.0.0
author: Subin George
tags:
  - design-system
  - tokens
  - tailwind
  - css
  - frontend
  - ui-ux
---

# TokenLock: The AI Design System & Token Drift Enforcer

## 🎯 Purpose & Scope
AI models frequently "vibe-code" interfaces by hallucinating arbitrary pixel sizes (`p-[13px]`, `m-[7px]`), approximate hex colors (`#3568F8` vs design `#3B82F6`), and re-implementing base components from scratch.

TokenLock enforces an unbending discipline: **Zero arbitrary styles when design system tokens exist.**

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
- **MANDATORY**: Map to the nearest standard token scale:
  - ✅ `p-3.5` (14px) or `p-4` (16px), `rounded-lg` (8px).

### 3. The Hex Code Prohibition in Components
- **FORBIDDEN**: Hardcoded hex strings inside component markup (`style={{ color: '#1E293B' }}` or `text-[#1E293B]`).
- **MANDATORY**: Use semantic theme classes (`text-slate-800`, `text-foreground`).

### 4. Component Primitive Reuse Gate
Before creating a button, input, badge, or modal:
1. Search `components/ui/`, `src/components/`, or `lib/widgets/`.
2. Reuse existing primitives `<Button variant="outline">` rather than writing `<button className="px-4 py-2 bg-blue-500...">`.

---

## 🛠️ Verification & Auto-Healing Commands
Before finishing your UI implementation, run:
```bash
# 1. Audit for violations
python3 scripts/tokenlock.py --path <modified-file-or-dir>

# 2. Automatically heal and replace arbitrary brackets with nearest tokens
python3 scripts/tokenlock.py --path <modified-file-or-dir> --fix

# 3. Install git pre-commit hook into your repo
python3 scripts/tokenlock.py --install-hook
```
If TokenLock reports token violations, resolve them or run `--fix` before submitting your PR or presenting your answer.
