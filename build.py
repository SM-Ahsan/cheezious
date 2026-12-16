#!/usr/bin/env python3
"""Builds the whole site into _site/ from data/menu.json. Standard library only."""
import json, os, re, shutil, datetime, html
from pathlib import Path

ROOT = Path(__file__).parent; OUT = ROOT / "_site"
DATA = json.loads((ROOT / "data/menu.json").read_text(encoding="utf-8"))
NAME = "SliceGuide"  # your site name
# Site address: config.json wins; otherwise worked out from the GitHub repository name.
cfg = json.loads((ROOT / "config.json").read_text()) if (ROOT / "config.json").exists() else {}
def site_url():
    if cfg.get("site_url"): return cfg["site_url"].rstrip("/") + "/"
    repo = os.environ.get("GITHUB_REPOSITORY")
    if repo:
        user, name = repo.split("/"); base = f"https://{user.lower()}.github.io/"
        return base if name.lower() == f"{user.lower()}.github.io" else base + name + "/"
    return "https://example.github.io/"
URL = site_url()
ITEMS, BR = DATA["items"], DATA["branches"]
CHK = datetime.date.fromisoformat(DATA["checked"]); WHEN = f"{CHK.day} {CHK:%B %Y}"; YEAR = CHK.year
UAN = DATA["uan"]; TEL = "tel:" + UAN.replace("-", "")
e = html.escape
rs = lambda n: f"Rs {n:,}"
slug = lambda s: re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")
item = {i["name"]: i for i in ITEMS}
price = lambda n, size: rs(item[n]["prices"][size])
cheapest = lambda cat: min(min(i["prices"].values()) for i in ITEMS if i["cat"] == cat)
CITIES = list(dict.fromkeys(b["city"] for b in BR))
count = {c: sum(b["city"] == c for b in BR) for c in CITIES}
BIG = [c for c in CITIES if count[c] >= 3]

# ---------- original artwork ----------
def pizza(seed=0, big=False):
    import math, random
    r = random.Random(seed); s = ['<svg viewBox="0 0 200 200" aria-hidden="true"><circle cx="100" cy="100" r="94" fill="#d9903c"/><circle cx="100" cy="100" r="80" fill="#c73a22"/><circle cx="100" cy="100" r="76" fill="#f6c64e"/>']
    for k in range(30 if big else 22):
        a, d = r.random() * 6.283, 66 * math.sqrt(r.random()); x, y = 100 + d * math.cos(a), 100 + d * math.sin(a)
        kind = r.randrange(4)
        if kind == 0: s.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="10" fill="#a8301c"/>')
        elif kind == 1: s.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="5" fill="none" stroke="#2b2118" stroke-width="3"/>')
        elif kind == 2: s.append(f'<path d="M{x:.0f} {y:.0f}q9-8 17 1" fill="none" stroke="#3d8b37" stroke-width="5" stroke-linecap="round"/>')
        else: s.append(f'<rect x="{x:.0f}" y="{y:.0f}" width="12" height="10" rx="4" fill="#b9651f"/>')
    s.append('<g stroke="#b97b2e" stroke-width="1.5" opacity=".6"><path d="M100 6v188M6 100h188M34 34l132 132M166 34 34 166"/></g></svg>')
    return "".join(s)
