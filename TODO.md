# 📋 TokenLock — Roadmap & Tomorrow's Action Items

## ✅ Phase 1: Core Architecture (Today)
- [x] Initial project setup & directory structure
- [x] Universal `SKILL.md` specification compliant with Claude Code, Cursor, and Cline
- [x] Zero-dependency Python token extractor and static drift scanner (`scripts/tokenlock.py`)
- [x] Token mapping taxonomy and anti-drift rules guide (`references/TOKEN_TAXONOMY.md`)
- [x] Real-world fixture examples: `fixtures/sloppy_ui.tsx` vs `fixtures/locked_ui.tsx`
- [x] Automated unit test suite verifying token extraction and drift detection (`tests/test_tokenlock.py`)

## 🚀 Phase 2: Advanced Features (Tomorrow's Sprint)
- [ ] Direct Figma REST API token synchronization (`tokenlock sync --figma <file-id>`)
- [ ] Git pre-commit hook and GitHub Actions workflow enforcing zero token drift on PRs
- [ ] Visual Delta Diff: side-by-side headless browser screenshot comparison flagging visual drift
- [ ] Auto-fixer mode (`tokenlock fix --apply`) that rewrites arbitrary CSS into token classes in-place
