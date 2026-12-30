#!/usr/bin/env python3
"""Static Solder Mask PCB SVGs for @Abin-ms. Metrics come from the GitHub API, else a verified snapshot."""
import json, os, urllib.request, xml.etree.ElementTree as ET
from pathlib import Path
from xml.sax.saxutils import escape as e

USER = "Abin-ms"
OUT = Path(__file__).resolve().parent.parent / "assets"
MONO = "'JetBrains Mono',Consolas,Menlo,monospace"
SANS = "'Segoe UI',-apple-system,Helvetica,Arial,sans-serif"
P = {
 "light": dict(bg="#F5F5F2", sf="#FFFFFF", ink="#16211B", sub="#3D4F45", line="#CBD6CF", br="#1C4F38", gold="#B87D14", g2="#1C6B4A"),
 "dark":  dict(bg="#0B1F17", sf="#102B20", ink="#F2F7F4", sub="#B6D4C5", line="#1E4A38", br="#E5B84B", gold="#E5B84B", g2="#34D399"),
}

def api(path):
    h = {"User-Agent": USER, "Accept": "application/vnd.github+json"}
    if os.getenv("GITHUB_TOKEN"): h["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    with urllib.request.urlopen(urllib.request.Request("https://api.github.com" + path, headers=h), timeout=15) as r:
        return json.load(r)

def metrics():
    try:
        u = api(f"/users/{USER}")
        repos, page = [], 1
        while True:
            batch = api(f"/users/{USER}/repos?per_page=100&page={page}")
            repos += batch; page += 1
            if len(batch) < 100: break
        files = api(f"/repos/{USER}/java-projects/contents")
        return [("PUBLIC REPOS", u["public_repos"]), ("STARS", sum(r["stargazers_count"] for r in repos)),
                ("FOLLOWERS", u["followers"]), ("JAVA FILES", sum(f["name"].endswith(".java") for f in files))]
    except Exception as ex:
        if os.getenv("CI"): raise
        print("GitHub API unreachable, using snapshot:", ex)
        return [("JAVA FILES", 16), ("OOP, SELF-RATED", "100%"), ("COLLECTIONS, SELF", "85%"), ("SQL, SELF-RATED", "75%")]

def t(x, y, s, fill, size=12, weight=400, font=SANS, anchor="start"):
    return f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" fill="{fill}">{e(str(s))}</text>'
def rect(x, y, w, h, fill, stroke="none", rx=3):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}"/>'
def via(x, y, p, r=4):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{p["gold"]}"/><circle cx="{x}" cy="{y}" r="{r*.45:.1f}" fill="{p["bg"]}"/>'
def trace(d, p):
    return f'<path d="{d}" fill="none" stroke="{p["gold"]}" stroke-opacity=".55" stroke-width="1.4"/>'
def svg(w, h, label, body):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{e(label)}">{body}</svg>'
def board(w, h, p, x=0):
    return rect(x+.75, .75, w-1.5, h-1.5, p["bg"], p["br"], 5) + "".join(via(x+a, b, p) for a in (13, w-13) for b in (13, h-13))

