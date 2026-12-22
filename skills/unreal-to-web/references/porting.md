# Porting and gameplay checks

## Baseline

Start from one working desktop scene. Record the expected input, camera, combat or interaction, lighting and save outcome. Make a checklist of all campaign maps, story branches, transitions and network modes. Use the same save and camera for comparisons where possible. A successful boot proves very little about those systems.

## Build dependencies

Inspect Engine/Platforms/Wasm/Docs when available, especially GettingStarted, SupportMatrix, Shipping, Networking, PageContract and Performance. The reference build used an Unreal 5.9 distribution with Emscripten 6.0.10. Use the local distribution's own SDK pin. For AutoSDK, check the host and platform directories. Use process-local environment variables. A version marker cannot confirm that emcc actually runs.

Check the project descriptor, .uplugin and Build.cs files, including inherited plugins. Look for platform allowlists, native static libraries, assembly, desktop filesystem assumptions and blocking calls. A Windows DLL cannot execute inside a Wasm module. Build a compatible library, isolate a platform-specific implementation, or explain the blocker. Blueprint-only projects still need an engine game target and compatible plugins.

Keep gameplay shared. Put browser adaptations behind platform guards or in the browser template. Use the supported shader tier and recook content. Verify materials, shadows, reflections, transparency, foliage, particles and animation in motion. Include maps, dynamically loaded assets and loose data files explicitly when cooking would miss them. Avoid transplanting memory limits, scene scales or worker counts from another project. On memory exhaustion, measure resident memory, commit headroom, Wasm heap, thread count and simultaneous asset decoding.

## Browser integration

- Account for pointer lock and audio activation on a user gesture. The click that captures the mouse must not attack. Release held keys on blur, pause or disconnect. Provide clickable actions and shortcuts that avoid browser commands. Test labels, modifiers and non-US keyboards.
- Use versioned, origin-scoped browser saves. Check persistence after reload and recovery from a failed write. Test using a temporary profile. Migration between browser profiles, sites and desktop saves requires explicit handling.
- Review multiplayer transport independently. Browser clients cannot use arbitrary native sockets. Validate the engine's supported transport and server compatibility with two real clients before claiming parity.
- Inspect the GPU used by the actual rendering context. A separate adapter query can disagree. A high-performance preference is only a hint. Never change OS graphics preferences or restart a user's browser automatically.

## Performance

Measure cold start and warm replay separately. With the same camera path report browser, GPU, viewport, internal render and canvas resolution, settings, elapsed seconds, average FPS and p95 frame interval. Label headless results. Game and render threads can overlap. GPU command timing can exclude copies and presentation.

For 60 FPS the budget is 16.67 ms. If GPU-bound, trial a lower render scale and fewer or shorter sun-shadow cascades. If CPU-bound, profile animation, simulation, draw calls and uploads before dropping quality. For adaptive settings use several seconds of samples, hysteresis, a floor, a recovery path and a cooldown. Restore detail if the change buys little. Skip hidden tabs, loading and pause screens. Keep a fixed preset available.

Exercise a crowded scene, a level transition, combat, save and reload. Compare to desktop captures and record actual mismatches. Use isolated tests for disabled networking and return visits. Never infer full offline support from a scene that keeps running after disconnection.
