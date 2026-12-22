import os, json, posixpath, datetime, paramiko
host=os.environ["SFTP_HOST"].strip(); user=os.environ["SFTP_USER"].strip()
port=int(os.environ.get("SFTP_PORT","").strip() or 22)
t=paramiko.Transport((host,port)); t.banner_timeout=30
t.connect(username=user,password=os.environ["SFTP_PASSWORD"])
s=paramiko.SFTPClient.from_transport(t)
base="1. TETANUS NO BP WIPE/"
d=json.loads(s.open(base+"oxide/config/ServerArmour.json","rb").read().decode("utf-8"))
print("Max Ping Allowed:", d["Auto Kick"]["Ping"]["Max Ping Allowed"])
for f in s.listdir_attr(base+"oxide/plugins"):
    if "armour" in f.filename.lower():
        print("plugin:", f.filename, f.st_size, datetime.datetime.fromtimestamp(f.st_mtime, datetime.timezone.utc).isoformat())
try:
    ox=s.open(base+"oxide/oxide.config.json","rb").read().decode("utf-8","replace")
    cfg=json.loads(ox)
    print("oxide config keys:", list(cfg.keys()))
    for k,v in cfg.items():
        if isinstance(v, dict):
            for kk,vv in v.items():
                if "watch" in kk.lower(): print(k, kk, vv)
except Exception as e:
    print("oxide cfg err", type(e).__name__)
# latest oxide log reload lines
logs=s.listdir(base+"oxide/logs")
for f in sorted(x for x in logs if x.startswith("oxide_"))[-2:]:
    lines=s.open(base+"oxide/logs/"+f,"rb").read().decode("utf-8","replace").splitlines()
    print("==", f)
    for l in lines:
        if "Server Armour" in l and ("Loaded" in l or "Unloaded" in l or "initialized" in l or "Ping" in l):
            print("  ", l[:200])
s.close(); t.close()
