import os, shutil, datetime

BASE = os.path.expanduser("~/595_media_engine")
TEMP = os.path.join(BASE, "temp")
BACKUP = os.path.join(BASE, "backups")
SCRIPTS = os.path.join(BASE, "scripts")
STATE = os.path.join(BASE, "state")

for f in os.listdir(TEMP):
    fp = os.path.join(TEMP, f)
    try:
        if os.path.isfile(fp): os.remove(fp)
    except Exception: pass

stamp = datetime.datetime.utcnow().strftime("%Y%m%d_%H%M")
dest = os.path.join(BACKUP, f"backup_{stamp}")
os.makedirs(dest, exist_ok=True)
shutil.copytree(SCRIPTS, os.path.join(dest, "scripts"), dirs_exist_ok=True)
shutil.copytree(STATE, os.path.join(dest, "state"), dirs_exist_ok=True)
print("NIGHTLY_BACKUP_OK:", dest)