def hero(p, m):
    b = board(846, 300, p) + t(42, 30, "REV 1.0  //  PCB-846  ENIG GOLD", p["sub"], 10, 700, MONO)
    b += f'<path d="M42 42H804M42 220H804" stroke="{p["line"]}"/>'
    b += t(42, 100, "Abin M.S", p["ink"], 46, 800) + t(42, 128, "@Abin-ms", p["g2"], 14, 700, MONO)
    b += t(42, 156, "Java developer, computer science graduate, self-learner.", p["sub"], 14)
    b += rect(42, 176, 470, 26, p["sf"], p["line"]) + t(54, 193, "BUS: Java · OOP · Collections · Stream API · SQL", p["ink"], 11, 700, MONO)
    b += trace("M516 110H560L584 134H621", p) + trace("M747 134H778L796 116V70", p) + via(516,110,p) + via(796,70,p)
    for i in range(8):
        o = 9 + i*11
        for x,y,w,h in ((636+o-2,70,4,14),(636+o-2,180,4,14),(622,84+o-2,14,4),(732,84+o-2,14,4)):
            b += rect(x,y,w,h,p["gold"],rx=1)
    b += f'<path d="M644 84H732V180H636V92Z" fill="#10251C" stroke="{p["gold"]}" stroke-width="1.4"/><circle cx="647" cy="96" r="3" fill="#E5B84B"/>'
    for y,s,sz,c in ((119,"U1",13,"#E5B84B"),(137,"AMS-JVM",12,"#F2F7F4"),(153,"ABIN-MS",9,"#B6D4C5"),(169,"QFP-32 R1.0",8,"#B6D4C5")):
        b += t(684,y,s,c,sz,700,MONO,"middle")
    for x,n in ((546,"R01"),(770,"C02")):
        b += rect(x,180,8,12,p["gold"]) + rect(x+8,181,14,10,p["g2"]) + rect(x+22,180,8,12,p["gold"]) + t(x+15,207,n,p["sub"],9,700,MONO,"middle")
    for i,(label,val) in enumerate(m):
        x = 42 + i*194
        b += via(x+5,240,p,5.5) + t(x+17,244,f"PIN 0{i+1}  {label}",p["sub"],10,700,MONO) + t(x,272,val,p["g2"],22,700,MONO)
    return svg(846,300,"Abin M.S, Java developer",b)

def button(p, label):
    w = int(len(label)*6.8)+40
    b = rect(.75,.75,w-1.5,28.5,p["sf"],p["br"]) + "".join(rect(3,y,8,4,p["gold"]) for y in (5,13,21))
    return svg(w,30,label,b+t(22,19,label,p["ink"],11,700,MONO))

def divider(p, code, title):
    b = rect(.5,.5,845,39,p["bg"],p["line"]) + t(16,25,f"{code} // {title}",p["ink"],13,700,MONO)
    b += trace("M360 16H520L532 24H830",p) + trace("M372 24H514L526 16H818",p) + via(360,16,p,3) + via(830,24,p,3)
    return svg(846,40,title,b)

def card(p, n, name, kind, d1, d2, spec):
    b = rect(.5,.5,416,195,p["bg"],p["line"])
    for y in range(46,150,20): b += rect(2,y,12,6,p["gold"],rx=1) + rect(403,y,12,6,p["gold"],rx=1)
    b += rect(14,8,389,180,p["sf"],p["br"]) + "".join(via(x,y,p,3) for x in (24,393) for y in (18,178))
    b += f'<circle cx="38" cy="30" r="3.4" fill="{p["gold"]}"/>' + t(48,34,f"U{n}  {kind}",p["g2"],10,700,MONO)
    b += t(30,76,name,p["ink"],20,800) + t(30,106,d1,p["sub"],12.5) + t(30,126,d2,p["sub"],12.5)
    b += f'<path d="M26 147H391" stroke="{p["line"]}" stroke-dasharray="3 3"/>' + t(30,168,f"TP{n}  {spec}",p["sub"],10,700,MONO)
    return svg(417,196,name,b)

def bento(p):
    b = board(419,160,p)
    b += t(28,40,"Mochi",p["ink"],20,800) + t(28,62,"Desk companion, coding mode",p["sub"],12)
    b += t(28,100,"Learn, build, break, debug,",p["sub"],13) + t(28,118,"improve, repeat.",p["sub"],13)
    # pixel cat
    for r,row in enumerate(["X.....X","XX...XX","XXXXXXX","X.XXX.X","XXXXXXX","XXX.XXX",".XXXXX."]):
        for c,ch in enumerate(row):
            if ch=="X": b += rect(302+c*11,42+r*11,11,11,p["gold"],rx=0)
    for x,title,sub in ((427,"Hot brew","Coffee break"),(640,"Rainy compile","javac, waiting")):
        b += board(206,160,p,x) + t(x+103,120,title,p["ink"],15,800,SANS,"middle") + t(x+103,140,sub,p["sub"],11,400,SANS,"middle")
    b += rect(505,50,36,40,p["g2"]) + f'<path d="M541 58h8a10 10 0 010 20h-8M514 42v-14M530 42v-14" fill="none" stroke="{p["gold"]}" stroke-width="3"/>'
    b += f'<path d="M716 62a14 14 0 017-26a20 20 0 0138 4a12 12 0 01-2 22Z" fill="{p["g2"]}"/><path d="M722 72l-6 14M742 72l-6 14M762 72l-6 14" stroke="{p["gold"]}" stroke-width="3"/>'
    return svg(846,160,"Mochi the pixel cat, coffee break, rainy compile",b)

