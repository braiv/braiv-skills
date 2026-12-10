# Braiv Skills

<img src="https://raw.githubusercontent.com/braiv/mcp/main/assets/logo-512-light.png" alt="Braiv" width="96" />

More than 100,000 creators use Braiv to dub and translate video, add text-to-speech voiceover, and publish finished videos.

This repository holds public [Agent Skills](https://agentskills.io) for working with Braiv. Each skill is a folder with a `SKILL.md` file that tells an AI assistant how to carry out a workflow, step by step. Skills here are written for [Braiv's hosted MCP server](https://mcp.braiv.co/mcp), which lets an assistant import, dub, clip, and publish videos in your Braiv account after you sign in with OAuth.

This repository is a scaffold for now. Skills will land in `skills/` as they are published, starting with a talking-head split-screen short skill.

- Braiv MCP server: [`https://mcp.braiv.co/mcp`](https://mcp.braiv.co/mcp) · plugin repo [braiv/mcp](https://github.com/braiv/mcp)
- Product: [braiv.co](https://www.braiv.co) · [braiv.co/mcp](https://www.braiv.co/mcp)
- Setup docs: [docs.braiv.co/public-api/guides/mcp](https://docs.braiv.co/public-api/guides/mcp/)

## Install

### Claude Code

Add this repository as a plugin marketplace, then install the plugin:

```
/plugin marketplace add braiv/braiv-skills
/plugin install braiv-skills@braiv-skills
```

Or from your shell:

```bash
claude plugin marketplace add braiv/braiv-skills
claude plugin install braiv-skills@braiv-skills
```

Skills are namespaced by the plugin name, for example `/braiv-skills:<skill-name>`.

The skills work best with the Braiv MCP server connected. See [braiv/mcp](https://github.com/braiv/mcp#install-in-claude-code) for how to add it.

### Cursor and other Agent Plugins clients

The root [`plugin.json`](plugin.json) is an [Agent Plugins](https://agent-plugins.org) manifest, and `skills/` is the standard skills location for that format, so compatible clients such as Cursor can load this repository as a plugin. Add it through your client's plugin or marketplace flow.

To use one skill without installing the plugin, copy its folder into your skills directory:

- Cursor, project: `.cursor/skills/<skill-name>/` or `.agents/skills/<skill-name>/`
- Cursor, user: `~/.cursor/skills/<skill-name>/` or `~/.agents/skills/<skill-name>/`

### Copy a skill by hand

Clone the repository and copy the skill folder you want into the skills directory your assistant reads:

```bash
git clone https://github.com/braiv/braiv-skills.git
# Claude Code, user-level
cp -r braiv-skills/skills/<skill-name> ~/.claude/skills/
# Claude Code, project-level
cp -r braiv-skills/skills/<skill-name> .claude/skills/
```

## Layout

```
braiv-skills/
├── .claude-plugin/
│   ├── marketplace.json   # Claude Code marketplace manifest
│   └── plugin.json        # Claude Code plugin manifest
├── plugin.json            # Agent Plugins manifest (Cursor and other compatible clients)
├── skills/
│   └── <kebab-name>/
│       ├── SKILL.md       # required: frontmatter (name, description) plus instructions
│       ├── scripts/       # optional
│       ├── references/    # optional
│       └── LICENSE        # optional: per-skill license
├── scripts/
│   ├── lint-skills.py             # frontmatter lint
│   ├── check-internal-names.sh    # internal-name denylist scan
│   └── check-versions.py          # keeps manifest versions in sync
├── .github/workflows/
│   ├── ci.yml
│   └── release.yml
├── CHANGELOG.md
├── CONTRIBUTING.md
└── LICENSE
```

The layout is flat: one folder per skill directly under `skills/`.

## Skills

No skills are published yet. See [CHANGELOG.md](CHANGELOG.md) for what changes with each release.

## Contributing

Read [CONTRIBUTING.md](CONTRIBUTING.md) before opening a pull request. In short: follow the frontmatter rules, keep anything internal out of public files, and every pull request needs Ben's approval to merge.

Every pull request runs CI: a frontmatter lint, a secret scan (gitleaks), an internal-name scan, a manifest version check, and a link check.

## Releases

Releases are cut by pushing a tag `vX.Y.Z`. The [release workflow](.github/workflows/release.yml) checks that the tag matches the version in the manifests, then creates a GitHub Release with generated notes.

## License

MIT, © 2026 Braiv Tech Pty Ltd. See [LICENSE](LICENSE). A skill can carry its own `LICENSE` file if it needs different terms.

## Support

Questions: [ben@braiv.co](mailto:ben@braiv.co) · [braiv.co](https://www.braiv.co)

Privacy: [braiv.co/privacy-policy](https://www.braiv.co/privacy-policy)

Terms: [braiv.co/terms-of-use](https://www.braiv.co/terms-of-use)
