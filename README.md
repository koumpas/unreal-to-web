# Unreal to Web

A Codex skill for turning a compatible Unreal source project into a client-rendered web build. Unreal's own toolchain compiles the game code to WebAssembly and cooks its assets. The browser renders with WebGPU.

## Install

[Download the skill ZIP](https://github.com/koumpas/unreal-to-web/releases/latest/download/unreal-to-web.zip) or copy [the skill folder](skills/unreal-to-web/) from this repository. Review the scripts before running them. Place the `unreal-to-web` folder into the project's .agents/skills/ directory or your home directory's .agents/skills/ directory. The path must end in .agents/skills/unreal-to-web/SKILL.md. Open the project in Codex.

## Try it

> Use `$unreal-to-web` on my .uproject. Check my engine, SDK and plugins. If compatible, work in a separate copy, build the full game, test it in Chrome and prepare a static release. Keep it local.

For inspection only, end the prompt with “Report blockers only. Don't modify or build anything.”

## Prerequisites and limits

Use a trusted project and a licensed Unreal distribution with a compatible Wasm and WebGPU platform. Install its required SDK and build tools. The included helpers target Engine/Platforms/Wasm and Python 3.10+. They call the engine's own tools. Other distributions need their own build workflow.

Expect project-specific work on native plugins, unsupported materials, networking, saves and controls. A packaged desktop executable alone is insufficient. The skill contains no game content, engine source, client credentials or SDK. Hosting costs, licenses and platform support are the user's responsibility.

## Deliverables

The agent should return a playable local URL and tested release or specific blockers. The build helper defaults to printing a plan. With --execute it builds a separate project copy supplied by the agent. The bundle helper writes site.zip and separate private release metadata. Configure the static server's headers, compression and byte-range handling before publishing. Large games may need separate asset storage or custom chunking.

[Codex skill documentation](https://developers.openai.com/codex/skills)

## Tested scope

Built from the workflow behind [Shield of Athens](https://shield-of-athens.vercel.app). Windows, UE 5.9 with a Wasm platform, Emscripten 6.0.10. The skill was tested for project inspection, build command generation, bundling an existing 2.2 GB release and checking delivery on Vercel. It has yet to build an unrelated project end to end.

The [porting guide](skills/unreal-to-web/references/porting.md) covers controls, saves and performance. The [release guide](skills/unreal-to-web/references/release.md) covers isolation headers, range requests, large assets and deployment checks. These guides describe work the agent should adapt to your project. They do not install a renderer, a multiplayer server or a GPU streaming service.
