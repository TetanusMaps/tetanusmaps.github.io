import os, json, paramiko
host=os.environ["SFTP_HOST"].strip(); user=os.environ["SFTP_USER"].strip()
port=int(os.environ.get("SFTP_PORT","").strip() or 22)
t=paramiko.Transport((host,port)); t.banner_timeout=30
t.connect(username=user,password=os.environ["SFTP_PASSWORD"])
s=paramiko.SFTPClient.from_transport(t)
base="1. TETANUS NO BP WIPE/"
path=base+"oxide/config/ServerArmour.json"
st=s.stat(path)
import datetime
print("config mtime UTC:", datetime.datetime.fromtimestamp(st.st_mtime, datetime.timezone.utc).isoformat())
d=json.loads(s.open(path,"rb").read().decode("utf-8"))
print("Max Ping Allowed:", d["Auto Kick"]["Ping"]["Max Ping Allowed"])
print("VPN Enabled:", d["Auto Kick"]["VPN"]["Enabled"])
for f in s.listdir(base+"oxide/config"):
    if "ServerArmour" in f: print("config file:", f)
# recent server armour log lines
import posixpath
logs=base+"oxide/logs"
try:
    names=s.listdir(logs)
    print("log dirs:", [n for n in names if "arm" in n.lower()])
except Exception as e:
    print("logs err", type(e).__name__)
for folder in [base+"oxide/logs", base+"server/my_server_identity/command_history"]:
    try:
        for f in sorted(s.listdir_attr(folder), key=lambda a:a.st_mtime)[-3:]:
            fp=posixpath.join(folder,f.filename)
            if f.st_size > 5_000_000: continue
            lines=s.open(fp,"rb").read().decode("utf-8","replace").splitlines()
            hits=[l for l in lines if "ServerArmour" in l or "Server Armour" in l]
            if hits:
                print("==", fp)
                for l in hits[-12:]:
                    print("  ", l[:220])
    except Exception as e:
        print("err", folder, type(e).__name__)
s.close(); t.close()
