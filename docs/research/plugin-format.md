> Agent-reported from vendor documentation on 2026-12-09; not independently verified; do not treat as fact. Nothing was installed or run.

# Claude Code plugin and skill format (accessed 2026-12-09)

All pages accessed 2026-12-09. CC = https://code.claude.com/docs/en. PL = https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview. "Two sources" means two different pages agree.

## 1. SKILL.md frontmatter

- All fields are optional; `description` is recommended; `name` defaults to the folder name. Documented fields include `name`, `description`, `when_to_use`, `allowed-tools`, `disable-model-invocation`, `paths`, `metadata`, `license`, `compatibility` and others. CC `/skills`. **Single source.**
- Unknown fields are ignored without an error. `claude plugin validate` warns on them, and fails only with `--strict`. CC `/skills`; CC `/plugins/troubleshooting`. **Two sources.**
- Plugin skills use the same frontmatter; no plugin-specific field set is documented. CC `/plugins/components`. **Single source.**
- claude.ai upload and the Skills API accept only `name`, `description`, `license`, `compatibility`, `metadata`, `allowed-tools`; other keys are a hard error. CC `/skills`. **Single source.**
- `metadata` is a free-form map Claude Code does not act on; a non-map value is dropped. List or nested values are not mentioned. CC `/skills`. **Single source; list support unverified.**
- `name`: at most 64 characters, lowercase letters, digits, hyphens, no `anthropic` or `claude`. `description`: at most 1,024 characters. PL (Skill structure). **Single source.**

## 2. Plugin layout and manifest

- Manifest at `.claude-plugin/plugin.json` under the plugin root; `skills/` sits at the root, not inside `.claude-plugin/`. CC `/plugins/manifest-reference`; CC `/plugins/create`. **Two sources.**
- The manifest is optional. Only `name` is required (kebab-case). Optional: `displayName`, `version`, `description`, `author`, `homepage`, `repository`, `license`, `keywords`, `defaultEnabled`, `dependencies`, `userConfig`, component paths. manifest-reference (Fields). **Single source.** Unknown top-level keys are stripped; validate warns.
- `skills` takes a path or array of `./`-prefixed directories of `<name>/SKILL.md` folders, inside the plugin root. It adds to the default `skills/` scan. manifest-reference (Path rules); CC `/plugins/components`. **Two sources.**
- `--plugin-dir` takes "the plugin's root directory, the one that contains `.claude-plugin/plugin.json`", so `dist/` can be the root with the manifest in `dist/.claude-plugin/`. CC `/plugins/create`; CC `/plugins/loading`. **Two sources.** A marketplace entry can point at a subdirectory with a relative path or `git-subdir`. CC `/plugins/marketplace-reference`. **Single source.**
- Skills are namespaced `/<plugin>:<skill-folder>`; frontmatter `name` replaces the last segment. CC `/plugins/components`; CC `/skills`. **Two sources.**
- A plugin `name` starting `claude-` or `anthropic-` is a validate error. manifest-reference (`name`). **Single source.**

## 3. Shared files outside a skill folder

- Installed plugins are copied into a version cache; "Files outside the plugin directory aren't copied". Shared files must live inside the plugin root. CC `/plugins/loading`. **Single source.** `dist/common/` and `dist/references/` qualify.
- `${CLAUDE_PLUGIN_ROOT}` (absolute path of the installed version) is substituted anywhere in skill Markdown, in plugin skills only. manifest-reference (Environment variables); CC `/skills`; CC `/plugins/components`. **Three sources.**
- `${CLAUDE_SKILL_DIR}` is the skill's own folder, not the plugin root. CC `/skills`. **Single source.**
- The docs show sibling links such as `[reference.md](reference.md)` but do not state the base for relative links or whether `../../common/x.md` resolves. **Unverified.**
- Outside a plugin the variable is not substituted.

## 4. Limits and context cost

- Every skill name is always listed; descriptions share a budget of 1% of the context window (`skillListingBudgetFraction`, `SLASH_COMMAND_TOOL_CHAR_BUDGET`). Over budget, least-used skills lose their descriptions first. CC `/skills` (Skill descriptions are cut short). **Single source.**
- `description` plus `when_to_use` is capped at 1,536 characters in the listing. CC `/skills`. **Single source.**
- About 100 tokens per skill at startup; reference files cost nothing until read. PL (How Skills work). **Single source.**
- Keep `SKILL.md` under 500 lines. After compaction each invoked skill keeps its first 5,000 tokens. CC `/skills`. **Single source.**
- No skill-count or file-size limit is documented.

## 5. Test-loading and validation

- `claude --plugin-dir <path>` loads a directory or `.zip` for one session without installing (`<name>@inline`, scope `session`); `/reload-plugins` applies edits. CC `/plugins/cli-reference`; CC `/plugins/create`; CC `/plugins/loading`. **Three sources.**
- `claude plugin validate <path> [--strict] [--json]` checks the manifest, component paths and each skill's frontmatter; it skips a root-level `SKILL.md` and does not follow symlinks. cli-reference; CC `/plugins/create`. **Two sources.**
- A session-only plugin silently overrides an installed plugin of the same name, so test under a fresh name. CC `/plugins/loading` (Name conflicts). **Single source.**

## Implications for our layout

1. Section 8 stands: `dist/` as plugin root. Add `dist/.claude-plugin/plugin.json` (`name`, `version`, `description`, `author`, `license`) and decide whether it is source copied by the build or generated; the "dist matches fresh render" lint must cover it.
2. Close the open note in section 1: two-field frontmatter is valid. Extra fields are ignored in Claude Code but rejected by claude.ai and the API, so keep the sidecar.
3. Pick a plugin name without a `claude-` or `anthropic-` prefix.
4. Cross-folder paths are the open risk. Test in a throwaway session-only plugin whether `../../common/library-common.md` resolves. If not, render `${CLAUDE_PLUGIN_ROOT}/common/library-common.md` into bodies, and give the plugin-less KB snapshot a different render target.
5. Our 40-word line is far below the 1,536- and 1,024-character caps. The binding constraint is the shared 1% listing budget, so keep lines short and lead with the use case.
6. Add `claude plugin validate dist --strict` to the build checks.
