"""Maintain private weekly review assets after the private archive has been saved."""
import hashlib
import json
import os
import re
import sys
from collections import defaultdict
from pathlib import Path
from urllib.parse import quote
from urllib.request import Request, urlopen

REPO = "Kanchanedb/mindvault-private"
SITE = "https://kanchan-mohitey.kanchan-mohitey.chatgpt.site/build-in-public/mindvault/"
TAG = "mindvault-builder-ledger"
TITLE = "MindVault builder ledger and LinkedIn drafts"
BODY = """Review workspace for the repository owner and collaborators with write access. Keep this release in draft.

Open a weekly Markdown attachment to find a LinkedIn draft, the source submission, a decision record and any missing details to review. Copy the draft into LinkedIn if you decide to share it. The workflow never posts to LinkedIn.

The first attachment appears after a finalized weekly submission. A later submission for the same week creates a numbered edition. Previous editions stay available. Unchanged weeks are skipped.
"""


def note(s):
    s=" ".join(s.split()).strip()
    return s if not s or s[-1] in ".?!…’”" else s+"."


def options_text(items):
    if not items: return ""
    if len(items)==1: return "One option I considered was " + note(items[0])
    return "I considered " + note(", ".join(items[:-1]) + " or " + items[-1])


def source(r):
    # Never put a private submission ID, attachment or Drive URL into post text.
    for link in r.get("documentation", []):
        url = link["url"]
        if re.fullmatch(r"https://github\.com/Kanchanedb/mindvault/blob/(?:main|[0-9a-f]{40})/docs/case-study\.md#[0-9]{2,}", url):
            return url
    return SITE+"#weekly"


def compose(week, records):
    # Prefer a record with an actual decision, breaking ties in favor of newer records.
    r=max(records,key=lambda x:(bool(x.get("decisions")),bool(x.get("reflection",{}).get("why")),x["publishedAt"],x["id"]))
    f=r.get("reflection",{})
    d=(r.get("decisions") or [{}])[0]
    first=lambda values: next(iter(values or []),"")
    choices=f.get("options",[])
    # The author's words carry the story. Never infer motivation, impact, bugs, or a choice.
    opening=f.get("question") or r["title"]
    parts=[opening,options_text(choices),d.get("decision"),f.get("why"),d.get("tradeoff"),f.get("howDecided"),
           f.get("hurdle"),f.get("designChange"),first(r.get("shipped")),
           first(r.get("outcomes")),first(r.get("lessons")),f.get("nextStep")]
    link=source(r)
    paragraphs=["My MindVault build notes for week "+str(int(week[-2:]))+" of "+week[:4]+"."]
    seen=set()
    for item in parts:
        if not item: continue
        line=note(item)
        if line.casefold() in seen: continue
        seen.add(line.casefold())
        if len("\n\n".join(paragraphs+[line,link]))<=2700: paragraphs.append(line)
    paragraphs.append(link)
    return "\n\n".join(paragraphs)