def runway(p):
    b = board(846,160,p) + t(423,54,"PATROL",p["g2"],13,700,MONO,"middle")
    b += t(423,88,"BUILDING JAVA PROJECTS · OOP · SQL · DSA · OPEN SOURCE",p["ink"],15,700,MONO,"middle")
    b += trace("M40 122H380L392 110H454L466 122H806",p) + "".join(via(x,122,p) for x in (40,200,646,806))
    return svg(846,160,"Building Java projects",b)

def dock(p):
    b = board(846,160,p) + t(36,40,"Core stack and daily toolchain",p["ink"],18,800)
    for i,s in enumerate(["Java","OOP","Collections","Stream API","SQL","DSA"]):
        x = 36+i*130; b += rect(x,60,118,34,p["sf"],p["br"]) + t(x+59,82,s,p["ink"],12,700,MONO,"middle")
    b += t(36,130,"Next on the bench: JDBC, Spring, Spring Boot, REST APIs",p["sub"],13)
    return svg(846,160,"Java stack and what comes next",b)

CARDS = [
 ("check-the-imposter","check-the-imposter","REPOSITORY","Compare followers and following from your","own Instagram data export. Ad-free.","open source"),
 ("java-projects","java-projects","REPOSITORY","Java practice programs and LeetCode work,","with a project learning roadmap.","Java"),
 ("library","Library management","JAVA PROGRAM","librarymgmtstm.java","Part of java-projects.","Java"),
 ("atm","ATM simulator","JAVA PROGRAM","atmsimu.java","Part of java-projects.","Java"),
 ("password","Password strength checker","JAVA PROGRAM","passwordstrengthchecker.java","Part of java-projects.","Java"),
 ("tictactoe","Tic-tac-toe","JAVA PROGRAM","tic_tac_toe.java","Part of java-projects.","Java"),
]

OUT.mkdir(exist_ok=True)
m = metrics()
for mode,p in P.items():
    files = {"hero":hero(p,m), "btn-github":button(p,"J1  @Abin-ms"), "btn-imposter":button(p,"J2  check-the-imposter"),
             "btn-java":button(p,"J3  java-projects"), "sec-work":divider(p,"BUS 01","IC MODULES"),
             "sec-stack":divider(p,"BUS 02","TOOLCHAIN"), "bento":bento(p), "runway":runway(p), "dock":dock(p)}
    for n,(cid,*c) in enumerate(CARDS,1): files["card-"+cid] = card(p,n,*c)
    for name,s in files.items():
        ET.fromstring(s); (OUT/f"{name}-{mode}.svg").write_text(s,encoding="utf-8")

def pic(name, alt, width="100%"):
    return f'<picture><source media="(prefers-color-scheme: dark)" srcset="assets/{name}-dark.svg"><img src="assets/{name}-light.svg" width="{width}" alt="{alt}"></picture>'
base = f"https://github.com/{USER}"
link = lambda u, x: f'<a href="{u}">{x}</a>'
jp = base + "/java-projects"
urls = [base+"/check-the-imposter", jp] + [f"{jp}/blob/HEAD/{c[3]}" for c in CARDS[2:]]
cards = [link(u, pic("card-"+c[0], c[1], "49%")) for u,c in zip(urls,CARDS)]
readme = ['<div align="center">', "", pic("hero","Abin M.S, Java developer"), "",
  " ".join([link(base,pic("btn-github","@Abin-ms","")), link(urls[0],pic("btn-imposter","check-the-imposter","")), link(jp,pic("btn-java","java-projects",""))]).replace(' width=""',""), "",
  pic("bento","Mochi the pixel cat, coffee break, rainy compile"), pic("runway","Building Java projects"), "",
  pic("sec-work","Projects"), ""] + [" ".join(cards[i:i+2])+"<br>" for i in (0,2,4)] + ["", pic("sec-stack","Toolchain"), "", pic("dock","Java, OOP, Collections, Stream API, SQL, DSA"), "", "</div>", ""]
