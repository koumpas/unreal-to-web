"""Local helper for UE distributions with Engine/Platforms/Wasm. Python 3.10+."""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def require(test, why):
    if not test:
        raise ValueError(why)


def new_output(dest, *inputs):
    dest = dest.resolve()
    require(not dest.exists(), "Output must be new")
    for path in inputs:
        require(not dest.is_relative_to(path.resolve()), "Output is inside an input tree")
    return dest


def inspect(a, engine, platform):
    p = a.project.resolve()
    require(p.suffix.lower() == ".uproject" and p.is_file(), "Pass a source .uproject file")
    project = read(p)
    uat = engine / "Build/BatchFiles" / ("RunUAT.bat" if os.name == "nt" else "RunUAT.sh")
    pin = platform / "Config/Wasm_SDK.json"
    version = engine / "Build/Build.version"
    sdk = a.sdk or os.getenv("WASM_EMSDK_ROOT") or os.getenv("EMSDK")
    sdk = Path(sdk).resolve() if sdk else None
    expected = read(pin).get("MainVersion") if pin.exists() else None
    installed = None
    compiler = False
    if sdk:
        em = sdk / "upstream/emscripten"
        marker = em / "emscripten-version.txt"
        if marker.is_file():
            installed = marker.read_text().strip().strip('"')
        compiler = any((em / name).is_file() for name in ("emcc", "emcc.bat", "emcc.exe", "emcc.py"))
    blockers = []
    if not (platform / "Config/DataDrivenPlatformInfo.ini").is_file() or not expected:
        blockers.append("No recognized Wasm platform and SDK pin. Check the engine distribution.")
    if not uat.is_file() or not version.is_file():
        blockers.append("Missing RunUAT or engine version metadata.")
    if sdk and (installed != expected or not compiler):
        blockers.append("Selected emsdk does not match this helper's expected layout or pinned version.")
    v = read(version) if version.is_file() else {}
    pair = f"{v.get('MajorVersion')}.{v.get('MinorVersion')}"
    assoc = project.get("EngineAssociation", "")
    if re.fullmatch(r"\d+\.\d+", assoc) and assoc != pair:
        blockers.append("Engine version mismatch. Resolve the association on a separate project copy.")
    print(json.dumps({
        "project": p.name, "association": assoc, "engine": pair, "changelist": v.get("Changelist"),
        "sdk_pin": expected, "sdk_marker": installed, "sdk_root": str(sdk) if sdk else "Engine discovery required",
        "modules": [m["Name"] for m in project.get("Modules", [])],
        "explicit_plugins_to_review": [m["Name"] for m in project.get("Plugins", []) if m.get("Enabled")],
        "project_volume_free_GiB": round(shutil.disk_usage(p.parent).free/2**30, 1),
        "blockers": blockers, "compatibility": "unverified until built and played"
    }, indent=2), flush=True)
    require(not blockers, "Resolve preflight blockers")
    if a.command == "inspect":
        return
    dest = new_output(a.out, p.parent, engine)
    cmd = [str(uat), "BuildCookRun", "-project="+str(p), "-platform=Wasm",
           "-clientconfig=Shipping", "-build", "-cook", "-stage", "-pak", "-iostore",
           "-package", "-archive", "-archivedirectory="+str(dest), "-unattended", "-nop4"]
    if os.name == "nt":
        require(not re.search(r'[&|<>^%!"\r\n]', ''.join(cmd)+str(sdk)), "Use simple trusted paths for RunUAT")
    print(json.dumps(cmd), flush=True)
    if not a.execute:
        print("Plan only. Run with --execute on a reviewed project copy.")
        return
    env = os.environ.copy()
    if sdk:
        env["WASM_EMSDK_ROOT"] = str(sdk)
    dest.mkdir(parents=True)
    subprocess.run(cmd, cwd=engine.parent, env=env, check=True)
    require((dest/"Wasm/index.html").is_file(), "Expected Wasm stage absent. Inspect the UAT archive layout.")
    print("Stage created. Browser and release checks still required.")


def bundle(a, engine, platform):
    stage = a.stage.resolve()
    dest = new_output(a.out, stage, engine)
    tools = platform / "Build/Tools/deploy"
    for f in ("index.html", "wasm-cache.json", "sw.js"):
        require((stage/f).is_file(), "Expected packaged Wasm stage, missing "+f)
    for f in ("check_stage.py", "deploy.py"):
        require((tools/f).is_file(), "Missing engine release tool "+f)
    # Release tools read the stage. Reject links and unexpected private files first.
    for folder, dirs, files in os.walk(stage):
        for name in dirs+files:
            path = Path(folder)/name
            require(not path.is_symlink() and path.resolve()==path, "Linked stage entry "+name)
            require(not name.startswith(".") or name==".htaccess", "Hidden stage entry "+name)
            require(path.suffix.lower() not in {".pem",".key",".uproject",".cpp",".sav"}, "Private stage entry "+name)
    dest.mkdir(parents=True)
    subprocess.run([sys.executable,str(tools/"check_stage.py"),str(stage)],check=True)
    plan = dest/"private-plan"
    subprocess.run([sys.executable,str(tools/"deploy.py"),"--stage",str(stage),"--host","static",
                    "--prefix","site","--out",str(plan)],check=True)
    record = read(plan/"deploy-plan.json")
    require(record["blocked"] is False, "Engine release plan blocked")
    names = {}
    for entry in record["objects"]:
        key = entry["key"]
        require(key.startswith("site/"), "Unexpected deploy plan layout")
        name = key[5:]
        require(not any(s in ("", ".", "..") for s in name.split("/")) and
                "\\" not in name and ":" not in name, "Unsafe deploy key")
        src = stage/name
        require(src.is_file() and src.resolve()==src and src.stat().st_size==entry["size"],
                "Stage changed during validation")
        require(name not in names, "Duplicate deploy key")
        names[name] = entry["size"]
    require("index.html" in names and any(f.endswith(".wasm") for f in names), "Incomplete object list")
    print("Largest objects (bytes)", sorted(names.items(), key=lambda x:-x[1])[:5])
    require(shutil.disk_usage(dest).free>sum(names.values())+1024**2, "Insufficient disk for bundle")
    temp=dest/"site.partial"
    with zipfile.ZipFile(temp,"x",compression=zipfile.ZIP_STORED,strict_timestamps=False) as z:
        for name in names:
            z.write(stage/name,name)
    with zipfile.ZipFile(temp) as z:
        require(z.testzip() is None, "Archive CRC check failed")
    temp.rename(dest/"site.zip")
    print("site.zip verified. Configure the host separately. Keep private-plan local.")


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    sub=ap.add_subparsers(dest="command",required=True)
    for name in ("inspect","build","bundle"):
        p=sub.add_parser(name)
        p.add_argument("--engine",type=Path,required=True,help="UE installation root or its Engine folder")
        if name!="bundle":
            p.add_argument("--project",type=Path,required=True)
            p.add_argument("--sdk",type=Path)
        else:
            p.add_argument("--stage",type=Path,required=True)
        if name!="inspect":
            p.add_argument("--out",type=Path,required=True)
        if name=="build":
            p.add_argument("--execute",action="store_true")
    a=ap.parse_args()
    engine=a.engine.resolve()
    if (engine/"Engine").is_dir():
        engine=engine/"Engine"
    (bundle if a.command=="bundle" else inspect)(a,engine,engine/"Platforms/Wasm")


if __name__=="__main__":
    try:
        main()
    except (ValueError, OSError, KeyError, subprocess.CalledProcessError) as e:
        sys.exit(str(e))
