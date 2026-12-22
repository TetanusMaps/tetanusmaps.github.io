import os, posixpath, stat, re, datetime, paramiko
host=os.environ["SFTP_HOST"].strip(); user=os.environ["SFTP_USER"].strip()
port=int(os.environ.get("SFTP_PORT","").strip() or 22)
t=paramiko.Transport((host,port)); t.banner_timeout=30
t.connect(username=user,password=os.environ["SFTP_PASSWORD"])
s=paramiko.SFTPClient.from_transport(t)
secrets=[v for v in (host,user,os.environ["SFTP_PASSWORD"]) if v]
def red(x):
    for v in secrets: x=x.replace(v,"***")
    x=re.sub(r'(?i)(password|secret|token|apikey|api_key|server key|key|webhook url)("\s*[:=]\s*"?|\s*[:=]\s*)([^\s",]+)', r'\1\2<redacted>', x)
    return x
files=[]
def walk(p, depth=0):
    try: attrs=s.listdir_attr(p or ".")
    except Exception as e: print("ERR list", p, type(e).__name__); return
    for a in attrs:
        fp=posixpath.join(p,a.filename) if p else a.filename
        if stat.S_ISDIR(a.st_mode):
            if a.filename in ("Bundles","RustDedicated_Data","steamapps","Steam",".steam","MonoBleedingEdge","maps","demos","HarmonyMods"): continue
            if depth<6: walk(fp, depth+1)
        else: files.append((fp,a.st_size,a.st_mtime))
walk("")
print("FILES:", len(files))
def iso(mt): return datetime.datetime.utcfromtimestamp(mt).isoformat()
print("---- SA / LOG / PERM FILES ----")
for fp,sz,mt in files:
    if re.search(r'(serverarmour|oxide/logs|oxide/data/users|console\.log|command_history|/logs?/)', fp, re.I):
        print("  ", fp, sz, iso(mt))
base="1. TETANUS NO BP WIPE/"
for fp in ["oxide/config/ServerArmour.json","oxide/data/ServerArmour.json"]:
    try:
        a=s.stat(base+fp)
        with s.open(base+fp,"rb") as f: txt=f.read().decode("utf-8","replace")
        print("#####", fp, iso(a.st_mtime)); print(red(txt))
    except Exception as e: print("ERR", fp, type(e).__name__)
try:
    with s.open(base+"oxide/data/users.json","rb") as f: u=f.read().decode("utf-8","replace")
    import json
    d=json.loads(u)
    for grp in ("groups","permissions"):
        pass
    print("##### users.json groups with SA perms")
    for g,v in d.get("groups",{}).items():
        perms=[p for p in v.get("perms",[]) if "armour" in p.lower() or "whitelist" in p.lower()]
        if perms or g in ("admin","owner"): print("  group",g,perms)
    print("##### users with SA perms")
    for uid,v in d.get("users",{}).items():
        perms=[p for p in v.get("perms",[]) if "armour" in p.lower() or "whitelist" in p.lower()]
        if perms: print("  ",uid,v.get("username"),perms, "groups:", v.get("groups"))
except Exception as e: print("ERR users", type(e).__name__, e)
pat=re.compile(r'vpn|proxy|bad ?ip|serverarmour|server armour|\[SA\]|kicked|kick', re.I)
print("---- LOG HITS (since Dec 1) ----")
for fp,sz,mt in sorted(files):
    if not re.search(r'(\.log|\.txt)$', fp, re.I): continue
    if not re.search(r'(log|console|command_history)', fp, re.I): continue
    if mt < datetime.datetime(2026,12,1).timestamp(): continue
    if sz>60_000_000: print("SKIP big", fp, sz); continue
    try:
        with s.open(fp,"rb") as f: txt=f.read().decode("utf-8","replace")
    except Exception as e: print("ERR read", fp, type(e).__name__); continue
    hits=[l for l in txt.splitlines() if re.search(r'vpn|proxy|bad ?ip|serverarmour|\[SA\]', l, re.I)]
    print("==", fp, sz, iso(mt), "hits", len(hits))
    for l in hits[:400]: print("   ", red(l.strip())[:300])
