"""Check static delivery from an authorized HTTP(S) endpoint. No browser or credentials."""
import argparse
import json
import re
import sys
from urllib.parse import urlsplit, quote, urljoin
from urllib.request import build_opener, HTTPRedirectHandler, Request


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def check(ok, message):
    if not ok:
        raise ValueError(message)


def probe(base, block=None):
    u = urlsplit(base)
    check(u.hostname and not (u.username or u.password or u.query or u.fragment)
          and (u.scheme=="https" or (u.scheme=="http" and u.hostname in {"localhost","127.0.0.1","::1"})),
          "Supply a public HTTPS or loopback directory URL without credentials")
    op = build_opener(NoRedirect())
    def get(path, method="GET", headers=None):
        check(not any(s in ("", "..", ".") for s in path.split("/")) and
              not re.search(r"[:\\?#%]",path), "Expected a plain relative path")
        url=urljoin(base.rstrip("/")+"/",quote(path))
        return op.open(Request(url,method=method,headers=headers or {}),timeout=25)

    for path in ["index.html","sw.js"]:
        with get(path) as res:
            check(res.status==200, path+" missing")
            h=res.headers
            check(h.get("Cross-Origin-Opener-Policy")=="same-origin",path+" missing COOP same-origin")
            check(h.get("Cross-Origin-Embedder-Policy") in {"require-corp","credentialless"},
                  path+" missing COEP")
            types = ["text/html"] if path.endswith(".html") else ["text/javascript","application/javascript"]
            check(h.get_content_type() in types, path+" incorrect MIME")
    with get("wasm-cache.json") as res:
        objects=json.loads(res.read(8*1024**2))
    check(isinstance(objects,list),"Unsupported or disabled manifest")
    wasm=[o["url"] for o in objects if o["url"].endswith(".wasm")]
    check(wasm,"No Wasm module in manifest")
    with get(wasm[0],"HEAD",{"Accept-Encoding":"br"}) as res:
        check(res.headers.get_content_type()=="application/wasm","Incorrect Wasm MIME")
    archives=[o for o in objects if o["url"].endswith(".ucas") and o.get("size",0)>=64]
    target=block or (max(archives,key=lambda o:o["size"])["url"] if archives else None)
    if target:
        with get(target,headers={"Range":"bytes=0-63","Accept-Encoding":"identity"}) as res:
            check(res.status==206 and re.fullmatch(r"bytes 0-63/\d+",res.headers.get("Content-Range",""))
                  and not res.headers.get("Content-Encoding") and len(res.read(65))==64,
                  "Incorrect raw byte range response")
    print("Page and worker headers, manifest and Wasm MIME passed.")
    print("64-byte range passed." if target else "No range target tested.")
    print("Still verify the decoded hashes, active GPU, service worker and gameplay in a browser.")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("base")
    p.add_argument("--block",help="Relative path to a raw block when a service worker virtualizes the archive")
    a=p.parse_args()
    try:
        probe(a.base,a.block)
    except (OSError,ValueError,KeyError) as e:
        sys.exit(str(e))
