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

import json
base="1. TETANUS NO BP WIPE/"
print("---- users/groups files ----")
for fp,sz,mt in files:
    if re.search(r'(users|groups)\.(json|data)$|oxide/data/oxide', fp, re.I): print("  ", fp, sz, iso(mt))
for fp,sz,mt in files:
    if fp.endswith("oxide.users.data") or fp.endswith("oxide.groups.data") or fp.endswith("oxide.covalence.data"):
        try:
            d=json.loads(s.open(fp,"rb").read().decode("utf-8","replace"))
            if "users" in d or "groups" in d:
                for g,v in d.get("groups",{}).items():
                    perms=[p for p in v.get("perms",[]) if "armour" in p.lower()]
                    print("  group",g,perms)
                for uid,v in d.get("users",{}).items():
                    perms=[p for p in v.get("perms",[]) if "armour" in p.lower()]
                    if perms: print("  user",uid,v.get("username"),perms)
            else:
                for k,v in d.items():
                    txt=json.dumps(v)
                    if "serverarmour" in txt.lower(): print("  ",fp,k,red(txt)[:300])
        except Exception as e: print("ERR", fp, type(e).__name__)

print("---- PERMS (proto strings) ----")
for fp in [base+"oxide/data/oxide.users.data", base+"oxide/data/oxide.groups.data"]:
    raw=s.open(fp,"rb").read()
    parts=re.findall(rb'[\x20-\x7e\xc2-\xf4][\x20-\x7e\x80-\xbf]{3,}', raw)
    txt=[p.decode("utf-8","replace") for p in parts]
    print("==", fp)
    cur=None
    for t in txt:
        if re.fullmatch(r'7656119\d{10}', t) or t in ("default","admin","moderator","vip"): cur=t; print("  [%s]"%t)
        elif "armour" in t.lower() or "whitelist" in t.lower(): print("     ", cur, "->", t)
print("---- SA KICKS ALL TYPES since Dec 1 ----")
for fp,sz,mt in sorted(files):
    m=re.search(r'oxide_(\d{4}-\d\d-\d\d)\.txt$', fp)
    if not m or m.group(1) < "2026-12-01": continue
    txt=s.open(fp,"rb").read().decode("utf-8","replace").splitlines()
    for l in txt:
        if re.search(r'Server Armour\] .*(kicked|banned|not allowed)|was kicked|Kicking', l, re.I):
            print("  ", m.group(1), red(l.strip())[:220])
print("---- SOGGY later ----")
for fp,sz,mt in sorted(files):
    if "TetanusChatLog" in fp and fp[-14:-4] >= "2026-12-15":
        for l in s.open(fp,"rb").read().decode("utf-8","replace").splitlines():
            if "Soggy" in l: print("  ", red(l.strip())[:200]); break
    m=re.search(r'oxide_(\d{4}-\d\d-\d\d)\.txt$', fp)
    if m and m.group(1) >= "2026-12-15":
        for l in s.open(fp,"rb").read().decode("utf-8","replace").splitlines():
            if "Soggy" in l and "Welcomer" in l: print("  ", m.group(1), red(l.strip())[:200])
