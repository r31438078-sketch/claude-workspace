"""Build the HyperFrames projects: python3 build.py [sim-id ...]"""
import json, sys, pathlib, importlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from sim_lib import write_project, ROOT

MODS = {"sim-fever": "scenes_fever", "sim-cough": "scenes_cough", "sim-abd": "scenes_abd", "sim-fs": "scenes_fs"}


def main(ids):
    specs = {s["id"]: s for s in json.loads((ROOT / "tools" / "specs.json").read_text())}
    for sid in ids or list(MODS):
        mod = importlib.import_module(MODS[sid])
        timing = json.loads((ROOT / "audio" / sid / "timing.json").read_text())
        scenes = write_project(specs[sid], timing, mod.SCENES, ROOT / "projects" / sid)
        print(sid, "->", ROOT / "projects" / sid, f"{len(scenes)} scenes, {timing['total']:.1f}s")


if __name__ == "__main__":
    main(sys.argv[1:])
