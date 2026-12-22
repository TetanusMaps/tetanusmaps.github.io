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
print("---- LANG ----")
try:
    print(s.open(base+"oxide/lang/en/ServerArmour.json","rb").read().decode("utf-8","replace"))
except Exception as e: print("ERR lang", type(e).__name__)
print("---- PLUGIN VPN / WHITELIST CODE ----")
src=s.open(base+"oxide/plugins/ServerArmour.cs","rb").read().decode("utf-8","replace").splitlines()
for n,l in enumerate(src):
    if re.search(r'whitelist\.badip|VPN|vpn|Proxy|proxy|IsAdmin|Ignore Admins|authLevel', l):
        print("%5d: %s"%(n+1, red(l.strip())[:220]))
print("---- KICK CONTEXT ----")
for day,times in (("2026-12-09",["09:1"]),("2026-12-10",["23:1"]),("2026-12-15",["20:3","20:4"]),("2026-12-11",["07:58"])):
    txt=s.open(base+"oxide/logs/oxide_"+day+".txt","rb").read().decode("utf-8","replace").splitlines()
    print("== oxide", day)
    for n,l in enumerate(txt):
        if any(l.strip().startswith(t) for t in times) or (day=="2026-12-11" and "whitelist.badip" in l):
            for m in range(max(0,n-4), min(len(txt), n+6)):
                if day=="2026-12-11" or re.search(r'Soggy|pose|GOA|JULIAN|kick|VPN|connect|joined|disconnect|whitelist|badip', txt[m], re.I):
                    print("   ", red(txt[m].strip())[:260])
            print("   --")
for day in ("2026-12-10","2026-12-15","2026-12-16"):
    try: txt=s.open(base+"server/my_server_identity/command_history/commands_"+day+".log","rb").read().decode("utf-8","replace").splitlines()
    except Exception as e: continue
    print("== commands", day)
    for l in txt:
        if re.search(r'Soggy|pose|GOA|kick|vpn|badip|whitelist', l, re.I): print("   ", red(l.strip())[:260])
for day in ("2026-12-10","2026-12-11","2026-12-15","2026-12-16","2026-12-17","2026-12-21"):
    try: txt=s.open(base+"oxide/logs/TetanusChatLog/tetanuschatlog_chat-"+day+".txt","rb").read().decode("utf-8","replace").splitlines()
    except Exception as e: continue
    for l in txt:
        if re.search(r'Soggy|pose \| GOA|vpn|kick', l, re.I): print("   chat", day, red(l.strip())[:260])