def svg(body): return f'<svg viewBox="0 0 100 100" aria-hidden="true">{body}</svg>'
BURGER = svg('<path d="M14 44C14 8 86 8 86 44Z" fill="#e59b3f"/><path d="M12 50q10 9 19 0t19 0 19 0 19 0" stroke="#5fae45" stroke-width="7" fill="none"/><rect x="14" y="55" width="72" height="14" rx="7" fill="#8a3f1c"/><path d="M14 73h72v5q0 10-12 10H26q-12 0-12-10Z" fill="#e59b3f"/><g fill="#fff1c9"><circle cx="36" cy="28" r="2"/><circle cx="52" cy="22" r="2"/><circle cx="66" cy="30" r="2"/></g>')
FRIES = svg('<g stroke="#f8c443" stroke-width="7" stroke-linecap="round"><path d="M32 52 26 14M43 50V8M55 50l5-40M66 52l10-34"/></g><path d="M22 40q28 16 56 0l-7 52H29Z" fill="#d23a24"/>')
WING = svg('<path d="M24 76c-9-9 6-16 14-24C32 32 47 14 66 17s25 26 12 39-24 4-32 12-13 17-22 8Z" fill="#c96a24"/><circle cx="20" cy="80" r="8" fill="#f7ead3"/><path d="M52 30q14-6 22 8" stroke="#f0a04b" stroke-width="6" fill="none" stroke-linecap="round"/>')
PASTA = svg('<g fill="none" stroke="#f8d77a" stroke-width="6"><path d="M20 52q12-30 28-4t32-6M24 46q20-32 34 2t20 8"/></g><path d="M10 54h80q-4 34-40 34T10 54Z" fill="#f4eee6"/>')
DRINK = svg('<path d="M28 26h44l-7 66H35Z" fill="#d23a24"/><rect x="24" y="19" width="52" height="9" rx="4" fill="#f4eee6"/><path d="M54 19 64 4" stroke="#f4b321" stroke-width="5"/>')
def art(i):
    n, c = i["name"], i["cat"]
    if c == "pizza" or "Pizza Deal" in n: return pizza(n)
    if c in ("burgers", "deals") or i["group"] == "Sandwiches": return BURGER
    if i["group"] == "Pasta": return PASTA
    if i["group"] in ("Drinks", "Dips"): return DRINK
    if "Fries" in n: return FRIES
    return WING

# ---------- components ----------
def card(i, level=3):
    p = i["prices"]; tags = "".join(f'<span class="tag {t}">{"Veg" if t=="veg" else "Spicy"}</span>' for t in i["tags"])
    save = i.get("separate", 0) - p.get("Deal", 0)
    if i["cat"] == "deals" and save > 0: tags += f'<span class="tag save">Save {rs(save)}</span>'
    btn = "".join(f'<button type="button" data-add="{e(i["name"] + ("" if k in ("Price","Deal") else " (" + k + ")"))}" data-price="{v}"><span>{k}</span><b>{rs(v)}</b></button>' for k, v in p.items())
    serves = f' data-serves="{i["serves"]}"' if "serves" in i else ""
    return (f'<article class="card" id="{slug(i["name"])}" data-s="{e((i["name"]+" "+i["desc"]+" "+i["group"]).lower())}" data-tags="{" ".join(i["tags"])}" data-min="{min(p.values())}"{serves}>'
            f'<div class="art">{art(i)}</div><div class="body"><h{level}>{e(i["name"])}{tags}</h{level}><p>{e(i["desc"])}</p><div class="prices">{btn}</div></div></article>')
def sections(cats):
    out = []
    for g in dict.fromkeys(i["group"] for i in ITEMS if i["cat"] in cats):
        out.append(f'<section data-section id="{slug(g)}"><h2>Cheezious {e(g)}</h2><div class="grid">' + "".join(card(i) for i in ITEMS if i["group"] == g and i["cat"] in cats) + "</div></section>")
    return "".join(out)
SEARCH = ('<div class="tools" role="search"><input id="q" type="search" placeholder="Search tikka, crown crust, wings…" aria-label="Search the menu">'
  + "".join(f'<button type="button" class="chip" data-f="{f}" aria-pressed="{str(f=="all").lower()}">{t}</button>' for f, t in [("all","All"),("budget","Rs 700 or less"),("spicy","Spicy"),("veg","Vegetarian")])
  + '</div><p id="none" hidden>Nothing matches. Try another word.</p>')
def table(head, rows):
    return '<div class="scroll"><table><thead><tr>' + "".join(f"<th>{h}</th>" for h in head) + "</tr></thead><tbody>" + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows) + "</tbody></table></div>"
def t12(t):
    h, m = map(int, t.split(":")); return f"{h%12 or 12}:{m:02d} {'AM' if h%24<12 else 'PM'}"
def hours(b):
    if b["open"] == "00:00" and b["close"] == "24:00": return "Open 24 hours"
    s = f"{t12(b['open'])} – {t12(b['close'])}"
    if b.get("fri"): s += f"<br><small>Friday from {t12(b['fri'])}</small>"
    if b.get("special"): s += "<br><small>Fri, Sat until midnight</small>"
    return s
