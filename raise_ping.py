import os, json, re, paramiko, datetime
host=os.environ["SFTP_HOST"].strip(); user=os.environ["SFTP_USER"].strip()
port=int(os.environ.get("SFTP_PORT","").strip() or 22)
t=paramiko.Transport((host,port)); t.banner_timeout=30
t.connect(username=user,password=os.environ["SFTP_PASSWORD"])
s=paramiko.SFTPClient.from_transport(t)
path="1. TETANUS NO BP WIPE/oxide/config/ServerArmour.json"
raw=s.open(path,"rb").read()
text=raw.decode("utf-8")
data=json.loads(text)
before=data["Auto Kick"]["Ping"]["Max Ping Allowed"]
vpn_before=data["Auto Kick"]["VPN"]["Enabled"]
print("BEFORE Max Ping Allowed:", before)
print("BEFORE VPN Enabled:", vpn_before)
pattern=re.compile(r'("Max Ping Allowed"\s*:\s*)(\d+)')
matches=pattern.findall(text)
print("matches:", len(matches))
if len(matches)!=1:
    raise SystemExit("unexpected number of Max Ping Allowed entries; no change")
if before != 250:
    print("value is not 250; leaving it unchanged")
else:
    stamp=datetime.datetime.utcnow().strftime("%Y%m%d-%H%M%S")
    backup=path+".bak-ping-"+stamp
    with s.open(backup,"wb") as f:
        f.write(raw)
    new=pattern.sub(lambda m: m.group(1)+"500", text, count=1)
    newdata=json.loads(new)
    # ensure only ping changed
    a=json.loads(text); b=json.loads(new)
    b["Auto Kick"]["Ping"]["Max Ping Allowed"]=a["Auto Kick"]["Ping"]["Max Ping Allowed"]
    if a!=b:
        raise SystemExit("other settings would change; aborting")
    with s.open(path,"wb") as f:
        f.write(new.encode("utf-8"))
    print("backup written:", backup)
check=json.loads(s.open(path,"rb").read().decode("utf-8"))
print("AFTER Max Ping Allowed:", check["Auto Kick"]["Ping"]["Max Ping Allowed"])
print("AFTER VPN Enabled:", check["Auto Kick"]["VPN"]["Enabled"])
print("AFTER Auto Kick Enabled:", check["Auto Kick"]["Enabled"])
s.close(); t.close()
