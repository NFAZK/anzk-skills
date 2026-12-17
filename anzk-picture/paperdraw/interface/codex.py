"""codex: one turn of a conversation with Codex, on a subscription or on an API key, whichever the program is signed in with."""
import json
import os
import pathlib
import shutil
import subprocess
import sys
import time

PROGRAM = shutil.which("codex.cmd") or shutil.which("codex") or "codex"
MODEL = "gpt-6.3-astra"
HOME = os.environ.get("CODEX_HOME") or os.path.expanduser("~/.codex")
PRINTS = False         # its sandbox starts no browser: a printer outside watches the folder
IMAGES = True          # it has a tool that generates images
PLACES = 4             # conversations at the same time; short calls for illustrations have two places of their own


def permissions(read, write):
    """An artist or proofreader sees its folder, the paths named here and Python, nothing else of the disk."""
    python = pathlib.Path(sys.executable)
    paths = [python.parents[1], python.resolve().parents[1], *read]
    if write:
        paths.append(pathlib.Path(HOME) / "generated_images")
    rules = ['":minimal"="read"', f'":project_roots"={{"."="{"write" if write else "read"}"}}']
    rules += [f'{json.dumps(p)}="read"' for p in dict.fromkeys(str(pathlib.Path(p).absolute()) for p in paths)]
    return ["-c", 'default_permissions="artist"', "-c", "permissions.artist.filesystem={" + ",".join(rules) + "}"]


def turn(text, folder, system=None, session=None, images=(), read=(), write=(), commands=(), helper=False, effort="high", timeout=2700, log=None):
    exe = shutil.which(PROGRAM) or PROGRAM
    if system:
        text = system + "\n\n" + text
    if images:
        text += "\n\nThe attached pictures, in order: " + ", ".join(p.stem for p in images) + "."
    cmd = [exe, "exec", "--json", "--skip-git-repo-check", "-m", MODEL, "-c", f'model_reasoning_effort="{effort}"',
           "-c", 'approval_policy="never"', "-c", "skills.include_instructions=false", "-C", str(folder)]
    if sys.platform == "win32":
        cmd += ["-s", "workspace-write" if (write or helper) else "read-only"]
    else:
        cmd += ["-s", "workspace-write" if write else "read-only"] if helper else permissions([*read, *images], write)
    for path in dict.fromkeys([*write, *read]):
        if path != folder and pathlib.Path(path).is_dir():
            cmd += ["--add-dir", str(path)]
    cmd += ["resume"] if session else []           # the pictures follow "resume": before it they would swallow the word
    for p in images:
        cmd += ["-i", str(p)]
    cmd += [session, "-"] if session else ["--", "-"]
    start = time.time()
    p = subprocess.run(cmd, input=text, capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=folder, timeout=timeout, env=dict(os.environ, CODEX_HOME=HOME))
    if log:
        log.write_text((p.stdout or "") + (p.stderr or ""), encoding="utf-8")
    said, used, thread, turns, faults = "", {}, session, 0, []
    for line in p.stdout.splitlines():
        try:
            d = json.loads(line)
        except ValueError:
            continue
        item = d.get("item") or {}
        if d.get("type") in ("error", "turn.failed"):
            faults.append(str(d.get("message") or (d.get("error") or {}).get("message") or ""))
        thread = d.get("thread_id") or thread
        used = d.get("usage") or used
        turns += item.get("type") == "command_execution" and d["type"] == "item.completed"
        if item.get("type") == "agent_message" and item.get("phase", "final_answer") == "final_answer":
            said = item["text"]
    if not said:
        raise RuntimeError(f"no answer (exit {p.returncode}) {(faults or [p.stderr[-300:]])[-1]}")
    if session and thread != session:
        raise RuntimeError(f"a new conversation began instead of going on with {session}")
    return {"text": said.strip(), "session": thread, "seconds": round(time.time() - start), "turns": turns, "in": used.get("input_tokens"), "out": used.get("output_tokens")}
