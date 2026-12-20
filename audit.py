import os, posixpath, stat, re, paramiko
host=os.environ["SFTP_HOST"].strip(); user=os.environ["SFTP_USER"].strip()
port=int(os.environ.get("SFTP_PORT","").strip() or 22)
t=paramiko.Transport((host,port)); t.banner_timeout=30
t.connect(username=user,password=os.environ["SFTP_PASSWORD"])
s=paramiko.SFTPClient.from_transport(t)
secrets=[v for v in (host,user,os.environ["SFTP_PASSWORD"]) if v]
def red(x):
    for v in secrets: x=x.replace(v,"***")
    x=re.sub(r'(?i)(password|secret|token|apikey|api_key|key)("\s*[:=]\s*"?|\s*[:=]\s*)([^\s",]+)', r'\1\2<redacted>', x)
    return x
print("ROOT:", s.listdir("."))
files=[]
def walk(p, depth=0):
    try: attrs=s.listdir_attr(p or ".")
    except Exception as e: print("ERR list", p, type(e).__name__); return
    for a in attrs:
        fp=posixpath.join(p,a.filename) if p else a.filename
        if stat.S_ISDIR(a.st_mode):
            top = fp.split("/")
            # skip heavy/irrelevant dirs
            if a.filename in ("Bundles","RustDedicated_Data","steamapps","Steam",".steam","MonoBleedingEdge","maps","demos","HarmonyMods") : continue
            if depth<6: walk(fp, depth+1)
        else:
            files.append((fp,a.st_size,a.st_mtime))
walk("")
print("FILES:", len(files))
import datetime
for fp,sz,mt in files:
    if re.search(r'(rust\.properties|rustdescription|server\.cfg|serverauto\.cfg|oxide/(config|lang)/|carbon/(config|lang)/)', fp, re.I):
        print("  ", fp, sz, datetime.datetime.utcfromtimestamp(mt).isoformat())
pat=re.compile(r'secure|\btpm\b|verified', re.I)
TEXT=(".log",".cfg",".json",".txt",".cs",".properties",".yml",".yaml",".ini",".xml",".lang",".md")
for fp,sz,mt in files:
    if not fp.lower().endswith(TEXT) or sz>8_000_000: continue
    if "/logs/" in fp and "2026-12-20" not in fp: continue
    if re.search(r'player\.|\.db|\.sav|\.map', fp): continue
    try:
        with s.open(fp,"rb") as f: data=f.read()
    except Exception as e:
        print("ERR read", fp, type(e).__name__); continue
    txt=data.decode("utf-8","replace")
    hits=[(i+1,l) for i,l in enumerate(txt.splitlines()) if pat.search(l)]
    if hits:
        print("=== HIT", fp, len(hits))
        for n,l in hits[:40]: print("   %d: %s"%(n, red(l.strip())[:400]))

print("---- DETAIL ----")
base="1. TETANUS NO BP WIPE/"
for fp in ["rust.properties","rustdescription.cfg","server/my_server_identity/cfg/server.cfg","oxide/config/Welcomer.json","oxide/lang/en/Welcomer.json","oxide/config/ServerInfo.json","oxide/config/ServerChat.json","oxide/config/PlaytimeTracker.json"]:
    try:
        with s.open(base+fp,"rb") as f: txt=f.read().decode("utf-8","replace")
    except Exception as e:
        print("ERR", fp, type(e).__name__); continue
    print("#####", fp)
    for l in txt.splitlines():
        if fp=="rust.properties" and l.startswith("rcon_password"): continue
        print("   "+red(l)[:1500])
print("---- TREE ----")
for fp,sz,mt in files:
    if not fp.lower().endswith((".cfg",".json")) or "/logs/" in fp:
        print("   ", fp, sz)

print("---- CHATCFG ----")
for fp in ["oxide/config/ServerChat.json","oxide/config/PlaytimeTracker.json"]:
    with s.open(base+fp,"rb") as f: print("#####",fp); print(red(f.read().decode("utf-8","replace"))[:3000])

print("---- SAYS today ----")
import collections
c=collections.Counter()
with s.open(base+"server/my_server_identity/command_history/commands_2026-12-20.log","rb") as f:
    for l in f.read().decode("utf-8","replace").splitlines():
        if re.search(r'\] (say|global\.say|chat\.say|chat\.broadcast) ', l):
            c[(l[1:20], re.sub(r'^.*?\] ','',l)[:300])]+=1
seen=set()
for (t,m),n in sorted(c.items()):
    if m in seen: continue
    seen.add(m); print(n, m)
