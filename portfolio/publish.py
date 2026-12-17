"""Build the private MindVault archive from finalized records on main."""
import datetime as dt
import json
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import urlsplit


def git(*args):
    return subprocess.check_output(["git", *args], text=True).strip()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def string(s):
    return isinstance(s, str) and 0 < len(s.strip()) <= 5000


def link(x):
    require(isinstance(x, dict) and set(x) == {"label", "url"} and string(x["label"]) and string(x["url"]), "expected a labeled link")
    u = urlsplit(x["url"])
    require(u.scheme == "https" and u.hostname and not u.username and not u.password, "only credential-free HTTPS links are allowed")


def validate(x, name):
    allowed = {"status","id","week","title","objectives","shipped","documentation","architecture","decisions","demo","repository","release","outcomes","lessons","reflection"}
    require(isinstance(x, dict) and set(x) <= allowed, "unknown field")
    require(x.get("status") == "final", "expected final status")
    require(name == x.get("id") and re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*",name) and len(name)<=100, "use a stable slug matching the filename")
    w = re.fullmatch(r"([0-9]{4})-W([0-9]{2})", x.get("week",""))
    require(w and dt.date.fromisocalendar(int(w[1]),int(w[2]),1), "use an ISO week such as YYYY-Www")
    require(string(x.get("title")), "title missing")
    for k in ("objectives","shipped","architecture","outcomes","lessons"):
        a=x.get(k,[])
        require(isinstance(a,list) and all(map(string,a)), f"{k} must contain text")
    require(x.get("objectives") or x.get("shipped"), "supply objectives or capabilities shipped")
    for k in ("documentation","decisions"):
        require(isinstance(x.get(k,[]),list), f"{k} must be a list")
    for item in x.get("documentation",[]): link(item)
    for item in x.get("decisions",[]):
        require(isinstance(item,dict) and set(item)=={"decision","tradeoff"} and all(map(string,item.values())), "each decision needs its tradeoff")
    if "reflection" in x:
        notes = x["reflection"]
        fields = {"question", "options", "why", "howDecided", "hurdle", "designChange", "nextStep"}
        require(isinstance(notes, dict) and set(notes) <= fields, "unknown reflection field")
        for key, value in notes.items():
            if key == "options":
                require(isinstance(value, list) and all(map(string, value)), "options must be a list of short option names")
            else:
                require(value is None or string(value), f"{key} must be a sentence or null")
    for k in ("demo","release","repository"):
        if x.get(k) is not None: link(x[k])
    return {k:v for k,v in x.items() if k!="status"}


def build(destination):
    out=Path(destination)
    archive=json.loads(out.read_text()) if out.exists() else {"schemaVersion":1,"project":"mindvault","submissions":[]}
    require(archive["schemaVersion"]==1 and archive["project"]=="mindvault", "unexpected archive")
    records={r["id"]:r for r in archive["submissions"]}
    head=git("rev-parse","HEAD")
    cursor=archive.get("sourceCommit")
    commits=git("rev-list","--first-parent","--reverse",f"{cursor}..{head}" if cursor else head,"--","portfolio/submissions").splitlines()
    for sha in dict.fromkeys([*commits,head]):
        for path in git("ls-tree","-r","--name-only",sha,"--","portfolio/submissions").splitlines():
            if not re.fullmatch(r"portfolio/submissions/[a-z0-9-]+\.json",path): 
                if path.endswith(".json") and sha==head: raise ValueError("invalid submission filename")
                continue
            try:
                x=json.loads(git("show",f"{sha}:{path}"))
                if x.get("status")=="draft": continue
                entry=validate(x,Path(path).stem)
                existing=records.get(entry["id"])
                if existing:
                    require(entry=={k:v for k,v in existing.items() if k not in ("sourceCommit","publishedAt")}, "already published; use a new ID for a correction")
                else:
                    records[entry["id"]]={**entry,"sourceCommit":sha,"publishedAt":git("show","-s","--format=%cI",sha)}
            except (ValueError,TypeError,KeyError,AttributeError) as exc:
                if sha==head: raise ValueError(f"{path}: {exc}") from exc
    archive.update(sourceCommit=head,submissions=sorted(records.values(),key=lambda x:(x["week"],x["publishedAt"],x["id"]),reverse=True))
    out.write_text(json.dumps(archive,indent=2,ensure_ascii=False)+"\n")


if __name__=="__main__": build(sys.argv[1])
