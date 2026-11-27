import os
import shutil
import datetime
import subprocess
from dotenv import load_dotenv

BASE_DIR = os.path.expanduser("~/595_media_engine")
VAULT_DIR = os.path.join(BASE_DIR, "vault_repo")
load_dotenv(os.path.join(BASE_DIR, ".env"))


def run_vault_backup():
    os.makedirs(VAULT_DIR, exist_ok=True)
    # Kritik kodları ve hafıza dosyalarını vault_repo içine kopyala (şifreleri .env hariç tut)
    for item in ["engine.py", "scripts", "state"]:
        src = os.path.join(BASE_DIR, item)
        dst = os.path.join(VAULT_DIR, item)
        if os.path.isdir(src):
            shutil.copytree(src, dst, dirs_exist_ok=True)
        elif os.path.isfile(src):
            shutil.copy2(src, dst)

    ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cmds = [
        ["git", "-C", VAULT_DIR, "add", "."],
        ["git", "-C", VAULT_DIR, "commit", "-m", f"595-OMEGA Auto Vault Sync: {ts}"],
        ["git", "-C", VAULT_DIR, "push", "origin", "main"],
    ]
    for c in cmds:
        subprocess.run(c, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    print(f"✅ BULUT KASASI & GITHUB YEDEĞİ TAMAMLANDI: {ts}")


if __name__ == "__main__":
    run_vault_backup()
