import sys, json, math, re
from collections import defaultdict

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

def parse(path):
    docs = []
    cur = None
    for line in open(path, encoding="utf-8"):
        line = line.rstrip("\n")
        if not line.startswith("{"):
            continue
        try:
            head, body = line.split("||", 1)
            head = json.loads(head)
            body = json.loads(body.rstrip("|")) if body.strip("|") else {}
        except Exception:
            continue
        t = head.get("type")
        if t == "DOCHEAD":
            cur = {"type": body.get("docType"), "uuid": body.get("uuid"), "recs": []}
            docs.append(cur)
            continue
        if cur is not None:
            cur["recs"].append((t, head.get("id"), body))
    return docs

def sym_pins(doc):
    pins = {}
    attrs = defaultdict(dict)
    for t, i, b in doc["recs"]:
        if t == "PIN":
            pins[i] = dict(b, id=i)
        elif t == "ATTR" and b.get("parentId"):
            attrs[b["parentId"]][b.get("key")] = b.get("value")
    out = []
    for i, p in pins.items():
        a = attrs.get(i, {})
        out.append({"part": p.get("partId"), "x": p["x"], "y": p["y"], "num": a.get("Pin Number"), "name": a.get("Pin Name")})
    return out

def tf(px, py, cx, cy, rot, mir):
    # EasyEDA: once dondurme, SONRA ayna (x ekseninde). 2026-12-18'de Q1 (rot 90 + ayna) ile dogrulandi.
    r = math.radians(rot or 0)
    x = px * math.cos(r) - py * math.sin(r)
    y = px * math.sin(r) + py * math.cos(r)
    if mir:
        x = -x
    return (round(cx + x, 3), round(cy + y, 3))

class UF:
    def __init__(s): s.p = {}
    def f(s, a):
        s.p.setdefault(a, a)
        while s.p[a] != a:
            s.p[a] = s.p[s.p[a]]; a = s.p[a]
        return a
    def u(s, a, b): s.p[s.f(a)] = s.f(b)

def onseg(pt, a, b):
    (x, y), (x1, y1), (x2, y2) = pt, a, b
    if abs((x2-x1)*(y-y1) - (y2-y1)*(x-x1)) > 1e-6: return False
    return min(x1,x2)-1e-6 <= x <= max(x1,x2)+1e-6 and min(y1,y2)-1e-6 <= y <= max(y1,y2)+1e-6

def page_netlist(path, tag, uf, comps_all, netnames):
    docs = parse(path)
    syms = {d["uuid"]: sym_pins(d) for d in docs if d["type"] == "SYMBOL"}
    pages = [d for d in docs if d["type"] == "SCH_PAGE"]
    stats = {"pins": 0, "pins_conn": 0}
    for pg in pages:
        comps, cattr, wires, lines, wattr = {}, defaultdict(dict), set(), defaultdict(list), defaultdict(dict)
        for t, i, b in pg["recs"]:
            if t == "COMPONENT": comps[i] = b
            elif t == "WIRE": wires.add(i)
            elif t == "LINE" and b.get("lineGroup"): lines[b["lineGroup"]].append(((b["startX"], b["startY"]), (b["endX"], b["endY"])))
            elif t == "ATTR" and b.get("parentId"):
                cattr[b["parentId"]][b.get("key")] = b.get("value")
        segs = []
        for w in wires:
            for a, b in lines.get(w, []):
                ka, kb = (tag, a), (tag, b)
                uf.u(ka, kb)
                segs.append((a, b, w))
            if cattr[w].get("NET"):
                if lines.get(w):
                    netnames[(tag, lines[w][0][0])].add(cattr[w]["NET"])
        # endpoints touching segments (T junctions)
        eps = set()
        for a, b, w in segs: eps.add(a); eps.add(b)
        for p in eps:
            for a, b, w in segs:
                if p != a and p != b and onseg(p, a, b):
                    uf.u((tag, p), (tag, a))
        for cid, c in comps.items():
            at = cattr[cid]
            su = at.get("Symbol")
            des = at.get("Designator") or ""
            gnn = at.get("Global Net Name")
            if not gnn and not des and at.get("Name"): gnn = at.get("Name")  # net port (BI/IN/OUT)
            pins = [p for p in syms.get(su, []) if p["part"] == c.get("partId")]
            info = {"page": tag, "id": cid, "des": des, "name": at.get("Name"), "value": at.get("Value"),
                    "lcsc": at.get("Supplier Part"), "fp": at.get("Footprint"), "dev": at.get("Device"),
                    "part": c.get("partId"), "gnn": gnn, "pins": []}
            for p in pins:
                g = tf(p["x"], p["y"], c.get("x",0), c.get("y",0), c.get("rotation"), c.get("isMirror"))
                key = (tag, g)
                stats["pins"] += 1
                conn = g in eps or any(onseg(g, a, b) for a, b, w in segs)
                if conn:
                    stats["pins_conn"] += 1
                    for a, b, w in segs:
                        if onseg(g, a, b): uf.u(key, (tag, a))
                info["pins"].append((p["num"], p["name"], key, conn))
                if gnn:
                    netnames[key].add(gnn)
            comps_all.append(info)
    return stats

if __name__ == "__main__":
    uf = UF(); comps = []; netnames = defaultdict(set)
    for path, tag in zip(sys.argv[1::2], sys.argv[2::2]):
        print(tag, page_netlist(path, tag, uf, comps, netnames))
    # pin-pin touch
    allpins = [(c, p) for c in comps for p in c["pins"]]
    bykey = defaultdict(list)
    for c, p in allpins: bykey[p[2]].append((c, p))
    for k, lst in bykey.items():
        for c, p in lst: uf.u(p[2], k)
    # names per root
    rootnames = defaultdict(set)
    for k, ns in netnames.items(): rootnames[uf.f(k)] |= ns
    # global merge by name
    name2root = {}
    for r, ns in list(rootnames.items()):
        for n in ns:
            if n in name2root: uf.u(r, name2root[n])
            else: name2root[n] = r
    rootnames2 = defaultdict(set)
    for k, ns in netnames.items(): rootnames2[uf.f(k)] |= ns
    nets = defaultdict(list)
    for c, p in allpins:
        if c["gnn"] or not c["des"] or c["des"].startswith("$"):  # flags / frame
            continue
        r = uf.f(p[2])
        nets[r].append(f'{c["des"]}.{p[0]}' + (f'({p[1]})' if p[1] and p[1] != p[0] else "") + ("" if p[3] else "*"))
    mode = sys.argv[0]
    out = []
    for r, lst in nets.items():
        nm = "/".join(sorted(rootnames2.get(r, []))) or "<isimsiz>"
        out.append((nm, sorted(lst)))
    out.sort(key=lambda x: (x[0] == "<isimsiz>", x[0]))
    print("\n=== NETLER (* = pin uçunda tel yok/doğrudan pin temasıyla) ===")
    for nm, lst in out:
        print(f"{nm} [{len(lst)}]: " + ", ".join(lst))
    print("\n=== PARCALAR ===")
    for c in sorted(comps, key=lambda c: (c["page"], c["des"])):
        if c["gnn"] or not c["des"]: continue
        print(c["page"], c["des"], "|", c["name"], "|", c["value"], "|", c["lcsc"], "| pins", len(c["pins"]))
