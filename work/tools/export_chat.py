"""Back up this project's Claude Code chat: raw transcripts + memory + a readable Markdown transcript.

usage: python export_chat.py [out_dir]          (default: <project>/chat_backup/<YYYY-MM-DD_HHMM>)
The Markdown keeps user messages, assistant text and one line per tool call (name + short input); tool results
are cut to a few lines. Secrets that look like API tokens are masked in the Markdown (raw copies are kept as-is,
so chat_backup/ must stay git-ignored).
"""
import json, os, re, shutil, sys, time

PROJ = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
SRC = os.path.expanduser("~/.claude/projects/" + re.sub(r"[^A-Za-z0-9]", "-", PROJ))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(PROJ, "chat_backup", time.strftime("%Y-%m-%d_%H%M"))
SECRET = re.compile(r"(KGAT_[A-Za-z0-9]{8,}|gh[opsu]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|sk-[A-Za-z0-9-]{20,}"
                    r"|\"key\"\s*:\s*\"[0-9a-f]{32}\"|password=\S+)")


def mask(s):
    return SECRET.sub(lambda m: m.group(0)[:6] + "…[masked]", s)


def text_of(content):
    if isinstance(content, str):
        return content
    return "\n".join(c.get("text", "") for c in content if isinstance(c, dict) and c.get("type") == "text")


def short(v, n=300):
    s = v if isinstance(v, str) else json.dumps(v, ensure_ascii=False)
    s = s.replace("\n", " ⏎ ")
    return s if len(s) <= n else s[:n] + " …"


def to_md(jsonl, title):
    lines = ["# " + title, ""]
    for raw in open(jsonl, encoding="utf-8"):
        try:
            o = json.loads(raw)
        except Exception:
            continue
        t, ts = o.get("type"), (o.get("timestamp") or "")[:16].replace("T", " ")
        msg = o.get("message") or {}
        if t == "user":
            c = msg.get("content")
            if isinstance(c, list) and any(isinstance(x, dict) and x.get("type") == "tool_result" for x in c):
                for x in c:
                    if isinstance(x, dict) and x.get("type") == "tool_result":
                        r = x.get("content")
                        r = text_of(r) if isinstance(r, list) else str(r or "")
                        body = "\n".join(r.splitlines()[:6])
                        lines += ["<details><summary>tool result</summary>", "", "```", mask(body[:1500]), "```", "</details>", ""]
                continue
            s = text_of(c).strip()
            if s:
                lines += [f"## 🧑 User · {ts}", "", mask(s), ""]
        elif t == "assistant":
            for x in msg.get("content") or []:
                if not isinstance(x, dict):
                    continue
                if x.get("type") == "text" and x.get("text", "").strip():
                    lines += [f"### 🤖 Claude · {ts}", "", mask(x["text"].strip()), ""]
                elif x.get("type") == "tool_use":
                    inp = x.get("input") or {}
                    key = inp.get("description") or inp.get("command") or inp.get("file_path") or inp.get("prompt") or inp
                    lines += [f"- 🔧 **{x.get('name')}**: `{mask(short(key, 240))}`", ""]
    return "\n".join(lines)


os.makedirs(OUT, exist_ok=True)
n = 0
for name in sorted(os.listdir(SRC)):
    p = os.path.join(SRC, name)
    if name.endswith(".jsonl"):
        shutil.copy2(p, os.path.join(OUT, name))
        open(os.path.join(OUT, name[:-6] + ".md"), "w", encoding="utf-8").write(to_md(p, "Chat " + name[:-6]))
        n += 1
    elif os.path.isdir(p):
        shutil.copytree(p, os.path.join(OUT, name), dirs_exist_ok=True)
        sub = os.path.join(p, "subagents")
        if os.path.isdir(sub):
            for f in sorted(os.listdir(sub)):
                if f.endswith(".jsonl"):
                    open(os.path.join(OUT, name, "subagents", f[:-6] + ".md"), "w", encoding="utf-8").write(
                        to_md(os.path.join(sub, f), "Subagent " + f[:-6]))
print(f"backed up {n} transcript(s) + memory/subagents from {SRC}\n -> {OUT}")
for root, _, files in os.walk(OUT):
    for f in files:
        if f.endswith(".md") and root == OUT:
            print("   ", f, f"{os.path.getsize(os.path.join(root, f)) / 1e6:.1f} MB")
