---
name: unreal-to-web
description: Port an existing Unreal Engine source project to client-rendered WebAssembly and WebGPU, build and cook a browser release, test gameplay and package for static hosting such as Vercel. Check engine platform support and project-specific blockers first. For local browser rendering, separate from Pixel Streaming.
---

# Unreal to Web

Deliver a playable browser build of the existing game, a tested release bundle and a short account of parity and limits. Preserve the desktop project and original content. Work locally unless the user requests publishing.

## 1. Establish what can run

- Locate the trusted .uproject, source, cooked-content dependencies, engine installation, platform docs and existing build automation. A packaged desktop executable alone cannot be recompiled. If given an existing packaged Wasm stage, skip recompilation if appropriate.
- Use a separate checkout or full working copy. Include LFS objects, submodules, plugins and external art dependencies. Inspect build hooks and scripts before executing trusted code. Keep generated archives outside the source tree.
- Run the read-only inspection below. Resolve paths relative to this skill. Use Python 3.10+ and the engine's documented Python environment for release tools. Omit --sdk if the engine resolves its own SDK.

```sh
python scripts/unreal_web.py inspect --engine "<UE>" --project "<copy>/Game.uproject" --sdk "<emsdk>"
```

The helper recognizes an Engine/Platforms/Wasm distribution with a pinned SDK. Presence of files is evidence only. Confirm UBT recognizes the platform, the correct SDK is active and the engine revision matches the project. Check available disk, RAM and commit headroom. For other layouts, consult that distribution's maintained build instructions and use its tools. If no compatible platform exists, report the exact missing prerequisite. Installing Emscripten alone cannot supply an Unreal platform.

## 2. Port and build

Read [Porting and gameplay checks](references/porting.md). Inventory essential gameplay, maps, plugins and unsupported renderer features. Aim for a full port. Do not silently substitute a miniature demo, rewrite the game in another engine, drop features or switch to rented GPU streaming.

```sh
python scripts/unreal_web.py build --engine "<UE>" --project "<copy>/Game.uproject" --sdk "<emsdk>" --out "<new-archive>"
```

The command prints the plan. For a requested build, check the plan against the engine docs and repeat with --execute. This runs Shipping BuildCookRun locally. For custom options, adapt the UAT command or use the project's existing pipeline. Keep logs private. Fix the first actionable failure, then retry in a new output directory. Stop if further work would require unavailable source, licenses, tools or a change in scope.

## 3. Test and deliver

Read [Static hosting and release checks](references/release.md). Serve the packaged stage with the engine launcher or local server. Test actual gameplay in a clean browser profile. Inspect the GPU selected by the game, frame times and saves. Verify on a second GPU if available.

```sh
python scripts/unreal_web.py bundle --engine "<UE>" --stage "<new-archive>/Wasm" --out "<new-release>"
python scripts/check_host.py "http://127.0.0.1:<port>/"
```

The bundle command invokes engine validation and release scanning, then writes public files into site.zip. Keep private-plan and debug symbols local. Configure the host before serving the extracted files. If the engine uses another manifest format, use its native checks.

Return the build or concrete blockers, the browser URL when running, the exact engine and SDK versions, verified actions, measured performance, missing features and remaining steps. Distinguish build, host checks and gameplay tests. Publish only to an authorized destination, then verify the public URL anonymously.
