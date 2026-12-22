# Static hosting and release checks

## What to serve

The player runs C++ compiled to WebAssembly. WebGPU renders on the device. Distribute a static release over HTTPS or loopback HTTP. No GPU server is needed for this path. Multiplayer, save sync and authentication may require separate services.

For the supported platform read Engine/Platforms/Wasm/Docs/Deploy.md. Use the engine's local launcher or Build/Tools/web/serve.py with the documented options. Keep it bound to loopback. A generic file server often lacks the isolation headers required for threads.

The bundle helper invokes check_stage.py and deploy.py --host static locally. It stores the plan's objects, including approved Brotli sidecars, at the archive root. site.zip is a transport archive. Extract it into a clean directory. The private-plan folder can include absolute paths and server templates. Review warnings and inspect the final public tree. Do not publish the parent folder, source, local saves, credentials, build logs, private paths or Wasm-Debug. Confirm redistribution rights and keep required notices.

## Vercel starting point

Check current per-file, file-count, total storage and transfer limits for the chosen plan. Count retained releases too. A game can exceed limits even when the web menu fits. Prepare a separate directory with only the release files in public/ and a vercel.json beside it. For same-origin raw files this is a minimal starting point.

```json
{
  "framework": null,
  "outputDirectory": "public",
  "headers": [
    {
      "source": "/(.*)",
      "headers": [
        {"key":"Cross-Origin-Opener-Policy","value":"same-origin"},
        {"key":"Cross-Origin-Embedder-Policy","value":"require-corp"},
        {"key":"Cross-Origin-Resource-Policy","value":"same-origin"},
        {"key":"Cache-Control","value":"no-cache"}
      ]
    }
  ]
}
```

Exclude unused sidecars when the host serves raw files. Preserve any files the loader explicitly requests. For a prebuilt deployment use the host's Build Output API equivalent. Do not blindly merge with an existing application's routing rules.

- Require correct MIME types, especially application/wasm. Never serve index.html as a fallback for missing data files.
- If serving Brotli bytes under the original URL, send Content-Encoding br and the original MIME. Check the decoded hash. Avoid double compression. Range reads must address the original uncompressed byte offsets.
- Prefer supported cook chunking or range-capable object storage for oversized files. Check CORS, CORP, range headers and routing when using a separate domain.
- Another option for giant raw archives is immutable, SHA-256-named blocks. One tested design used 4 MiB blocks and a service worker to expose a single logical archive. This requires code specific to the loader. Preserve its existing handlers. Verify hashes, support reads crossing block boundaries and the shorter final block, return correct 206 and 416 responses and bound memory. Test upgrades with old tabs still open. Splitting files alone breaks the engine.
- Cache content-addressed blocks as immutable. Revalidate entry pages, manifests and service workers. Keep older assets available during rollout and rollback.

## Acceptance

The included check_host.py probes an authorized URL without login, checks isolation headers and Wasm MIME, and requests 64 raw bytes of the largest archive. Use --block blocks/<hash>.bin for a virtual archive. That verifies an individual block only. Exercise the logical archive through the running browser service worker.

Use the engine's webdoctor.py and browser harness when available. Check window.crossOriginIsolated, WebGPU device creation, the final manifest and decoded code hashes, data loaded beyond the first level and errors after reload. Repeat from a warm profile. An HTTP 200 or title screen alone does not establish playable delivery.

If deployment is authorized, verify account, project, domain and quota, create a staged release, verify it and promote once. Test the anonymous public link, and record the prior deployment for rollback. Never increase spending, drop protection or prune existing releases to force a deployment through.
