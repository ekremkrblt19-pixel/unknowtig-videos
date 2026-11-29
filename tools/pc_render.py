# Läuft IN Blender auf dem PC (über das Blender-MCP-Tool execute_blender_code).
# Laden:  import urllib.request; exec(urllib.request.urlopen(URL_ZU_DIESER_DATEI).read().decode())
# Dann:   result = start(slug, sha, ranges)   |   result = status()   |   result = done()
import bpy, os, subprocess, threading, time, urllib.request, re

BASE = r"C:\Users\ekrem\Documents\Videos3D"
JOBS = os.path.join(BASE, "jobs")
AUTO = os.path.join(BASE, "automation")
REPO_RAW = "https://raw.githubusercontent.com/ekremkrblt19-pixel/unknowtig-videos/"

def start(slug, sha, ranges, rx=720, ry=1280, samples=None, engine="EEVEE", mblur=True, tag=None):
    """Lädt lib3d.py + arbeit/<slug>/szenen3d.py (Commit sha) und rendert jede Szene als eigenes MP4 im Hintergrund.
    engine: "EEVEE" (Standard, ca. 2,5-3x schneller) oder "CYCLES". samples: Standard 32 (EEVEE) bzw. 16 (Cycles).
    tag: optionaler Zusatz am Job-Ordner (z. B. für Testläufe), sonst jobs/<slug>."""
    samples = samples or (32 if engine.upper() == "EEVEE" else 16)
    jd = os.path.join(JOBS, slug + (f"-{tag}" if tag else "")); os.makedirs(jd, exist_ok=True)
    for rel, name in (("tools/lib3d.py", "lib3d.py"), (f"arbeit/{slug}/szenen3d.py", "szenen3d.py")):
        data = urllib.request.urlopen(REPO_RAW + sha + "/" + rel, timeout=60).read()
        open(os.path.join(jd, name), "wb").write(data)
    st = {"slug": slug, "engine": engine.upper(), "dir": jd, "done": [], "current": None, "t0": time.time(), "error": None, "n": len(ranges)}
    bpy.app.driver_namespace["unknowtig_job"] = st
    def worker():
        try:
            for i, (a, b) in enumerate(ranges, 1):
                st["current"] = i
                env = dict(os.environ, RX=str(rx), RY=str(ry), SAMPLES=str(samples), MODE="anim", OUT=jd,
                           FRAMES=f"{a}-{b}", NAME=f"s{i:02d}_", GPU="1", LIB3D=os.path.join(jd, "lib3d.py"),
                           ENGINE=engine.upper(), MBLUR="1" if mblur else "0")
                with open(os.path.join(jd, f"s{i:02d}.log"), "w") as log:
                    r = subprocess.run([bpy.app.binary_path, "-b", "--factory-startup", "--python", os.path.join(jd, "szenen3d.py")],
                                       env=env, stdout=log, stderr=subprocess.STDOUT, cwd=jd,
                                       creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
                st["done"].append((i, r.returncode, round(time.time() - st["t0"])))
                if r.returncode != 0:
                    st["error"] = f"Szene {i} fehlgeschlagen, siehe s{i:02d}.log"; break
            st["current"] = "fertig"
        except Exception as e:
            st["error"] = repr(e)
    threading.Thread(target=worker, daemon=True).start()
    return {"started": True, "dir": jd}

def status():
    st = bpy.app.driver_namespace.get("unknowtig_job")
    if not st: return {"job": None}
    info = {k: st.get(k) for k in ("slug", "engine", "done", "current", "error", "n")}
    info["elapsed_s"] = round(time.time() - st["t0"])
    cur = st["current"]
    if isinstance(cur, int):
        p = os.path.join(st["dir"], f"s{cur:02d}.log")
        if os.path.exists(p):
            txt = open(p, errors="ignore").read()
            fr = re.findall(r"Video append frame (\d+)", txt); info["last_frame"] = fr[-1] if fr else None
            info["log_tail"] = txt[-400:] if st["error"] else ""
    info["files"] = sorted(f for f in os.listdir(st["dir"]) if f.endswith(".mp4"))
    return info

def done():
    """Signal an das Morgen-Skript: fertig, PC darf wieder schlafen."""
    os.makedirs(AUTO, exist_ok=True)
    open(os.path.join(AUTO, "run_done.flag"), "w").write(time.strftime("%Y-%m-%d %H:%M:%S"))
    return {"done_flag": True}

def read_key():
    return open(os.path.join(AUTO, "elevenlabs.key")).read().strip()
