# Contributing

Thanks for helping improve Braiv's public skills. Every pull request needs Ben's approval before it is merged. Nothing is merged or released without that go-ahead.

## Adding a skill

1. Create `skills/<kebab-name>/` with a `SKILL.md`. Use lowercase letters, digits and single hyphens in the folder name.
2. Optionally add `scripts/`, `references/`, and a per-skill `LICENSE`.
3. Add an entry under the current unreleased version in [CHANGELOG.md](CHANGELOG.md).
4. Open a pull request against `main` and wait for CI to pass and for Ben's review.

## Frontmatter rules

Every `skills/<kebab-name>/SKILL.md` must start with YAML frontmatter between `---` lines, following the [Agent Skills specification](https://agentskills.io/specification):

```markdown
---
name: my-skill
description: What the skill does and when an assistant should use it.
---
```

- `name` (required): kebab-case, 1 to 64 characters. Lowercase letters, digits and single hyphens only. It must not start or end with a hyphen, must not contain `--`, and must match the folder name.
- `description` (required): non-empty, at most 1024 characters. Say what the skill does and when to use it.
- Optional fields such as `license`, `compatibility`, `metadata` and `allowed-tools` are allowed.

`scripts/lint-skills.py` checks these rules in CI.

## Nothing internal in public files

This repository is public. Do not include:

- Database or collection names
- Internal field names
- Internal hostnames or URLs
- Azure resource names (or other cloud resource names)
- Secrets, tokens, API keys or credentials
- Staff email addresses, other than [ben@braiv.co](mailto:ben@braiv.co)

CI runs gitleaks to catch secrets, and an internal-name scan against a private denylist stored in the `INTERNAL_DENYLIST` repository secret. The scan reports only `file:line` for each hit, never the matched terms.

Also avoid claiming things that aren't true of production Braiv. For example, don't say users approve each post before it publishes.

## Versions and releases

The version lives in three manifests, and they must match:

- `.claude-plugin/marketplace.json` (top-level `version`)
- `.claude-plugin/plugin.json`
- `plugin.json`

To release, bump all three, update [CHANGELOG.md](CHANGELOG.md), and after the change is merged and approved, tag the commit `vX.Y.Z`. The release workflow checks the tag against the manifest versions and publishes a GitHub Release.
