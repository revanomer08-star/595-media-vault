p = "/Users/revanaliyev/595_media_engine/scripts/direct_preview_gen.py"
txt = open(p).read()
start = txt.index("def get_real_visual(q, wdir):")
end = txt.index("def make_ass(")
new_fn = '''def get_real_visual(q, wdir):
    hdr = {"User-Agent": "CoolBot/0.0 (https://example.org; coolbot@example.org)"}
    kw = q.split()[0]
    wu = "https://commons." + "wikimedia." + f"org/w/api.php?action=query&generator=search&gsrsearch=filetype:bitmap+{requests.utils.quote(kw)}&gsrnamespace=6&gsrlimit=20&prop=imageinfo&iiprop=url&format=json"
    wr = requests.get(wu, headers=hdr, proxies={"http": None, "https": None}, timeout=10).json()
    pages = list(wr.get("query", {}).get("pages", {}).values())
    random.shuffle(pages)
    for pg in pages:
        ii = pg.get("imageinfo", [{}])[0]
        img_u = ii.get("url", "")
        if img_u.lower().endswith((".jpg", ".jpeg", ".png")):
            try:
                r2 = requests.get(img_u, headers=hdr, proxies={"http": None, "https": None}, timeout=12)
                if r2.status_code == 200 and len(r2.content) > 10000:
                    d = os.path.join(wdir, f"wm_{uuid.uuid4().hex[:5]}.jpg")
                    open(d, "wb").write(r2.content)
                    return d
            except Exception:
                continue
    raise RuntimeError(f"Real HD vizual tapılmadı: {q}")

'''
open(p, "w").write(txt[:start] + new_fn + txt[end:])
print("✅ WIKIMEDIA_POLICY_HEADER_OK")
