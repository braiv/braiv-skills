# Changelog

All notable changes to this repository are recorded here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow [Semantic Versioning](https://semver.org/).

## [0.1.0] - Unreleased

### Added

- Repository scaffold: flat `skills/` layout, Claude Code marketplace manifest (`.claude-plugin/marketplace.json`), Claude Code plugin manifest (`.claude-plugin/plugin.json`) and Agent Plugins manifest (`plugin.json`).
- CI: frontmatter lint, gitleaks secret scan, internal-name denylist scan, manifest version check and link check.
- Release workflow that checks a `vX.Y.Z` tag against the manifest version and creates a GitHub Release.
- Contributing guide.
- New skill: `talking-head-split-short`, which turns a talking-head video (portrait or landscape) plus its transcript into a 9:16 split-screen short with a HyperFrames animation on top and word-by-word captions.