def markdown(week, records):
    content=["# MindVault | "+week,"## LinkedIn draft",compose(week,records),"## Decision and execution ledger"]
    for r in sorted(records,key=lambda r:(r["publishedAt"],r["id"])):
        f=r.get("reflection",{})
        pairs=r.get("decisions",[])
        content+=["### "+r["title"],"[Public evidence]("+source(r)+") · [Source at finalization](https://github.com/"+REPO+"/blob/"+r["sourceCommit"]+"/portfolio/submissions/"+r["id"]+".json)"]
        fields=[("Question", [f.get("question")]),("Objectives",r.get("objectives",[])),("Options considered",f.get("options",[])),
                ("Decisions and trade-offs",[d["decision"]+" — "+d["tradeoff"] for d in pairs]),
                ("Why this option",[f.get("why")]),("How the decision was made",[f.get("howDecided")]),
                ("Hurdle or error",[f.get("hurdle")]),("Design pattern or change",[f.get("designChange")]),
                ("What shipped",r.get("shipped",[])),("Observed outcomes",r.get("outcomes",[])),
                ("What I learned",r.get("lessons",[])),("Next experiment",[f.get("nextStep")])]
        gaps=[]
        for title,items in fields:
            present=[s for s in items if s]
            if present: content.append("**"+title+"**\n"+"\n".join("- "+s for s in present))
            else: gaps.append(title)
        artifacts=[*r.get("documentation",[]),r.get("demo"),r.get("release"),r.get("repository")]
        content += ["**Evidence**\n"+"\n".join("- ["+a["label"]+"]("+a["url"]+")" for a in artifacts if a)] if any(artifacts) else []
        if gaps: content.append("**Not documented in this submission**\n"+", ".join(gaps)+". Omit these from the post or supply verified details during review.")
    r=max(records,key=lambda r:(bool(r.get("demo")),bool(r.get("decisions")),r["publishedAt"]))
    if r.get("demo"):
        action="Use the verified demo as the proof. Point readers to the exact action that illustrates the decision; add a timestamp only after watching it."
    elif r.get("reflection",{}).get("designChange") or r.get("reflection",{}).get("hurdle"):
        action="Consider a before-and-after image using non-personal sample data. Caption the problem and the specific change that resolved or narrowed it."
    elif r.get("outcomes"):
        action="Make the strongest sourced outcome easy to inspect. Include the baseline, unit, period and measurement method if recorded. Keep any unknowns explicit."
    elif r.get("decisions"):
        action="Show the alternatives and the deciding constraint in a small decision table. Link the supporting code or design note."
    else:
        action="Feature one inspectable piece of work from this submission. Explain which customer or operator problem it addresses in one sentence."
    content.extend(["## Visibility experiment", action,
        "Choose one audience who owns a similar problem. Ask one practitioner what would change their decision. If you share the post, record the date, relevant profile views, recruiter messages and screening conversations in your private notes."])
    return ("\n\n".join(content)+"\n").encode()


def api(path, method="GET", data=None, upload=False):
    host="uploads.github.com" if upload else "api.github.com"
    headers={"Authorization":"Bearer "+os.environ["GH_TOKEN"],"Accept":"application/vnd.github+json","User-Agent":"mindvault-builder-ledger"}
    if data is not None:
        headers["Content-Type"]="text/markdown; charset=utf-8" if upload else "application/json"
        if not upload: data=json.dumps(data).encode()
    req=Request("https://"+host+"/repos/"+REPO+"/releases"+path,data=data,headers=headers,method=method)
    with urlopen(req,timeout=45) as response: return json.load(response)


def pages(path):
    for index in range(1,10001):
        batch=api(path+"?per_page=100&page="+str(index))
        yield from batch
        if len(batch)<100: return
    raise RuntimeError("Unexpected pagination limit")


def sync(feed):
    if feed["schemaVersion"]!=1 or feed["project"]!="mindvault": raise ValueError("Wrong archive")
    if os.environ.get("GITHUB_REPOSITORY","").lower()!=REPO.lower(): raise ValueError("Wrong repository")
    release=next((r for r in pages("") if r["tag_name"]==TAG),None)
    if release is None:
        release=api("", "POST", {"tag_name":TAG,"name":TITLE,"body":BODY,"draft":True,"target_commitish":"main","make_latest":"false"})
    def check(r):
        if r["draft"] is not True or r["tag_name"]!=TAG: raise ValueError("Ledger is no longer an unpublished draft; stopping.")
    check(release)
    rp="/"+str(int(release["id"]))
    assets=list(pages(rp+"/assets"))
    weeks=defaultdict(list)
    for r in feed["submissions"]: weeks[r["week"]].append(r)
    count=0
    for week,records in sorted(weeks.items()):
        if not re.fullmatch(r"[0-9]{4}-W[0-9]{2}",week): raise ValueError("Invalid week")
        # Fingerprint source IDs and final commits, so replay does not replace reviewed work.
        refs=sorted((r["id"],r["sourceCommit"]) for r in records)
        digest=hashlib.sha256(json.dumps(refs).encode()).hexdigest()[:16]
        group=[a for a in assets if a["name"].startswith(week+"-edition-") and a["state"]=="uploaded"]
        if any(a["name"].endswith("-"+digest+".md") for a in group): continue
        name=f"{week}-edition-{len(group)+1:02d}-{digest}.md"
        check(api(rp))
        saved=api(rp+"/assets?name="+quote(name),"POST",markdown(week,records),upload=True)
        if saved.get("state")!="uploaded" or saved.get("name")!=name: raise RuntimeError("Asset upload not confirmed")
        count+=1
    print(f"Ledger is a draft. New weekly editions: {count}.")


if __name__=="__main__": sync(json.loads(Path(sys.argv[1]).read_text()))