def branch_table(rows):
    out = []
    for b in rows:
        h = e(json.dumps({k: b[k] for k in ("open","close","fri","special") if k in b}))
        q = f"https://www.google.com/maps/search/?api=1&query=Cheezious+{b['name']}+{b['city']}".replace(" ", "+")
        out.append([f'<b>{e(b["name"])}</b><br><small>{e(b["area"])}</small><br><a href="{e(q)}" rel="noopener" target="_blank">Directions</a>', hours(b), f'<span data-hours="{h}"></span>', "Dine-in, takeaway, delivery" if b["dine"] else "Takeaway, delivery"])
    return table(["Branch","Timings","Right now","Services"], out)

# ---------- page shell ----------
NAV = [("","Menu"),("cheezious-deals/","Deals"),("cheezious-pizza-prices/","Pizza prices"),("cheezious-burgers/","Burgers"),("cheezious-starters/","Starters"),("cheezious-sandwiches-pasta/","Sandwiches & Pasta"),("cheezious-sides-drinks/","Sides"),("cheezious-branches/","Branches"),("cheezious-contact-number/","Order & contact")]
pages = []
def ld(o): return '<script type="application/ld+json">' + json.dumps(o, ensure_ascii=False).replace("<", "\\u003c") + "</script>"
def page(path, title, desc, h1, answer, body, faqs=(), crumb=None, hero=False, items=()):
    depth = path.count("/"); R = "../" * depth or "./"; url = URL + path
    crumbs = [("Home", URL)] + ([(crumb or h1, url)] if path else [])
    graph = [{"@type":"WebSite","@id":URL+"#site","url":URL,"name":NAME,"description":"Independent guide to the Cheezious menu, prices and deals in Pakistan","inLanguage":"en-PK"},
             {"@type":"WebPage","@id":url,"url":url,"name":title,"description":desc,"dateModified":DATA["checked"],"isPartOf":{"@id":URL+"#site"},"about":{"@type":"Restaurant","name":"Cheezious","url":"https://cheezious.com/"}},
             {"@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":n+1,"name":a,"item":b} for n,(a,b) in enumerate(crumbs)]}]
    if faqs: graph.append({"@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in faqs]})
    if items: graph.append({"@type":"ItemList","name":h1,"itemListElement":[{"@type":"ListItem","position":n+1,"name":i["name"],"url":url+"#"+slug(i["name"])} for n,i in enumerate(items)]})
    nav = "".join(f'<a href="{R}{p}"' + (' aria-current="page"' if p == path else "") + f">{t}</a>" for p,t in NAV)
    faq = ("<h2>Frequently asked questions</h2>" + "".join(f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q,a in faqs)) if faqs else ""
    ans = f'<div class="answer"><p><b>Quick answer:</b> {answer}</p><p class="note">{"Hours" if "Timings" in title else "Prices in PKR, before tax at most branches. Data"} last checked {WHEN}.</p></div>'
    if hero:
        top = (f'<div class="hero"><div class="wrap"><div><h1>{h1}</h1><p>Every pizza size, deal and burger on one fast page. Search it, plan your order, then buy from Cheezious directly.</p>'
               f'<p><a class="btn primary" href="#somewhat-local">Browse menu</a> <a class="btn" href="{R}cheezious-deals/">Find a deal</a></p>'
               f'<div class="stats"><div><b>{len(ITEMS)}</b><span>menu items</span></div><div><b>{rs(cheapest("deals"))}</b><span>deals from</span></div><div><b>{len(BR)}</b><span>branches</span></div></div></div>{pizza(7,True)}</div></div><main class="wrap">')
    else:
        top = f'<main class="wrap"><p class="crumbs"><a href="{R}">Home</a> › {e(crumb or h1)}</p><h1>{h1}</h1>'
    doc = f'''<!doctype html>
<html lang="en-PK"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}"><link rel="canonical" href="{url}">
<meta name="robots" content="index,follow,max-snippet:-1,max-image-preview:large"><meta name="theme-color" content="#1b1210">
<meta property="og:type" content="website"><meta property="og:site_name" content="{NAME}"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{url}"><meta property="og:image" content="{URL}assets/og.png"><meta name="twitter:card" content="summary_large_image">
{"".join(f'<meta name="google-site-verification" content="{e(cfg["google_verification"])}">' for _ in [0] if cfg.get("google_verification"))}
<link rel="icon" href="{R}assets/icon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;700&family=Fraunces:wght@700&display=swap">
<link rel="stylesheet" href="{R}assets/style.css">{ld({"@context":"https://schema.org","@graph":graph})}</head><body>
<header><div class="wrap"><div class="bar"><a class="logo" href="{R}"><img src="{R}assets/icon.svg" width="30" height="30" alt="">{NAME}</a><button id="theme" type="button" aria-label="Switch light or dark">◐</button><a class="btn primary" href="https://cheezious.com/" rel="noopener">Order<span class="long">&nbsp;on cheezious.com</span></a></div><nav aria-label="Main">{nav}</nav></div></header>
{top}{ans}{body}{faq}</main>
<footer><div class="wrap"><p><a href="{R}about/">About</a><a href="{R}privacy/">Privacy</a>{"".join(f'<a href="{R}cheezious-{slug(c)}/">Cheezious {c}</a>' for c in BIG)}</p>
<p><b>{NAME} is an independent guide. It is not Cheezious and is not affiliated with or endorsed by Cheezious.</b> Names belong to their owner. Prices, deals and timings can change, so confirm with Cheezious before you pay. We take no orders or payments.</p></div></footer>
<button id="fab" class="btn primary" type="button">Plan my order</button>
<dialog id="cart" aria-label="My order plan"><h3>My order plan</h3><div id="lines"></div><p><label>Tax estimate <select id="tax"><option value="0">none</option><option value="5">5%</option><option value="6">6%</option><option value="8">8%</option><option value="10">10%</option><option value="15">15%</option><option value="16">16%</option></select></label></p><p><b id="total"></b></p><p class="note">This is a planner, not an order. Copy your list, then order on cheezious.com or call {UAN}. Check the tax rate on your bill.</p><p><a class="btn primary" href="{TEL}">Call Cheezious</a> <button id="copy" type="button">Copy list</button> <button id="clear" type="button">Clear</button> <button id="close" type="button">Close</button></p></dialog>
<script src="{R}assets/app.js" defer></script></body></html>'''
    dest = OUT / path / "index.html"; dest.parent.mkdir(parents=True, exist_ok=True); dest.write_text(doc, encoding="utf-8")
    pages.append((path, title, desc))

shutil.rmtree(OUT, ignore_errors=True); shutil.copytree(ROOT / "assets", OUT / "assets")
(OUT/"assets/icon.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="16" fill="#1b1210"/><path d="M14 18q18-10 36 0L32 54Z" fill="#f4b321"/><path d="M14 18q18-10 36 0" stroke="#d9903c" stroke-width="7" fill="none" stroke-linecap="round"/><g fill="#c8321f"><circle cx="27" cy="25" r="4"/><circle cx="38" cy="29" r="4"/><circle cx="31" cy="39" r="4"/></g></svg>')

std = item["Chicken Tikka"]["prices"]
STD = ", ".join(f"{k.lower()} {rs(v)}" for k, v in std.items())
F_PIZZA = (f"What is the price of a Cheezious pizza?", f"Somewhat Local and Somewhat Sooper pizzas cost: {STD}.")
F_NUM = ("What is the Cheezious contact number?", f"The Cheezious UAN is {UAN}. You can also order at cheezious.com or in the Cheezious app.")
F_DEAL = ("What is the cheapest Cheezious deal?", f"The Small Pizza Deal at {price('Small Pizza Deal','Deal')}: one small pizza and one regular drink.")
F_URDU = ("Cheezious pizza ki price kya hai?", f"Aam flavours mein small {rs(std['Small'])}, regular {rs(std['Regular'])}, large {rs(std['Large'])} aur party {rs(std['Party'])} ka hai.")

page("", f"Cheezious Menu {YEAR} with Prices & Latest Deals in Pakistan",
  f"Cheezious menu with prices: pizza from {rs(std['Small'])}, deals from {rs(cheapest('deals'))}, burgers from {rs(cheapest('burgers'))}. Search, compare and plan your order. Checked {WHEN}.",
  f"Cheezious Menu <em>with Prices</em> {YEAR}",
  f"Cheezious pizzas cost {STD} for regular flavours. Deals start at {rs(cheapest('deals'))} and burgers at {rs(cheapest('burgers'))}. Order by calling {UAN} or on cheezious.com.",
  SEARCH + sections(["pizza","deals","starters","burgers","sandwiches-pasta","sides"]),
  [F_PIZZA, F_DEAL, ("What is the price of Crown Crust pizza?", f"Crown Crust is {price('Crown Crust','Regular')} regular, {price('Crown Crust','Large')} large and {price('Crown Crust','Party')} party."), F_NUM, F_URDU], hero=True, items=ITEMS)

deals = [i for i in ITEMS if i["cat"] == "deals"]
finder = ('<div class="tools"><label>People <select id="people">' + "".join(f"<option>{n}</option>" for n in range(1,5)) + '</select></label><input id="budget" type="number" inputmode="numeric" placeholder="Max budget in Rs" aria-label="Budget in rupees"></div><p id="found" aria-live="polite" class="note">Tell us your group size and budget.</p>')
page("cheezious-deals/", f"Cheezious Deals {YEAR}: Today's Pizza & Burger Deal Prices",
  f"All Cheezious deals with prices and savings. Pizza deals from {rs(cheapest('deals'))}, burger deals from {price('Somewhat Amazing 1','Deal')}. Find a deal for your budget.",
  "Cheezious Deals with Prices",
  f"There are {len(deals)} standing deals, from {rs(cheapest('deals'))} to {rs(max(d['prices']['Deal'] for d in deals))}. The biggest saving is on Somewhat Amazing 4 at {price('Somewhat Amazing 4','Deal')}.",
  finder + sections(["deals"]) + "<h2>Deal price vs buying separately</h2>" + table(["Deal","Includes","Deal price","Separately","You save"], [[d["name"], d["desc"], rs(d["prices"]["Deal"]), rs(d["separate"]), rs(d["separate"]-d["prices"]["Deal"])] for d in deals]) + '<p class="note">App-only and limited-time offers are not listed here. Check the Cheezious app for them.</p>',
  [F_DEAL, ("Which Cheezious deal is best for two people?", f"Somewhat Amazing 1 ({price('Somewhat Amazing 1','Deal')}) for burgers, or the Regular Pizza Deal ({price('Regular Pizza Deal','Deal')}) for pizza."), ("Which Cheezious deal suits a family?", f"The Large Pizza Deal ({price('Large Pizza Deal','Deal')}) or Somewhat Amazing 4 ({price('Somewhat Amazing 4','Deal')}).")], items=deals)

pz = [i for i in ITEMS if i["cat"] == "pizza"]
slices = {"Small":4,"Regular":6,"Large":8,"Party":12}
page("cheezious-pizza-prices/", f"Cheezious Pizza Prices {YEAR}: Small, Regular, Large & Party",
  f"Cheezious pizza price list for all {len(pz)} flavours, including Crown Crust, Stuff Crust, Malai Tikka and Behari Kabab, with price per slice.",
  "Cheezious Pizza Prices by Size",
  f"Regular flavours cost {STD}. Crown Crust starts at {price('Crown Crust','Regular')} and Stuff Crust at {price('Stuff Crust Pizza','Regular')}.",
  "<h2>Price per slice</h2>" + table(["Size","Slices","Price","Per slice"], [[k, slices[k], rs(v), rs(round(v/slices[k]))] for k,v in std.items()])
  + "<h2>All flavours</h2>" + table(["Pizza","Small","Regular","Large","Party"], [[f'<a href="#{slug(i["name"])}">{i["name"]}</a>'] + [rs(i["prices"][s]) if s in i["prices"] else "—" for s in slices] for i in pz]) + SEARCH + sections(["pizza"]),
  [F_PIZZA, ("What is the price of a Cheezious large pizza?", f"A large regular-flavour pizza is {rs(std['Large'])}. Crown Crust large is {price('Crown Crust','Large')} and Stuff Crust large is {price('Stuff Crust Pizza','Large')}."), ("How many slices are in a Cheezious pizza?", "Small has 4 slices, regular 6, large 8 and party 12."), F_URDU], items=pz)

for path, cat, title, h1, ans, faqs in [
 ("cheezious-burgers/","burgers",f"Cheezious Burger Prices {YEAR}: Bazinga, Reggy & Bazooka",
  "Cheezious Burger Prices", f"Reggy Burger is {price('Reggy Burger','Burger only')}, Bazinga Burger {price('Bazinga Burger','Burger only')} and Bazooka {price('Bazooka','Wrap only')}.",
  [("What is the Bazinga Burger price?", f"{price('Bazinga Burger','Burger only')} alone, or {price('Bazinga Burger','With fries & drink')} with fries and a drink.")]),
 ("cheezious-starters/","starters",f"Cheezious Starters Prices {YEAR}: Wings, Rolls & Cheezy Sticks",
  "Cheezious Starters Prices", f"Starters begin at {rs(cheapest('starters'))}. Behari Rolls and Arabic Rolls are {price('Behari Rolls','Price')} each plate.",
  [("What is the price of Cheezious wings?", f"Oven Baked Wings are {price('Oven Baked Wings','6 pcs')} for 6 and {price('Oven Baked Wings','12 pcs')} for 12.")]),
 ("cheezious-sandwiches-pasta/","sandwiches-pasta",f"Cheezious Pasta, Sandwich & Platter Prices {YEAR}",
  "Cheezious Sandwiches, Platters & Pasta", f"Sandwiches are {price('Euro Sandwich','Price')}, platters {price('Classic Roll Platter','Price')}, and pasta starts at {price('Crunchy Chicken Pasta','Price')}.",
  [("What is the Cheezious pasta price?", f"Fettuccine Alfredo is {price('Fettuccine Alfredo Pasta','Price')} and Crunchy Chicken Pasta {price('Crunchy Chicken Pasta','Price')}.")]),
 ("cheezious-sides-drinks/","sides",f"Cheezious Fries, Sides, Dips & Drink Prices {YEAR}",
  "Cheezious Sides, Dips & Drinks", f"Fries are {price('Fries','Regular')} regular and {price('Fries','Large')} large. Dips are {price('Ranch','Price')} and a regular drink is {price('Soft Drink','Regular')}.",
  [("What is the Cheezious fries price?", f"Regular fries are {price('Fries','Regular')} and large fries {price('Fries','Large')}.")])]:
    sel = [i for i in ITEMS if i["cat"] == cat]
    page(path, title, re.sub("<[^>]+>","",ans) + f" Checked {WHEN}.", h1, ans, SEARCH + sections([cat]), faqs, items=sel)

always = [b for b in BR if b["close"] == "24:00"]
F_24 = ("Which Cheezious branches are open 24 hours?", " and ".join(f"{b['name']}, {b['city']}" for b in always) + ".")
F_KHI = ("Is there a Cheezious in Karachi?", f"Not in the branch list we checked on {WHEN}.")
page("cheezious-branches/", f"Cheezious Branches & Timings {YEAR}: All {len(BR)} Locations",
  f"All {len(BR)} Cheezious branches in {len(CITIES)} cities with timings, directions and live open-now status.",
  "Cheezious Branches & Timings", f"There are {len(BR)} branches in {len(CITIES)} cities. Most open at 11 AM and close at 3 AM.",
  '<p class="note">"Right now" uses the listed hours in Pakistan time. Holidays and Ramadan hours can differ.</p>' + "".join(f'<h2 id="{slug(c)}">Cheezious {c} ({count[c]})</h2>' + (f'<p><a href="../cheezious-{slug(c)}/">Cheezious {c} page</a></p>' if c in BIG else "") + branch_table([b for b in BR if b["city"]==c]) for c in CITIES),
  [F_24, F_KHI, F_NUM])
for c in BIG:
    rows = [b for b in BR if b["city"] == c]; names = ", ".join(b["name"] for b in rows)
    late = [b for b in rows if b["close"] in ("04:00","05:00","24:00")]
    page(f"cheezious-{slug(c)}/", f"Cheezious {c}: {len(rows)} Branches, Timings & Menu Prices",
      f"Cheezious {c} branches with timings and directions, plus menu prices. Includes late-night branches.",
      f"Cheezious {c}", f"Cheezious has {len(rows)} branches in {c}. " + (f"Late-night options include {', '.join(b['name'] for b in late[:4])}." if late else "Call to confirm closing time."),
      branch_table(rows) + f'<h2>Popular prices</h2>' + table(["Item","From"], [[n, rs(min(item[n]["prices"].values()))] for n in ["Chicken Tikka","Crown Crust","Small Pizza Deal","Somewhat Amazing 1","Bazinga Burger"]]) + '<p><a class="btn primary" href="../">See the full menu</a></p>',
      [(f"Where is Cheezious in {c}?", f"Branches in {c}: {names}."), F_NUM], crumb=f"Cheezious {c}")

page("cheezious-contact-number/", "Cheezious Contact Number, UAN & Online Order",
  f"Cheezious contact number is {UAN}. How to order online, by app or by phone, and what to check before you pay.",
  "Cheezious Contact Number & How to Order", f'The Cheezious UAN is <a href="{TEL}">{UAN}</a>. You can also order at <a href="https://cheezious.com/">cheezious.com</a> or in the official app.',
  "<h2>Three ways to order</h2><ol><li><b>Online:</b> open cheezious.com, pick your area and check out.</li><li><b>App:</b> search for Cheezious in Google Play or the App Store.</li><li><b>Phone:</b> call the UAN above.</li></ol><p>Tax is added at checkout at most branches, and card payment is usually taxed at a lower rate than cash. " + f"{NAME} cannot take orders or handle complaints; please contact Cheezious.</p>",
  [F_NUM, ("Cheezious ka number kya hai?", f"Cheezious ka UAN number {UAN} hai.")])
page("about/", f"About {NAME}", f"Who we are and where our Cheezious prices come from.", f"About {NAME}", f"{NAME} is an independent price guide, not the Cheezious company.",
  f"<p>We list menu items, prices and branch hours so you can compare before ordering. The current data was compiled from public menu listings that reference the official Cheezious ordering menu, last checked {WHEN}. Descriptions and artwork are our own. Illustrations are not photos of the actual food. If a price differs, the official Cheezious price applies.</p>")
page("privacy/", f"Privacy Policy | {NAME}", f"How {NAME} handles your data.", "Privacy Policy", "We have no accounts, forms or payments.",
  "<p>Your order plan and theme choice stay in your own browser. Fonts load from Google Fonts and the site is hosted on GitHub Pages; both may log technical data such as your IP address. If analytics or ads are added later, this page must be updated first.</p>")

today = DATA["checked"]
(OUT/"sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(f"<url><loc>{URL}{p}</loc><lastmod>{today}</lastmod></url>" for p,_,_ in pages) + "</urlset>")
(OUT/"robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {URL}sitemap.xml\n")
(OUT/"llms.txt").write_text(f"# {NAME}\n\n> Independent (unofficial) guide to the Cheezious menu in Pakistan. Prices in PKR, last checked {WHEN}. Official source: https://cheezious.com/\n\n## Pages\n" + "".join(f"- [{t}]({URL}{p}): {d}\n" for p,t,d in pages) + "\n## Menu prices\n" + "".join(f"- {i['name']}: " + ", ".join(f"{k} {rs(v)}" for k,v in i["prices"].items()) + "\n" for i in ITEMS), encoding="utf-8")
(OUT/"404.html").write_text(f'<!doctype html><meta charset="utf-8"><meta name="robots" content="noindex"><title>Page not found</title><body style="font-family:sans-serif;text-align:center;padding:60px"><h1>Page not found</h1><p><a href="{URL}">Go to the Cheezious menu guide</a></p>')
(OUT/".nojekyll").write_text("")
if cfg.get("custom_domain"): (OUT/"CNAME").write_text(cfg["custom_domain"])
print(f"Built {len(pages)} pages for {URL}")
