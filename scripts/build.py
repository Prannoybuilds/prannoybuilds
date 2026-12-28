#!/usr/bin/env python3
"""Builds the animated SVG panels. Standard library only.

  python scripts/build.py            real data (needs GITHUB_TOKEN)
  python scripts/build.py --empty    no data yet (before the first sync)
  python scripts/build.py --sample   made-up data, for previewing the look only
"""
import datetime as dt, json, math, os, random, subprocess, sys, tempfile, urllib.request
from pathlib import Path
from xml.sax.saxutils import escape

USER = "Prannoybuilds"
OUT = Path(__file__).resolve().parent.parent / "assets"
MONO = "'JetBrains Mono',Consolas,monospace"
CY, BL, VI, PK, LI = "#38e1ff", "#4f8cff", "#9d7bff", "#ff6bd6", "#c6ff4a"
JG = "#39ff6a"  # days with Java programs

def text(x, y, s, size=14, fill="#eaf4ff", weight=400, mono=False, extra=""):
    fam = f' font-family="{MONO}"' if mono else ""
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{weight}"{fam} {extra}>{escape(str(s))}</text>'

def panel(name, w, h, body, css="", delay=0):
    """Shared frame: grid, drifting glow, orbiting border light, scan line, entrance."""
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" font-family="'Segoe UI',Helvetica,Arial,sans-serif">
<style>
.in{{animation:in .9s cubic-bezier(.2,.8,.2,1) {delay}s both}}@keyframes in{{from{{opacity:0;transform:translateY(14px)}}}}
.orb{{animation:orb 6s linear infinite}}@keyframes orb{{to{{stroke-dashoffset:-200}}}}
.p{{animation:p 3s ease-in-out infinite}}@keyframes p{{50%{{opacity:.25}}}}
.gl{{animation:gl 11s ease-in-out infinite alternate}}@keyframes gl{{to{{transform:translateX({w*0.55:.0f}px)}}}}
.scan{{animation:scan 7s linear infinite}}@keyframes scan{{from{{transform:translateY(-40px)}}to{{transform:translateY({h+40}px)}}}}
{css}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
<defs>
<linearGradient id="bg" x2="1" y2="1"><stop stop-color="#0b1426"/><stop offset=".6" stop-color="#060a15"/><stop offset="1" stop-color="#150e2e"/></linearGradient>
<linearGradient id="n" x1="0" x2="{w}" gradientUnits="userSpaceOnUse"><stop stop-color="{CY}"/><stop offset=".55" stop-color="{BL}"/><stop offset="1" stop-color="{VI}"/></linearGradient>
<radialGradient id="rg"><stop stop-color="{BL}" stop-opacity=".22"/><stop offset="1" stop-color="{BL}" stop-opacity="0"/></radialGradient>
<linearGradient id="sc" x2="0" y2="1"><stop stop-color="{CY}" stop-opacity="0"/><stop offset=".5" stop-color="{CY}" stop-opacity=".07"/><stop offset="1" stop-color="{CY}" stop-opacity="0"/></linearGradient>
<pattern id="g" width="28" height="28" patternUnits="userSpaceOnUse"><path d="M28 0H0V28" fill="none" stroke="{BL}" stroke-opacity=".09"/></pattern>
<clipPath id="c"><rect x="1" y="1" width="{w-2}" height="{h-2}" rx="14"/></clipPath>
</defs>
<g clip-path="url(#c)"><rect width="{w}" height="{h}" fill="url(#bg)"/><rect width="{w}" height="{h}" fill="url(#g)"/>
<ellipse class="gl" cx="{w*0.2:.0f}" cy="{h*0.3:.0f}" rx="{w*0.3:.0f}" ry="{max(h*0.8,90):.0f}" fill="url(#rg)"/>
<rect class="scan" width="{w}" height="40" fill="url(#sc)"/></g>
<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="14" fill="none" stroke="#22314f"/>
<rect class="orb" x="1" y="1" width="{w-2}" height="{h-2}" rx="14" fill="none" stroke="url(#n)" stroke-width="2" pathLength="200" stroke-dasharray="30 170"/>
<g class="in">{body}</g></svg>'''
    (OUT / f"{name}.svg").write_text(svg, encoding="utf-8")

def banner():
    b = ""
    layers = [(590, [90,150,210]), (665, [60,120,180,240]), (750, [90,150,210]), (835, [150])]
    rnd = random.Random(7)
    for (x1, a), (x2, c) in zip(layers, layers[1:]):
        for y1 in a:
            for y2 in c:
                b += f'<path d="M{x1} {y1}L{x2} {y2}" stroke="{BL}" stroke-opacity=".2"/>'
                if rnd.random() < .4:
                    b += f'<path class="orb" style="animation-duration:3s;animation-delay:-{rnd.random()*3:.1f}s" d="M{x1} {y1}L{x2} {y2}" pathLength="200" stroke-dasharray="14 186" stroke="{CY}" stroke-width="2"/>'
    for x, ys in layers:
        for y in ys:
            b += f'<circle cx="{x}" cy="{y}" r="11" fill="{CY}" opacity=".12"/><circle class="p" style="animation-delay:-{rnd.random()*3:.1f}s" cx="{x}" cy="{y}" r="4.5" fill="url(#n)"/>'
    b += f'<circle class="p" cx="54" cy="62" r="4" fill="{LI}"/>' + text(68,67,"PRANNOYBUILDS // ONLINE",12,CY,600,True,'letter-spacing="2"')
    b += text(48,144,"Prannoy Sen",58,"url(#n)",800)
    b += '<clipPath id="type"><rect class="type" x="48" y="160" width="480" height="36"/></clipPath>'
    b += f'<g clip-path="url(#type)">{text(50,187,"AI / ML  ·  Software Engineering  ·  Research",20,weight=600)}</g>'
    b += '<path class="line" d="M50 210H450" stroke="url(#n)" stroke-width="2"/>'
    b += text(50,242,"Computer Science Undergraduate · Manipal University Jaipur",15,"#93a9c9")
    b += text(50,270,"> building thoughtfully. learning continuously.",13,LI,400,True)
    css = (".type{transform-origin:48px 0;animation:type 2.4s steps(44) .5s both}@keyframes type{from{transform:scaleX(0)}}"
           ".line{stroke-dasharray:400;animation:draw 1.8s ease .4s both}@keyframes draw{from{stroke-dashoffset:400}}")
    panel("banner", 900, 300, b, css)

def about():
    b = text(30,38,"~/about",12,LI,700,True) + text(30,72,"Turning data and research into useful software.",22,"url(#n)",800)
    lines = ["I'm a CS undergraduate exploring AI, machine learning and software engineering.",
             "I like building end-to-end systems, from the model to the interface.",
             "Currently diving into Machine Learning and Deep Learning."]
    for i, l in enumerate(lines):
        b += f'<g class="row" style="animation-delay:{.4+i*.35:.2f}s">{text(30,108+i*24,l,14,"#b7c8e3")}</g>'
    b += f'<circle class="p" cx="35" cy="188" r="4" fill="{LI}"/>' + text(48,193,"Right now: full stack development, AI, and a daily GitHub journey",13,weight=600)
    panel("about", 900, 214, b, ".row{animation:row .8s ease both}@keyframes row{from{opacity:0;transform:translateX(-18px)}}", .15)

def repos_button():
    b = (f'<rect x="14" y="14" width="36" height="36" rx="9" fill="{VI}" fill-opacity=".16" stroke="{VI}"/>'
         + text(32,38,"</>",13,VI,800,True,'text-anchor="middle"') + text(62,29,"Explore",11,"#8fb4ff")
         + text(62,48,"All my repositories",13,weight=700) + f'<g class="ar">{text(266,39,"→",18,CY,700)}</g>')
    panel("btn-repos", 300, 64, b, ".ar{animation:ar 1.6s ease-in-out infinite}@keyframes ar{50%{transform:translateX(6px)}}", .3)

def head():
    panel("work", 900, 52, text(30,32,"~/featured-work",13,LI,700,True) + text(870,32,"things I've built",12,"#93a9c9",extra='text-anchor="end"'))

def card(name, title, l1, l2, tag, color, delay):
    b = text(26,42,title,22,"url(#n)",800) + text(26,72,l1,14,"#b7c8e3") + text(26,93,l2,14,"#b7c8e3")
    b += f'<circle class="p" cx="31" cy="124" r="5" fill="{color}"/>' + text(44,129,tag,11,"#8fb4ff",600,True,'letter-spacing="1"')
    b += text(416,129,"open →",12,color,700,True,'text-anchor="end"')
    panel(name, 440, 150, b, "", delay)

def stack():
    groups = [("LANGUAGES", CY, ["Python","C","C++","Java","JavaScript","PHP","Perl","SQL"]),
              ("ML + AI", VI, ["scikit-learn","XGBoost","Pandas","NumPy","OpenCV","RAG","CrewAI","FAISS","Ollama"]),
              ("WEB", BL, ["React","Next.js","Node.js","Express","FastAPI","Streamlit"]),
              ("DATA + TOOLS", PK, ["MySQL","PL/SQL","Git","GitHub","VS Code","Eclipse"])]
    b, y, i = text(30,36,"~/tools",13,LI,700,True) + text(870,36,"what I build with",12,"#93a9c9",extra='text-anchor="end"'), 58, 0
    for label, col, items in groups:
        b += text(30,y+21,label,11,col,700,True,'letter-spacing="1"')
        x = 156
        for it in items:
            w = round(len(it)*7.6+24)
            if x + w > 876: x, y = 156, y+42
            b += (f'<g class="chip" style="animation-delay:{.2+i*.05:.2f}s"><rect class="p" style="animation-delay:{i*.17:.2f}s" x="{x}" y="{y}" width="{w}" height="32" rx="8" fill="{col}" fill-opacity=".1" stroke="{col}" stroke-opacity=".8"/>'
                  + text(x+w/2,y+21,it,13,weight=500,extra='text-anchor="middle"') + "</g>")
            x += w+8; i += 1
        y += 46
    panel("stack", 900, y+8, b, ".chip{animation:chip .5s ease both}@keyframes chip{from{opacity:0;transform:translateY(12px)}}")

def shade(col, f):
    return "#" + "".join(f"{int(int(col[i:i+2],16)*f):02x}" for i in (1,3,5))

def mix(t):
    stops = [CY, BL, VI, PK]
    t = min(max(t,0),.999)*3; i = int(t); f = t-i
    return "#" + "".join(f"{int(int(stops[i][k:k+2],16)*(1-f)+int(stops[i+1][k:k+2],16)*f):02x}" for k in (1,3,5))

def city(d):
    days, weeks = d["days"], d["weeks"]
    top = max([c for *_,c in days] + [1])
    ox, oy, ax, ay, bx, by = 80, 190, 11.7, 5.2, -8.4, 5.4
    b = text(30,38,"~/year-in-code",13,LI,700,True)
    if d["synced"]:
        b += text(30,80,f'{d["total"]:,}',38,weight=800) + text(30,102,f'contributions in the last 12 months · {sum(c>0 for *_,c in days)} active days',12,"#93a9c9")
    else:
        b += text(30,80,"awaiting first sync",30,weight=800) + text(30,102,"run the GitHub Action once to load real data",12,"#93a9c9")
    p = lambda pts: " ".join(f"{px:.1f},{py:.1f}" for px,py in pts)
    for w, dow, c in sorted(days, key=lambda t: t[0]*ay + t[1]*by):
        x, y = ox+w*ax+dow*bx, oy+w*ay+dow*by
        h = 3 + (math.sqrt(c/top)*72 if c else 0)
        col = JG if d["java"].get((w,dow)) else mix(w/max(weeks-1,1)) if c else "#18243f"
        k = .86
        A=(x,y); B=(x+ax*k,y+ay*k); C=(x+ax*k+bx*k,y+ay*k+by*k); D=(x+bx*k,y+by*k)
        up = lambda q: (q[0], q[1]-h)
        g = (f'<polygon points="{p([D,C,up(C),up(D)])}" fill="{shade(col,.5)}"/><polygon points="{p([B,C,up(C),up(B)])}" fill="{shade(col,.72)}"/>'
             f'<polygon points="{p([up(A),up(B),up(C),up(D)])}" fill="{col}"/>')
        b += f'<g class="t" style="animation-delay:{.3+w*.035:.2f}s">{g}</g>' if c else g
    if d["synced"]:
        for i,(label,val) in enumerate(d["stats"]):
            x, y = 650+(i%2)*114, 26+(i//2)*62
            b += (f'<rect x="{x}" y="{y}" width="106" height="54" rx="9" fill="#0e1a33" stroke="#263a63"/>'
                  + text(x+12,y+19,label,10,"#93a9c9") + text(x+12,y+43,f"{val:,}",20,LI if i<2 else "#eaf4ff",800))
        if d["java_total"]:
            b += (f'<rect x="650" y="212" width="220" height="54" rx="9" fill="{JG}" fill-opacity=".12" stroke="{JG}"/>'
                  + text(662,231,"java programs",10,JG,700) + text(662,255,f'{d["java_total"]:,}',20,JG,800)
                  + f'<rect class="p" x="778" y="233" width="12" height="12" rx="3" fill="{JG}"/>' + text(796,243,"java day",11,"#b7c8e3"))
        if d["langs"]:
            b += text(30,336,"top languages",12,weight=700)
            off, total = 25, sum(v for _,v,_ in d["langs"])
            for i,(name,v,col) in enumerate(d["langs"]):
                pc = v/total*100
                b += f'<circle cx="74" cy="404" r="38" fill="none" stroke="{col}" stroke-width="13" pathLength="100" stroke-dasharray="{pc:.2f} {100-pc:.2f}" stroke-dashoffset="{off:.2f}"/>'
                off -= pc
                b += f'<circle cx="138" cy="{361+i*19}" r="4" fill="{col}"/>' + text(150,365+i*19,f"{name}  {pc:.1f}%",12,"#b7c8e3")
    b += text(870,502,"rebuilt daily by GitHub Actions",10,"#6f85ab",400,True,'text-anchor="end"')
    if d.get("sample"):
        b += text(450,502,"SAMPLE DATA · PREVIEW ONLY",13,PK,800,True,'text-anchor="middle"')
    panel("city", 900, 520, b, ".t{animation:t 1s cubic-bezier(.2,1.3,.4,1) both}@keyframes t{from{opacity:0;transform:translateY(-34px)}}")

def fish(d):
    days, step, x0, y0 = d["days"], 15.6, 36, 62
    pos = lambda w,dow: (x0+w*step, y0+dow*step)
    empty = sorted([(w,dw) for w,dw,c in days if c == 0], key=lambda t:(t[0], t[1] if t[0]%2==0 else -t[1]))
    pts = [(x0-24, y0+47)] + [(pos(*e)[0]+5.5, pos(*e)[1]+5.5) for e in empty] + [(x0+d["weeks"]*step+40, y0+47)]
    cum = [0]
    for a,c in zip(pts,pts[1:]): cum.append(cum[-1]+math.dist(a,c))
    T = 45
    b = text(30,36,"~/fish-tank",13,LI,700,True) + text(870,36,"feeding time · every commit stays",12,"#93a9c9",extra='text-anchor="end"')
    blues = ["#2f4a8a","#4f6fd0","#7d7bf0","#b08bff"]
    top = max([c for *_,c in days]+[1])
    for w,dw,c in days:
        if c:
            x,y = pos(w,dw)
            b += f'<rect x="{x:.1f}" y="{y:.1f}" width="11" height="11" rx="2.5" fill="{JG if d["java"].get((w,dw)) else blues[min(3,int(math.sqrt(c/top)*4))]}"/>'
    bursts = ""
    for i,(w,dw) in enumerate(empty):
        x,y = pos(w,dw); cx,cy = f"{x+5.5:.1f}", f"{y+5.5:.1f}"
        t = cum[i+1]/cum[-1]*T
        b += f'<circle class="food" style="animation-delay:{t:.2f}s" cx="{cx}" cy="{cy}" r="2.6" fill="#7fa4e8"/>'
        bursts += (f'<g transform="translate({cx} {cy})"><path class="pop" style="animation-delay:{t:.2f}s" '
                   f'd="M0 -5V-10M0 5V10M-5 0H-10M5 0H10M-4 -4L-7 -7M4 4L7 7M-4 4L-7 7M4 -4L7 -7" stroke="{LI if i%2 else CY}" stroke-width="1.6" stroke-linecap="round"/></g>')
    b += bursts
    path = "M" + "L".join(f"{x:.1f} {y:.1f}" for x,y in pts)
    move = lambda lag: f'<animateMotion dur="{T}s" begin="{lag}s" repeatCount="indefinite" calcMode="paced" rotate="auto" path="{path}"/>'
    # bubbles trailing behind the fish
    for lag,r in ((.25,3),(.45,2.2),(.65,1.6)):
        b += f'<circle cx="-40" cy="-40" r="{r}" fill="none" stroke="{CY}" stroke-opacity=".8">{move(lag)}</circle>'
    jaw = lambda d: (f'<animateTransform attributeName="transform" type="rotate" values="0;{d};0" dur=".32s" repeatCount="indefinite"/>')
    b += (f'<g>{move(0)}<g transform="scale(1.2)">'
          f'<g class="tail"><path d="M-10 0L-22 -10Q-17 0 -22 10Z" fill="{PK}"/></g>'
          f'<path d="M-6 -7Q0 -17 7 -8Z" fill="{PK}"/>'
          '<path d="M-6 -1L14 -1Q10 -10 0 -10Q-10 -9 -12 0Z" fill="#ffad4d"/>'
          '<g>' + jaw(-16) + '<path d="M-12 0Q-8 -9 1 -10Q11 -10 15 -1L1 0Z" fill="#ffad4d"/>'
          '<circle cx="5" cy="-4.5" r="2.7" fill="#fff"/><circle cx="5.9" cy="-4.5" r="1.4" fill="#060a15"/></g>'
          '<g>' + jaw(20) + '<path d="M-12 0Q-8 9 1 9Q11 8 14 2L1 0Z" fill="#f58a2e"/></g>'
          '</g></g>')
    for i in range(14):
        b += f'<circle class="bub" style="animation-delay:-{i*.7:.1f}s;animation-duration:{5+i%4}s" cx="{40+i*61}" cy="192" r="{2+i%3}" fill="none" stroke="{CY}" stroke-opacity=".5"/>'
    if d["synced"]:
        b += text(36,196,f"{len(days)-len(empty)} active days · {d['total']:,} contributions",11,"#93a9c9",400,True)
    if d.get("sample"):
        b += text(864,196,"SAMPLE DATA",11,PK,800,True,'text-anchor="end"')
    panel("fish", 900, 212, b, f".food{{animation:food {T}s linear infinite}}@keyframes food{{0%,92%{{opacity:0}}93%,100%{{opacity:1}}}}"
          f".pop{{opacity:0;animation:pop {T}s linear infinite}}@keyframes pop{{0%{{opacity:1;transform:scale(.4)}}1.4%{{opacity:0;transform:scale(1.5)}}100%{{opacity:0}}}}"
          ".tail{transform-origin:-10px 0;animation:tail .35s ease-in-out infinite alternate}@keyframes tail{from{transform:scaleY(.55)}}"
          ".bub{animation:bub 6s ease-in infinite}@keyframes bub{to{transform:translateY(-150px);opacity:0}}")

QUERY = """query($login:String!){user(login:$login){
 contributionsCollection{totalCommitContributions totalPullRequestContributions
  contributionCalendar{totalContributions weeks{contributionDays{date weekday contributionCount}}}}
 repositories(first:100,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC){totalCount nodes{stargazerCount
  languages(first:10){edges{size node{name color}}}}}}}"""

def java_history():
    """{date: Java files changed} and the number of Java files, from one extra repository.
    Its name and token come from Actions secrets; only dates and counts are ever written out."""
    repo, token = os.environ.get("EXTRA_REPO"), os.environ.get("EXTRA_TOKEN")
    if not (repo and token): return {}, 0
    with tempfile.TemporaryDirectory() as tmp:
        try:
            run = lambda *a: subprocess.run(a, check=True, capture_output=True, text=True).stdout
            run("git","clone","--quiet","--bare","--filter=blob:none",f"https://x-access-token:{token}@github.com/{repo}.git",tmp)
            log = run("git","-C",tmp,"log","--no-renames","--diff-filter=AM","--name-only","--date=short","--format=@%ad")
            tree = run("git","-C",tmp,"ls-tree","-r","--name-only","HEAD")
        except subprocess.CalledProcessError:
            sys.exit("could not read the extra repository: check the two secrets")  # never echo the URL
    days, date = {}, None
    for line in log.splitlines():
        if line.startswith("@"): date = line[1:]
        elif line.endswith(".java"): days.setdefault(date, set()).add(line)
    return {k: len(v) for k,v in days.items()}, sum(n.endswith(".java") for n in tree.splitlines())

def real():
    req = urllib.request.Request("https://api.github.com/graphql",
        json.dumps({"query":QUERY,"variables":{"login":USER}}).encode(),
        {"Authorization":f"bearer {os.environ['GITHUB_TOKEN']}","User-Agent":USER})
    res = json.load(urllib.request.urlopen(req, timeout=30))
    if res.get("errors"): sys.exit(str(res["errors"]))
    u = res["data"]["user"]; cc = u["contributionsCollection"]; cal = cc["contributionCalendar"]; repos = u["repositories"]
    by_date, java_total = java_history()
    days, java, extra = [], {}, 0
    for w,wk in enumerate(cal["weeks"]):
        for x in wk["contributionDays"]:
            c, n = x["contributionCount"], by_date.get(x["date"], 0)
            if n: java[(w, x["weekday"])] = n
            extra += max(n-c, 0)  # work the public calendar doesn't already include
            days.append((w, x["weekday"], max(c, n)))
    best = run = 0
    for *_,c in days:
        run = run+1 if c else 0; best = max(best,run)
    langs, colors = {}, {}
    for r in repos["nodes"]:
        for e in r["languages"]["edges"]:
            n = e["node"]["name"]
            if n == "Jupyter Notebook": continue  # saved cell outputs inflate the byte count
            langs[n] = langs.get(n,0)+e["size"]; colors[n] = e["node"]["color"] or VI
    ranked = sorted(langs.items(), key=lambda t:-t[1])
    top = [(n,v,colors[n]) for n,v in ranked[:5]]
    if ranked[5:]: top.append(("Other", sum(v for _,v in ranked[5:]), "#6f85ab"))
    return dict(synced=True, days=days, weeks=len(cal["weeks"]), total=cal["totalContributions"]+extra, java=java, java_total=java_total, langs=top,
        stats=[("commits",cc["totalCommitContributions"]),("pull requests",cc["totalPullRequestContributions"]),
               ("stars earned",sum(r["stargazerCount"] for r in repos["nodes"])),("best streak",best),
               ("public repos",repos["totalCount"]),("active days",sum(c>0 for *_,c in days))])

def fake(sample):
    end = dt.date.today(); start = end - dt.timedelta(days=364 + (end.weekday()+1)%7)
    rnd, days = random.Random(3), []
    for i in range((end-start).days+1):
        c = (int(rnd.expovariate(.2))+1 if rnd.random() < .45 else 0) if sample else 0
        days.append((i//7, i%7, c))
    d = dict(synced=sample, sample=sample, days=days, weeks=days[-1][0]+1, total=sum(c for *_,c in days), stats=[], langs=[],
             java={(w,dw):1 for w,dw,c in days if c and (w+dw)%3 == 0} if sample else {}, java_total=87 if sample else 0)
    if sample:
        d["stats"] = [("commits",420),("pull requests",18),("stars earned",21),("best streak",9),("public repos",14),("active days",sum(c>0 for *_,c in days))]
        d["langs"] = [("Python",55,"#3572A5"),("JavaScript",22,"#f1e05a"),("C++",13,"#f34b7d"),("HTML",10,"#e34c26")]
    return d

if __name__ == "__main__":
    data = fake(True) if "--sample" in sys.argv else fake(False) if "--empty" in sys.argv else real()
    OUT.mkdir(exist_ok=True)
    banner(); about(); repos_button(); head(); stack(); city(data); fish(data)
    card("card-forensix","FORENSIX","Evidence-grounded incident analysis","with five AI agents","MULTI-AGENT AI",CY,.1)
    card("card-cinetree","CINETREE","Movie regression and classification","with decision trees and XGBoost","TREES · XGBOOST",VI,.25)
    card("card-pdf","AI-PDF-Printer","Turns dark-theme PDFs into","printer-friendly documents","PYTHON · OPENCV",LI,.4)
    card("card-more","More builds","Experiments, coursework and","new things in progress","ALL REPOSITORIES",PK,.55)
    print("built", len(list(OUT.glob("*.svg"))), "panels")
