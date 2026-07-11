# CLAUDE.md — AI Assistant Guide for AI_playground

This file provides context and conventions for AI assistants (Claude Code and others) working in this repository. It should be kept up-to-date as the project evolves.

---

## Repository Overview

**Name:** AI_playground
**Owner:** unalacuna
**Purpose:** A sandbox/playground repository for experimenting with AI-assisted development workflows, tooling, and automation patterns using Claude Code and the Anthropic ecosystem.

This repository was initialized as an empty project. Its content, structure, and conventions will grow as experiments and features are added.

---

## Repository State

At the time this file was created, the repository contained no source code. This CLAUDE.md serves as the foundational document and should be updated as new files, directories, and conventions are established.

---

## Development Workflow

### Branching Strategy

- All feature work is done on branches prefixed with `claude/` (e.g., `claude/feature-name-<session-id>`).
- Branch names must start with `claude/` and typically end with a short session ID suffix.
- Never push directly to `main` or `master` without explicit approval.

### Commit Conventions

- Write clear, descriptive commit messages in the imperative mood (e.g., "Add initial CLAUDE.md documentation").
- Commit messages should include a brief explanation of *why* a change was made, not just *what* changed.
- Each logical change should be a separate commit; avoid bundling unrelated modifications.

### Git Operations

- Always push with tracking: `git push -u origin <branch-name>`
- If a push fails due to network errors, retry up to 4 times with exponential backoff (2s, 4s, 8s, 16s).
- Fetch specific branches when possible: `git fetch origin <branch-name>`

---

## AI Assistant Conventions

When Claude Code or another AI assistant operates in this repository:

### General Principles

1. **Read before modifying.** Always read a file before editing it. Never propose changes to code you haven't inspected.
2. **Minimal changes.** Only make changes that are directly requested or clearly necessary. Do not refactor, add comments, or "improve" code beyond the stated task.
3. **No speculative features.** Do not add error handling, fallbacks, or features for hypothetical future requirements.
4. **Delete unused code.** Remove unused variables, imports, or exports rather than leaving them with backward-compatibility stubs.
5. **No unnecessary files.** Only create new files when strictly required. Prefer editing existing files.

### Security

- Never introduce command injection, XSS, SQL injection, or other OWASP Top 10 vulnerabilities.
- Do not commit secrets, credentials, or `.env` files.
- Validate input only at system boundaries (user input, external APIs). Trust internal code and framework guarantees.

### File and Directory Naming

- Use lowercase with hyphens for directories and filenames (e.g., `my-module/`, `utils.ts`).
- Keep names descriptive and consistent with the surrounding codebase conventions.

---

## Project Structure

```
AI_playground/
├── CLAUDE.md                    # This file — AI assistant documentation
└── instagram-content-agent/     # Prototype agent extracting content from Instagram
                                  # posts/reels (captions, comments, image/frame
                                  # descriptions via Claude vision, audio transcripts
                                  # via faster-whisper). See its README.md for setup,
                                  # architecture, and legal/ToS caveats around scraping.
```

This structure will be updated as directories and files are introduced.

---

## Common Tasks

Since the repository is currently empty, the following are placeholder workflows that should be replaced with project-specific instructions as the codebase grows.

### Starting Development

```bash
git checkout -b claude/<feature-name>-<session-id>
# Make changes
git add <specific-files>
git commit -m "Description of change"
git push -u origin claude/<feature-name>-<session-id>
```

### Checking Repository State

```bash
git status
git log --oneline --all
git branch -a
```

---

## Notes for Future Updates

When significant changes are made to this repository, update this CLAUDE.md to reflect:

- New top-level directories and their purpose
- Build systems, package managers, or dependency management tools introduced
- Test frameworks and how to run tests
- Linting/formatting tools and their configuration
- Environment variable requirements
- Deployment or CI/CD pipeline details
- Any project-specific conventions not covered above

---

*Last updated: 2026-02-19*
