#!/usr/bin/env python3
"""マイル早わかり：収益化まわりを 6 ページに入れる・独自ドメインと AdSense を設定する道具

使い方:
  python3 tools/site.py apply                    # 題名・説明・広告の枠・お知らせ・フッターを入れ直す（何度実行しても同じ結果）
  python3 tools/site.py domain example.com       # 独自ドメインへの移行：CNAME・canonical・sitemap.xml・robots.txt
  python3 tools/site.py adsense ca-pub-0000000000000000   # AdSense の審査用コード（全ページの head）と ads.txt
  python3 tools/site.py contact contact@example.com      # お問い合わせのメール窓口を about.html に入れる

入れた所は <!-- site:名前 --> … <!-- /site:名前 --> で囲む。囲みの中は手で直さず、この道具を直して apply する。
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = "マイル早わかり"

# 本文のページ：題名・説明・広告の枠を置くまとまり
PAGES = {
    "index.html": {
        "title": "JALマイルの貯め方：マイル・FOP・LSP のしくみ",
        "desc": "JALマイレージバンクで貯まるマイル・FOP・LSP の違い、フライトと日常の支払いでの貯め方、JALカードの種類を図と表でまとめています。",
        "slots": [("earn", "jal-tour"), ("daily", "jal-card")],
    },
    "jal-use.html": {
        "title": "JALマイルの使い方：特典航空券と交換先",
        "desc": "JALマイルの特典航空券（国内線・国際線の必要マイル）、どこかにマイル・e JALポイントなどの使い道、予約・取消の決まりと有効期限をまとめています。",
        "slots": [("award", "jal-stay")],
    },
    "jal-calc.html": {
        "title": "JAL 上級会員（FLY ON・JGC）と 1 年分のマイル計算",
        "desc": "JAL の FLY ON ステイタスと JGC の条件・特典を一覧にし、乗る区間と支払いから 1 年分のマイル・FOP・LSP を計算できます。",
        "slots": [("calc", "jal-calc")],
    },
    "delta.html": {
        "title": "デルタ スカイマイルの貯め方：マイルと MQD のしくみ",
        "desc": "デルタ スカイマイルのマイルと MQD の違い、フライトでの貯め方、日本で作れるデルタ提携カードの年会費と還元率をまとめています。",
        "slots": [("cards", "delta-card")],
    },
    "delta-use.html": {
        "title": "デルタ スカイマイルの使い方：特典航空券と手続き",
        "desc": "デルタ スカイマイルの特典航空券とペイ with マイル、払い戻し・変更の手数料、事後登録などの手続きをまとめています。",
        "slots": [("use", "delta-stay")],
    },
    "delta-calc.html": {
        "title": "デルタ メダリオン（上級会員）と 1 年分のマイル計算",
        "desc": "デルタのメダリオン会員の条件と特典を一覧にし、乗る区間とカードの支払いから 1 年分のマイルと MQD を計算できます。",
        "slots": [("calc", "delta-calc")],
    },
}
# 運営の情報のページ（広告の枠は置かない）
INFO_PAGES = {
    "about.html": {
        "title": "このサイトについて・広告について",
        "desc": "マイル早わかりの運営者、情報の調べ方と更新の方針、広告とアフィリエイトの扱い、お問い合わせの方法です。",
    },
    "privacy.html": {
        "title": "プライバシーポリシー",
        "desc": "マイル早わかりで扱う情報（Cookie・広告配信・計算機の入力）と、免責事項・著作権についてです。",
    },
}
ALL_PAGES = {**PAGES, **INFO_PAGES}

CSS = """<style>
/* 広告の枠・お知らせ・フッター（tools/site.py が入れる）。値はトークンだけ */
.pr{margin:var(--space-xl) 0 0;padding:var(--space-lg);border:1px solid var(--stroke-strong);border-radius:var(--radius-md);background:var(--surface)}
.pr__label{display:flex;flex-wrap:wrap;align-items:center;gap:var(--space-sm);margin:0;font:400 14px/20px var(--font-sans);color:var(--ink)}
.pr__title{margin:var(--space-md) 0 var(--space-xs);font:600 16px/24px var(--font-sans);color:var(--ink)}
.pr__lead{margin:0 0 var(--space-md);font:400 14px/24px var(--font-sans);color:var(--ink)}
.pr__list{list-style:none;margin:0;padding:0;display:grid;gap:var(--space-md)}
.pr__item{display:flex;flex-wrap:wrap;align-items:center;gap:var(--space-xs) var(--space-md)}
.pr__btn{text-decoration:none}
.pr__who{font:400 12px/18px var(--font-sans);color:var(--ink-secondary)}
.pr__pixel{position:absolute;width:1px;height:1px;overflow:hidden}
.site-foot{display:grid;gap:var(--space-sm);margin:var(--space-xl) 0 0;padding-top:var(--space-lg);border-top:1px solid var(--stroke-subtle)}
.site-foot__links{display:flex;flex-wrap:wrap;gap:var(--space-sm) var(--space-lg);margin:0;padding:0;list-style:none;font:400 14px/20px var(--font-sans)}
.site-foot__text{margin:0;font:400 14px/24px var(--font-sans);color:var(--ink)}
</style>"""

NOTE = """<div class="km1-alert km1-alert--info" role="note" data-pr-note hidden><svg class="km1-alert__icon" width="20" height="20" viewBox="0 0 20 20" aria-hidden="true" focusable="false"><use href="#km1-i-status-info"/></svg><div class="km1-alert__body"><p class="km1-alert__title"><span class="km1-alert__kind">情報：</span>このページには広告があります</p><div class="km1-alert__text">「広告」の札を付けた枠の中だけが広告です。解説・表・計算機の中身は、広告主から依頼や指示を受けずに書いています。<a class="km1-link" href="about.html#ads">広告の扱いを見る</a></div></div></div>"""


def slot_html(name):
    return (f'<aside class="pr" data-pr-slot="{name}" aria-labelledby="pr-{name}-h" hidden>'
            f'<p class="pr__label"><span class="km1-badge km1-badge--brand">広告</span>この枠は広告です。リンク先で申し込むと、運営者に紹介料が支払われます。</p>'
            f'<h3 class="pr__title" id="pr-{name}-h">申し込みページ</h3><p class="pr__lead"></p><ul class="pr__list" role="list"></ul></aside>')


FOOT = """<footer class="site-foot"><ul class="site-foot__links" role="list"><li><a class="km1-link" href="about.html">このサイトについて</a></li><li><a class="km1-link" href="about.html#ads">広告について</a></li><li><a class="km1-link" href="about.html#contact">お問い合わせ</a></li><li><a class="km1-link" href="privacy.html">プライバシーポリシー</a></li></ul><p class="site-foot__text">このサイトは広告（アフィリエイトを含む）を掲載しています。広告は「広告」の札を付けた枠の中だけです。</p></footer>"""

SCRIPTS = '<script src="pr-links.js" defer></script><script src="pr.js" defer></script>'


def mark(name, body):
    return f"<!-- site:{name} -->{body}<!-- /site:{name} -->"


def strip(s, name):
    return re.sub(rf"<!-- site:{name} -->.*?<!-- /site:{name} -->", "", s, flags=re.S)


def put(s, name, body, before=None, after=None, start=0):
    """name の囲みを消してから、before の直前（または after の直後）に入れる"""
    s = strip(s, name)
    if before is not None:
        i = s.find(before, start)
        if i < 0:
            raise SystemExit(f"見つからない: {before[:40]}")
        return s[:i] + mark(name, body) + s[i:]
    i = s.find(after, start)
    if i < 0:
        raise SystemExit(f"見つからない: {after[:40]}")
    i += len(after)
    return s[:i] + mark(name, body) + s[i:]


def esc(t):
    return t.replace("&", "&amp;").replace('"', "&quot;").replace("<", "&lt;")


def head_meta(file, conf):
    full = f"{conf['title']} | {SITE}"
    return (f'<meta name="description" content="{esc(conf["desc"])}">'
            f'<meta property="og:type" content="website"><meta property="og:site_name" content="{SITE}">'
            f'<meta property="og:title" content="{esc(full)}"><meta property="og:description" content="{esc(conf["desc"])}">'
            f'<meta name="twitter:card" content="summary">')


def apply():
    for file, conf in ALL_PAGES.items():
        p = ROOT / file
        if not p.exists():
            print("なし（飛ばす）:", file)
            continue
        s = p.read_text(encoding="utf-8")
        s = re.sub(r"<title>.*?</title>", f"<title>{conf['title']} | {SITE}</title>", s, count=1, flags=re.S)
        s = put(s, "meta", head_meta(file, conf), after="</title>")
        s = put(s, "css", CSS, before="</head>")
        if file in PAGES:
            # ページ冒頭のお知らせ：題名の行（と社ごとの切り替え）の直後
            head_end = s.find("</header>", s.find('class="km1-page__head"')) + len("</header>")
            sub = s.find('<nav class="jump subtabs"', head_end)
            anchor = s.find("</nav>", sub) + len("</nav>") if 0 <= sub < head_end + 10 else head_end
            s = strip(s, "note")
            s = s[:anchor] + mark("note", NOTE) + s[anchor:]
            # 広告の枠：まとまりの終わり（「ページの先頭へ戻る」の直前）
            for sec, name in conf["slots"]:
                s = strip(s, f"slot-{name}")
                start = s.find(f'class="sec" id="{sec}"')
                if start < 0:
                    raise SystemExit(f"{file}: まとまり {sec} が見つからない")
                s = put(s, f"slot-{name}", slot_html(name), before='<p class="sec__top">', start=start)
            s = put(s, "scripts", SCRIPTS, before="</body>")
        # フッター：本文の最後（</main> の直前の </div> の前）
        s = strip(s, "foot")
        main_end = s.find("</main>")
        div_end = s.rfind("</div>", 0, main_end)
        s = s[:div_end] + mark("foot", FOOT) + s[div_end:]
        p.write_text(s, encoding="utf-8")
        print("入れた:", file)


def domain(name):
    name = name.strip().lower().rstrip("/")
    if not re.fullmatch(r"[a-z0-9.-]+\.[a-z]{2,}", name):
        raise SystemExit("ドメインの形が正しくありません（例：mile-hayawakari.com）")
    base = f"https://{name}/"
    (ROOT / "CNAME").write_text(name + "\n", encoding="utf-8")
    urls = []
    for file in ALL_PAGES:
        p = ROOT / file
        if not p.exists():
            continue
        url = base if file == "index.html" else base + file
        urls.append(url)
        s = p.read_text(encoding="utf-8")
        s = put(s, "canonical", f'<link rel="canonical" href="{url}"><meta property="og:url" content="{url}">', after="</title>")
        p.write_text(s, encoding="utf-8")
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    sm += [f"  <url><loc>{u}</loc></url>" for u in urls]
    sm.append("</urlset>")
    (ROOT / "sitemap.xml").write_text("\n".join(sm) + "\n", encoding="utf-8")
    (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {base}sitemap.xml\n", encoding="utf-8")
    print("CNAME・canonical・sitemap.xml・robots.txt を", name, "で作りました")


def adsense(pub):
    pub = pub.strip()
    if pub.startswith("ca-"):
        pub = pub[3:]
    if not re.fullmatch(r"pub-\d{16}", pub):
        raise SystemExit("パブリッシャー ID の形が正しくありません（例：ca-pub-0000000000000000）")
    tag = (f'<meta name="google-adsense-account" content="ca-{pub}">'
           f'<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-{pub}" crossorigin="anonymous"></script>')
    for file in ALL_PAGES:
        p = ROOT / file
        if not p.exists():
            continue
        s = p.read_text(encoding="utf-8")
        s = put(s, "adsense", tag, before="</head>")
        p.write_text(s, encoding="utf-8")
    (ROOT / "ads.txt").write_text(f"google.com, {pub}, DIRECT, f08c47fec0942fa0\n", encoding="utf-8")
    print("AdSense のコードと ads.txt を", pub, "で入れました")


def contact(mail):
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[a-z]{2,}", mail):
        raise SystemExit("メールアドレスの形が正しくありません")
    p = ROOT / "about.html"
    s = p.read_text(encoding="utf-8")
    body = f'<p class="txt">メール：<a class="km1-link" href="mailto:{mail}">{mail}</a>（返信まで数日かかることがあります）</p>'
    s = put(s, "mail", body, before="<!-- contact-mail -->")
    p.write_text(s, encoding="utf-8")
    print("お問い合わせのメール窓口を入れました:", mail)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    cmd = sys.argv[1]
    if cmd == "apply":
        apply()
    elif cmd == "domain" and len(sys.argv) == 3:
        domain(sys.argv[2])
    elif cmd == "adsense" and len(sys.argv) == 3:
        adsense(sys.argv[2])
    elif cmd == "contact" and len(sys.argv) == 3:
        contact(sys.argv[2])
    else:
        raise SystemExit(__doc__)
