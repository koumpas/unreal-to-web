# Unreal to Web

A Claude Code and Codex skill for turning a compatible Unreal source project into a client-rendered web build. Unreal's own toolchain compiles the game code to WebAssembly and cooks its assets. The browser renders with WebGPU.

## Install

[Download the skill ZIP](https://github.com/koumpas/unreal-to-web/releases/latest/download/unreal-to-web.zip) or copy [the skill folder](skills/unreal-to-web/). Review the scripts first. Keep the entire folder together.

| Agent | Place the folder here, relative to your project or home directory | Invoke |
|---|---|---|
| Claude Code | `.claude/skills/unreal-to-web/` | `/unreal-to-web` |
| Codex | `.agents/skills/unreal-to-web/` | `$unreal-to-web` |

The folder should directly contain `SKILL.md`. Both agents use the same instructions and Python scripts. Open a new session in the Unreal project after installation.

### Optional Claude Code subagent

To delegate work, copy [agents/unreal-web-porter.md](skills/unreal-to-web/agents/unreal-web-porter.md) into `.claude/agents/` at the same project or home level. Keep the skill installed too. Ask Claude to use the `unreal-web-porter` subagent. It preloads the shared skill. The slash command works without this extra step.

`agents/openai.yaml` supplies Codex UI metadata. Claude Code discovers the skill through `SKILL.md` and reads subagent definitions from its own agents directory.

## Try it

**Claude Code**

```text
/unreal-to-web Check this project, then build and test the full game in Chrome from a separate copy. Keep it local.
```

**Codex**

```text
Use $unreal-to-web to check this project, then build and test the full game in Chrome from a separate copy. Keep it local.
```

For a read-only check, ask for inspection and blockers only.

[Claude Code skills](https://code.claude.com/docs/en/skills) · [Claude Code subagents](https://code.claude.com/docs/en/sub-agents)

## Prerequisites and limits

Use a trusted project and a licensed Unreal distribution with a compatible Wasm and WebGPU platform. Install its required SDK and build tools. The included helpers target Engine/Platforms/Wasm and Python 3.10+. They call the engine's own tools. Other distributions need their own build workflow.

Expect project-specific work on native plugins, unsupported materials, networking, saves and controls. A packaged desktop executable alone is insufficient. The skill contains no game content, engine source, client credentials or SDK. Hosting costs, licenses and platform support are the user's responsibility.

## Deliverables

The agent should return a playable local URL and tested release or specific blockers. The build helper defaults to printing a plan. With --execute it builds a separate project copy supplied by the agent. The bundle helper writes site.zip and separate private release metadata. Configure the static server's headers, compression and byte-range handling before publishing. Large games may need separate asset storage or custom chunking.

[Codex skill documentation](https://developers.openai.com/codex/skills)

## Tested scope

Built from the workflow behind [Shield of Athens](https://shield-of-athens.vercel.app). Windows, UE 5.9 with a Wasm platform, Emscripten 6.0.10. The skill was tested for project inspection, build command generation, bundling an existing 2.2 GB release and checking delivery on Vercel. It has yet to build an unrelated project end to end.

The [porting guide](skills/unreal-to-web/references/porting.md) covers controls, saves and performance. The [release guide](skills/unreal-to-web/references/release.md) covers isolation headers, range requests, large assets and deployment checks. These guides describe work the agent should adapt to your project. They do not install a renderer, a multiplayer server or a GPU streaming service.
