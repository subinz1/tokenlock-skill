# 🔒 TokenLock — The AI Design System & Token Drift Enforcer

**TokenLock** is an open-standard Agent Skill (`SKILL.md`) that prevents AI agents (Claude Code, Cursor, Codex CLI, Cline) from corrupting production user interfaces with "vibecoded" arbitrary styles, fabricated hex codes, and component reinvention.

---

## 🚨 The Bottleneck TokenLock Solves

When human designers craft design systems (Tailwind config, CSS variables, Figma tokens) and developers ask AI to build or edit screens:
* **The AI ignores real design tokens**: It fabricates arbitrary pixel values (`p-[13px]`, `m-[7px]`, `rounded-[9px]`) rather than using standard 4px/8px grid scale tokens (`p-3`, `p-4`).
* **The AI invents custom hex codes**: Rather than using `bg-primary` or `--color-primary-600`, it hallucinates approximate hex codes (`#3468F8` vs `#3B82F6`), creating fragmented color palettes.
* **The AI rebuilds base components**: It writes new inline buttons or card containers from scratch instead of importing `<Button>` or `<Card>` from the shared design system.

---

## ⚡ How TokenLock Works

1. **Token Discovery & Extraction**:
   - Automatically parses `tailwind.config.*`, CSS custom properties (`:root { --... }`), or design token JSON files to index the authorized design tokens.
2. **Arbitrary Style Auditing**:
   - Inspects UI files (`.tsx`, `.jsx`, `.vue`, `.svelte`, `.html`, `.dart`, `.css`) for arbitrary brackets (`-[...]`), hardcoded hex codes, and inline magic values.
3. **Nearest-Token Auto-Correction**:
   - Suggests or auto-replaces arbitrary values with the closest mathematically matching token from your design system.
4. **Component Reuse Gate**:
   - Enforces that existing design system primitives are imported rather than re-implemented.
---

## 🚀 Quick Install & Usage

### 1. Claude Code
Install into your project's local skills directory:
```bash
git clone https://github.com/subinz1/tokenlock-skill.git .claude/skills/tokenlock
```

### 2. Cursor / Codex CLI / Cline
Copy `SKILL.md` into your project's `.cursor/rules/`, `.cursor/skills/`, or root directory.

### 3. Standalone CLI Linter
Audit any file or folder directly:
```bash
python3 scripts/tokenlock.py --path src/components/
```
Output as JSON in CI pipelines:
```bash
python3 scripts/tokenlock.py --path src/ --json
```

---

## 📄 License
MIT © [Subin George](https://github.com/subinz1)

