import os, json, hashlib, time, paramiko, datetime
host=os.environ["SFTP_HOST"].strip(); user=os.environ["SFTP_USER"].strip()
port=int(os.environ.get("SFTP_PORT","").strip() or 22)
t=paramiko.Transport((host,port)); t.banner_timeout=30
t.connect(username=user,password=os.environ["SFTP_PASSWORD"])
s=paramiko.SFTPClient.from_transport(t)
base="1. TETANUS NO BP WIPE/"
plugin=base+"oxide/plugins/ServerArmour.cs"
raw=s.open(plugin,"rb").read()
h1=hashlib.sha256(raw).hexdigest()
# Rewrite identical plugin bytes so Oxide's plugin watcher reloads Server Armour and reads the updated config.
with s.open(plugin,"wb") as f:
    f.write(raw)
raw2=s.open(plugin,"rb").read()
print("plugin unchanged:", h1==hashlib.sha256(raw2).hexdigest(), "bytes:", len(raw2))
time.sleep(45)
d=json.loads(s.open(base+"oxide/config/ServerArmour.json","rb").read().decode("utf-8"))
print("Max Ping Allowed:", d["Auto Kick"]["Ping"]["Max Ping Allowed"])
print("VPN Enabled:", d["Auto Kick"]["VPN"]["Enabled"])
for f in ["oxide_2026-12-22.txt","oxide_2026-12-21.txt"]:
    try:
        lines=s.open(base+"oxide/logs/"+f,"rb").read().decode("utf-8","replace").splitlines()
    except Exception as e:
        print(f, type(e).__name__); continue
    print("==", f)
    for l in lines:
        if ("Server Armour" in l or "ServerArmour" in l) and any(k in l for k in ("Loaded","Unloaded","initialized","connected","Connected","error","Error","failed")):
            print("  ", l[:220])
s.close(); t.close()
