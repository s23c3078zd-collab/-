from flask import Flask, request, redirect, url_for, session, render_template_string
from collections import defaultdict
import os

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "sumida-aquarium-local-demo-key")

# ============================================================
# PART 1：診断データ
# ※質問文・10タイプのうち一部・配点は初期試作案です。
#   卒業研究で確定した質問文・Excel判定表に合わせて後から調整します。
# ============================================================

TYPES = {
    1: {
        "name": "限られた時間を満喫したいタイプ",
        "catch": "短い時間でも、すみだ水族館をしっかり楽しみたいあなた。",
        "description": "見たいものや体験したいことを見つけて、限られた時間を自分らしく充実させることが満足につながりそうです。",
        "color": "#4B9DD8",
        "animal": "ペンギン"
    },
    2: {
        "name": "自分を整えたいタイプ",
        "catch": "生き物を眺めながら、心をゆっくり休ませたいあなた。",
        "description": "水のゆらぎや生き物の動きに身をゆだねて、自分のペースで過ごす時間が心地よさにつながりそうです。",
        "color": "#65B9D2",
        "animal": "ミズクラゲ"
    },
    3: {
        "name": "ひとつを深く知りたいタイプ",
        "catch": "気になった生き物を、とことん観察したいあなた。",
        "description": "ひとつの生き物の形や動き、暮らしに目を向けることで、新しい面白さに出会えそうです。",
        "color": "#347DB8",
        "animal": "チンアナゴ"
    },
    4: {
        "name": "自分だけの発見をしたいタイプ",
        "catch": "自分の目で見つけた、小さな発見を大切にしたいあなた。",
        "description": "館内を自分のペースで歩きながら、気になったものに立ち止まる時間を楽しめそうです。",
        "color": "#7B9BD8",
        "animal": "クラゲ"
    },
    5: {
        "name": "身近な生き物をもっと知りたいタイプ",
        "catch": "知っている生き物の、知らなかった一面に出会いたいあなた。",
        "description": "身近に感じる生き物も、じっくり見たり背景を知ったりすると、もっと好きになれそうです。",
        "color": "#5BAE9B",
        "animal": "金魚"
    },
    6: {
        "name": "一緒に来た人と発見を共有したいタイプ",
        "catch": "「見て見て！」を誰かと分かち合いたいあなた。",
        "description": "一緒に見つけたことや感じたことを話すことで、水族館での時間がより豊かになりそうです。",
        "color": "#E6A65B",
        "animal": "ペンギン"
    },
    7: {
        "name": "一緒に来た人のことをもっと知りたいタイプ",
        "catch": "同じ水槽を見ながら、相手の新しい一面も知りたいあなた。",
        "description": "何に目を留めるか、何を好きだと感じるか。会話を通して相手を知る楽しみがありそうです。",
        "color": "#D58DAA",
        "animal": "クマノミ"
    },
    8: {
        "name": "生き物の動きをじっくり味わいたいタイプ",
        "catch": "泳ぎ方やしぐさの変化を、ゆったり眺めたいあなた。",
        "description": "生き物それぞれのリズムや水の中の動きを観察することが、満足につながりそうです。",
        "color": "#4B9EAF",
        "animal": "オットセイ"
    },
    9: {
        "name": "思い出を記録に残したいタイプ",
        "catch": "今日見つけた景色や気持ちを、あとから振り返りたいあなた。",
        "description": "写真や短いメモに残しておくことで、今日の水族館での発見を思い出として持ち帰れそうです。",
        "color": "#9B91D1",
        "animal": "クラゲ"
    },
    10: {
        "name": "水族館ならではの体験を楽しみたいタイプ",
        "catch": "ここでしかできない体験に、わくわくしたいあなた。",
        "description": "いつもの鑑賞に小さな体験を加えることで、水族館で過ごす時間がさらに広がりそうです。",
        "color": "#E18D68",
        "animal": "ペンギン"
    },
}

# 各選択肢がどのタイプに加点するか（初期試作ロジック）
QUESTIONS = [
    {
        "adult": "今日のあなたの気分に近いものは？",
        "child": "今日はどんな気分？",
        "options": [
            ("ゆっくり癒やされたい", {2: 3, 8: 1}),
            ("わくわくしたい", {10: 3, 1: 1}),
            ("生き物をじっくり見たい", {3: 2, 8: 2}),
            ("新しい発見をしたい", {4: 3, 5: 1}),
            ("自由に楽しみたい", {4: 2, 1: 1}),
        ],
    },
    {
        "adult": "今日はどのくらい水族館にいられそう？",
        "child": "今日はどのくらい遊べそう？",
        "options": [
            ("短い時間", {1: 3}),
            ("1時間くらい", {1: 1, 4: 1}),
            ("ゆっくり過ごせる", {2: 1, 3: 1, 8: 1}),
        ],
    },
    {
        "adult": "今日は誰と来ていますか？",
        "child": "今日は誰と来た？",
        "options": [
            ("ひとり", {4: 2, 3: 1}),
            ("家族", {6: 1, 7: 1}),
            ("友人・恋人", {6: 2, 7: 2}),
            ("そのほか", {4: 1, 10: 1}),
        ],
    },
    {
        "adult": "水族館で、どんな時間を過ごしたい？",
        "child": "水族館で何をしたい？",
        "options": [
            ("好きな生き物を深く知りたい", {3: 3, 5: 1}),
            ("自分だけの発見を見つけたい", {4: 3}),
            ("一緒に来た人と話したい", {6: 2, 7: 1}),
            ("生き物の動きを眺めたい", {8: 3, 2: 1}),
            ("写真や思い出を残したい", {9: 3}),
        ],
    },
    {
        "adult": "今日、特に心に残したいことは？",
        "child": "今日、いちばん楽しみなことは？",
        "options": [
            ("ほっとする時間", {2: 3}),
            ("知らなかったことを知る", {3: 1, 5: 2, 4: 1}),
            ("誰かと一緒に笑うこと", {6: 2, 7: 2}),
            ("お気に入りを見つけること", {4: 2, 9: 1}),
            ("特別な体験をすること", {10: 3}),
        ],
    },
]

# サービス一覧。新しいサービスはここに追加していく設計。
SERVICE_CATALOG = {
    "sea_breath": {
        "title": "海の呼吸",
        "subtitle": "水槽と一緒に、ひと呼吸。",
        "description": "生き物のゆったりした動きに合わせて呼吸を整える体験です。",
        "status": "available",
        "url": "/services/sea-breath",
        "types": [2, 4, 8, 10],
        "reason": "生き物の動きを眺めながら、自分のペースでひと呼吸。"
    },
    "discovery_note": {
        "title": "目に留まった発見ノート",
        "subtitle": "今日の「気になる」を残そう。",
        "description": "心に留まった生き物や景色を、写真やひとことメモで記録するサービスです。",
        "status": "coming_soon",
        "url": None,
        "types": [3, 4, 5, 9],
        "reason": "自分だけの発見を、今日の思い出として残せます。"
    },
    "together_discovery": {
        "title": "いっしょに発見！",
        "subtitle": "同じ水槽を見て、感じたことを共有しよう。",
        "description": "一緒に来た人と発見を見せ合い、会話を楽しむサービスです。",
        "status": "coming_soon",
        "url": None,
        "types": [6, 7, 10],
        "reason": "一緒に見つけたことを共有して、体験を広げられます。"
    },
    "quick_route": {
        "title": "わたしの水族館ショートガイド",
        "subtitle": "今日の時間に合わせて楽しもう。",
        "description": "限られた時間でも、自分に合った楽しみ方を見つけるためのガイドです。",
        "status": "coming_soon",
        "url": None,
        "types": [1, 3, 10],
        "reason": "今日の滞在時間に合わせて、無理なく楽しめます。"
    },
}

def recommend_services(type_id):
    """診断タイプに合うサービスを最大3件返す。足りない場合は全体から補う。"""
    matched = [s for s in SERVICE_CATALOG.values() if type_id in s["types"]]
    if len(matched) < 3:
        for service in SERVICE_CATALOG.values():
            if service not in matched:
                matched.append(service)
            if len(matched) == 3:
                break
    return matched[:3]

def judge_type(answers):
    """回答の点数を合算し、最も点数の高いタイプを返す。"""
    scores = defaultdict(int)
    for q_index, answer_index in enumerate(answers):
        option_scores = QUESTIONS[q_index]["options"][int(answer_index)][1]
        for type_id, points in option_scores.items():
            scores[type_id] += points
    # 同点の場合は、タイプ番号が小さいものを採用（再現性のあるルール）
    winner = sorted(scores.items(), key=lambda item: (-item[1], item[0]))[0][0]
    return winner, dict(scores)


# ============================================================
# PART 2：共通デザイン（HTML/CSS）
# iPhone 17を基準に、スマートフォンで見やすい幅に調整
# ============================================================

BASE_STYLE = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@400;500;600;700;800&display=swap');
:root{--navy:#073b72;--blue:#087bd0;--sky:#eaf6ff;--ink:#173e68;--muted:#66819c;--white:#fff}
*{box-sizing:border-box}
body{margin:0;background:linear-gradient(155deg,#dff3ff 0%,#f7fbff 48%,#cceaff 100%);font-family:'Noto Sans JP',sans-serif;color:var(--ink);min-height:100vh}
.page{width:min(100%,430px);min-height:100vh;margin:0 auto;background:linear-gradient(180deg,rgba(255,255,255,.84),rgba(235,248,255,.92));position:relative;overflow:hidden;padding:22px 20px 36px;box-shadow:0 0 45px rgba(32,117,180,.12)}
.page:before{content:"";position:absolute;width:270px;height:270px;border-radius:50%;background:radial-gradient(circle,rgba(88,190,255,.18),transparent 68%);top:-90px;right:-110px;pointer-events:none}
.brand{display:flex;align-items:center;gap:10px;margin-bottom:24px;position:relative;z-index:1}
.brand-mark{width:42px;height:42px;border:2px solid #0a5798;border-radius:50%;display:grid;place-items:center;color:#0a5798;font-weight:800;font-size:19px}
.brand-name{font-weight:800;letter-spacing:.06em;color:#06447e;font-size:15px}
.brand-en{font-size:8px;letter-spacing:.12em;color:#47789f}
.kicker{font-size:11px;letter-spacing:.12em;color:#3683b7;font-weight:800}
h1{font-size:27px;line-height:1.45;margin:8px 0 12px;color:#073d75;letter-spacing:.02em}
h2{font-size:20px;line-height:1.5;color:#073d75;margin:8px 0}
p{line-height:1.9;font-size:14px}
.sub{font-size:13px;color:#587895;line-height:1.8}
.hero{border-radius:28px;padding:27px 22px;background:linear-gradient(145deg,#0b5798,#078dd0 58%,#6cc9ed);color:white;box-shadow:0 15px 35px rgba(16,105,174,.2);position:relative;overflow:hidden}
.hero h1{color:white;font-size:29px}
.hero p{color:#effaff}
.hero:after{content:"";position:absolute;width:220px;height:220px;border:1px solid rgba(255,255,255,.2);border-radius:50%;right:-80px;top:-50px;box-shadow:0 0 0 22px rgba(255,255,255,.04),0 0 0 45px rgba(255,255,255,.03)}
.jelly{font-size:62px;line-height:1.2;text-align:center;filter:drop-shadow(0 8px 14px rgba(0,30,80,.2));margin:10px 0}
.btn{display:flex;align-items:center;justify-content:center;text-decoration:none;border:0;border-radius:999px;padding:15px 18px;background:linear-gradient(90deg,#0875c8,#159de0);color:white;font-weight:800;font-size:15px;box-shadow:0 8px 18px rgba(0,111,190,.18);width:100%;cursor:pointer}
.btn.secondary{background:white;color:#07518e;border:1px solid #c7e5f8;box-shadow:none}
.btn.ghost{background:#e8f5ff;color:#07518e;box-shadow:none}
.btn-row{display:flex;gap:10px;margin-top:20px}
.card{background:rgba(255,255,255,.9);border:1px solid #d6eafa;border-radius:20px;padding:17px;margin:14px 0;box-shadow:0 7px 20px rgba(48,119,170,.07)}
.progress{height:6px;border-radius:9px;background:#d9eefa;overflow:hidden;margin:12px 0 22px}
.progress span{display:block;height:100%;background:linear-gradient(90deg,#0a83d1,#62c8ec);border-radius:9px}
.choice{display:block;width:100%;text-align:left;padding:14px 15px;border-radius:15px;border:1px solid #d2e8f8;background:#fff;color:#174b78;font:600 14px inherit;margin:10px 0;cursor:pointer}
.choice:focus,.choice:hover{border-color:#138ed4;background:#f0f9ff}
.choice input{accent-color:#087bd0;margin-right:9px}
.type-pill{display:inline-block;border-radius:99px;background:#e5f4ff;color:#1269a6;padding:7px 12px;font-size:11px;font-weight:800}
.service{border-radius:18px;background:#fff;border:1px solid #d5eafa;padding:15px;margin:12px 0}
.service-top{display:flex;justify-content:space-between;gap:8px;align-items:center}
.service h3{margin:0;color:#07518e;font-size:16px}
.service p{font-size:12px;color:#5e7d98;margin:7px 0}
.status{font-size:10px;color:#147b68;background:#e6f8f2;border-radius:99px;padding:5px 8px;white-space:nowrap}
.status.soon{color:#6e7c8b;background:#eef2f5}
.small{font-size:11px;color:#6b879f;line-height:1.7}
.animal-grid{display:grid;grid-template-columns:repeat(2,1fr);gap:9px}
.animal{padding:12px 8px;border-radius:15px;border:1px solid #d1e8f8;background:#fff;color:#155487;font-weight:700;cursor:pointer}
.animal.active{background:#e4f5ff;border:2px solid #168bd0}
.breath-stage{background:linear-gradient(180deg,#06447e,#087db8 55%,#053b72);border-radius:25px;padding:25px 18px;color:white;text-align:center;min-height:390px;position:relative;overflow:hidden}
.breath-ring{width:210px;height:210px;border:3px solid rgba(255,255,255,.85);border-radius:50%;margin:24px auto;display:grid;place-items:center;box-shadow:0 0 25px #8ce7ff,inset 0 0 30px rgba(130,226,255,.35);animation:breathe 7s ease-in-out infinite}
@keyframes breathe{0%,100%{transform:scale(.78);opacity:.75}45%{transform:scale(1.06);opacity:1}}
.menu-btn{position:absolute;right:15px;top:15px;border:1px solid #ffffff88;border-radius:50%;width:40px;height:40px;background:#ffffff25;color:white;font-size:21px;cursor:pointer}
.modal{display:none;position:fixed;inset:0;background:#06294dcc;z-index:10;align-items:center;justify-content:center;padding:24px}
.modal.show{display:flex}
.modal-box{background:white;border-radius:22px;padding:22px;width:min(100%,350px);color:#16466e}
.modal-box button{margin-top:10px}
.footer-note{text-align:center;color:#7a97af;font-size:10px;margin-top:26px}
@media(min-width:700px){body{padding:24px 0}.page{min-height:calc(100vh - 48px);border-radius:30px}}
</style>
"""

# ============================================================
# PART 3：共通ヘッダーと画面テンプレート
# ============================================================

def page(content):
    return render_template_string("""
    <!doctype html><html lang="ja"><head>
    <meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
    <meta name="theme-color" content="#eaf6ff"><title>すみだ水族館｜今日の満足タイプ</title>
    """ + BASE_STYLE + """
    </head><body><main class="page">
      <header class="brand">
        <div class="brand-mark">水</div>
        <div><div class="brand-name">すみだ水族館</div><div class="brand-en">SUMIDA AQUARIUM</div></div>
      </header>
      """ + content + """
      <div class="footer-note">すみだ水族館での今日の時間を、あなたらしく。</div>
    </main></body></html>
    """)

# ============================================================
# PART 4：トップページ・診断
# ============================================================

@app.route("/")
def home():
    return page("""
    <div class="hero">
      <div class="kicker" style="color:#c9efff">TODAY'S AQUARIUM EXPERIENCE</div>
      <div class="jelly">🪼</div>
      <h1>今日のあなたの<br>満足タイプ診断</h1>
      <p>今日の気分や過ごし方から、あなたにぴったりの水族館の楽しみ方を見つけよう。</p>
      <p style="font-size:12px">診断は約1分。いつもの自由な鑑賞に、小さな発見をプラスします。</p>
      <a class="btn secondary" href="/start" style="margin-top:20px">診断をはじめる　›</a>
    </div>
    <div class="card">
      <div class="kicker">AFTER DIAGNOSIS</div>
      <h2>診断のあとは…</h2>
      <p class="sub">あなたの今日の満足タイプに合わせて、水族館での時間を少し豊かにするサービスを3つご紹介します。</p>
    </div>
    """)

@app.route("/start", methods=["GET", "POST"])
def start():
    if request.method == "POST":
        session["age_group"] = request.form.get("age_group", "adult")
        session["answers"] = []
        return redirect(url_for("question", number=1))
    return page("""
    <div class="kicker">LET'S START</div><h1>まずは、あなたのことを教えてね。</h1>
    <p class="sub">答えやすい言葉で質問を表示します。どちらを選んでも診断の基準は同じです。</p>
    <form method="post" class="card">
      <label class="choice"><input type="radio" name="age_group" value="child" required> 子ども向けの質問で答える</label>
      <label class="choice"><input type="radio" name="age_group" value="adult" checked> 大人向けの質問で答える</label>
      <button class="btn" type="submit">つぎへ　›</button>
    </form>
    """)

@app.route("/question/<int:number>", methods=["GET", "POST"])
def question(number):
    if number < 1 or number > len(QUESTIONS):
        return redirect(url_for("home"))
    if "age_group" not in session:
        return redirect(url_for("start"))
    if request.method == "POST":
        answer = request.form.get("answer")
        if answer is None:
            return redirect(url_for("question", number=number))
        answers = session.get("answers", [])
        if len(answers) >= number:
            answers = answers[:number-1]
        answers.append(int(answer))
        session["answers"] = answers
        if number == len(QUESTIONS):
            return redirect(url_for("loading"))
        return redirect(url_for("question", number=number+1))
    q = QUESTIONS[number-1]
    wording = q["child"] if session["age_group"] == "child" else q["adult"]
    options_html = "".join(
        f'<label class="choice"><input type="radio" name="answer" value="{i}" required>{label}</label>'
        for i, (label, _) in enumerate(q["options"])
    )
    content = f"""
    <div class="kicker">QUESTION {number} / {len(QUESTIONS)}</div>
    <div class="progress"><span style="width:{number/len(QUESTIONS)*100}%"></span></div>
    <h1>{wording}</h1>
    <p class="sub">今の気持ちに一番近いものを選んでね。</p>
    <form method="post" class="card">{options_html}<button class="btn" type="submit">回答する　›</button></form>
    <a class="small" href="/question/{number-1 if number>1 else 1}">前の質問に戻る</a>
    """
    return page(content)

@app.route("/loading")
def loading():
    answers = session.get("answers", [])
    if len(answers) != len(QUESTIONS):
        return redirect(url_for("start"))
    type_id, scores = judge_type(answers)
    session["type_id"] = type_id
    return redirect(url_for("result"))

# ============================================================
# PART 5：診断結果・タイプ解説・おすすめサービスTOP3
# ============================================================

@app.route("/result")
def result():
    type_id = session.get("type_id")
    if not type_id:
        return redirect(url_for("start"))
    info = TYPES[type_id]
    services = recommend_services(type_id)
    service_html = ""
    for s in services:
        status = '<span class="status">体験できます</span>' if s["status"] == "available" else '<span class="status soon">準備中</span>'
        if s["status"] == "available":
            action = f'<a class="btn" href="{s["url"]}">このサービスを体験する　›</a>'
        else:
            action = '<div class="small">今後追加予定のサービスです。</div>'
        service_html += f"""
        <article class="service">
          <div class="service-top"><h3>{s["title"]}</h3>{status}</div>
          <p><b>{s["subtitle"]}</b></p><p>{s["description"]}</p>
          <p class="small">おすすめの理由：{s["reason"]}</p>{action}
        </article>"""
    content = f"""
    <div class="kicker">YOUR RESULT</div>
    <div class="hero" style="background:linear-gradient(145deg,{info['color']},#087db8)">
      <div class="jelly">🐠</div>
      <div class="type-pill">今日のあなたの満足タイプ</div>
      <h1 style="font-size:25px">{info['name']}</h1>
      <p><b>{info['catch']}</b></p>
      <p>{info['description']}</p>
      <p style="font-size:12px">あなたに似ている生き物：{info['animal']}</p>
    </div>
    <h2 style="margin-top:25px">今日の水族館体験を<br>少し豊かにするおすすめ3選</h2>
    <p class="sub">気になるものだけ、自由に選んでみてね。</p>
    {service_html}
    <div class="card"><b>診断は、今日の楽しみ方のヒント。</b><p class="sub">この結果にとらわれず、あなたのペースで自由に水族館を楽しんでね。</p></div>
    <a class="btn secondary" href="/">トップページへ戻る</a>
    """
    return page(content)

# ============================================================
# PART 6：サービス「海の呼吸」
# ============================================================

@app.route("/services/sea-breath")
def sea_breath():
    return page("""
    <div class="kicker">SERVICE 01 / SEA BREATH</div>
    <div class="hero">
      <div class="jelly">🪼</div>
      <h1>海の呼吸</h1>
      <p><b>水槽と一緒に、ひと呼吸。</b></p>
      <p>好きな生き物の動きに合わせて、ゆっくり呼吸を整える体験です。</p>
    </div>
    <div class="card">
      <h2>一緒に呼吸したい生き物を選ぼう</h2>
      <div class="animal-grid">
        <button class="animal active" type="button" onclick="pick(this,'ミズクラゲ')">🪼<br>ミズクラゲ</button>
        <button class="animal" type="button" onclick="pick(this,'ペンギン')">🐧<br>ペンギン</button>
        <button class="animal" type="button" onclick="pick(this,'ウミガメ')">🐢<br>ウミガメ</button>
        <button class="animal" type="button" onclick="pick(this,'クマノミ')">🐠<br>クマノミ</button>
        <button class="animal" type="button" onclick="pick(this,'チンアナゴ')">🐟<br>チンアナゴ</button>
        <button class="animal" type="button" onclick="pick(this,'オットセイ')">🦭<br>オットセイ</button>
      </div>
      <p class="small" id="picked">選択中：ミズクラゲ</p>
      <a class="btn" href="/services/sea-breath/guide" onclick="sessionStorage.setItem('seaAnimal',document.getElementById('picked').innerText.replace('選択中：',''))">体験をはじめる　›</a>
    </div>
    <script>
    function pick(el,name){
      document.querySelectorAll('.animal').forEach(x=>x.classList.remove('active'));
      el.classList.add('active');
      document.getElementById('picked').innerText='選択中：'+name;
      sessionStorage.setItem('seaAnimal',name);
    }
    </script>
    """)

@app.route("/services/sea-breath/guide")
def sea_breath_guide():
    return page("""
    <div class="breath-stage">
      <button class="menu-btn" onclick="openMenu()" aria-label="メニュー">≡</button>
      <div class="kicker" style="color:#bcecff">SEA BREATH</div>
      <div style="font-size:58px;margin-top:22px" id="animalIcon">🪼</div>
      <h2 style="color:white" id="animalTitle">ミズクラゲと呼吸を合わせよう</h2>
      <div class="breath-ring"><div><div style="font-size:14px;font-weight:800" id="phase">ゆっくり息を吸って…</div><div style="font-size:20px;letter-spacing:4px">〰 〰 〰</div></div></div>
      <p id="hint" style="color:#e5f8ff">生き物の動きを眺めながら、無理のないペースで。</p>
      <button class="btn secondary" onclick="startCamera()" style="margin-top:15px">カメラを起動する</button>
      <video id="camera" autoplay playsinline style="display:none;width:100%;border-radius:14px;margin-top:12px"></video>
      <button class="btn ghost" onclick="togglePause()" id="pauseBtn" style="margin-top:10px">一時停止</button>
    </div>
    <div class="modal" id="menu">
      <div class="modal-box">
        <h2>体験メニュー</h2>
        <p class="sub">いつでも体験を中断・保存できます。</p>
        <button class="btn secondary" onclick="saveProgress()">体験を保存する</button>
        <button class="btn ghost" onclick="togglePause();closeMenu()">体験を再開する</button>
        <a class="btn" href="/services/sea-breath/complete">体験を終了する</a>
        <button class="btn ghost" onclick="closeMenu()">閉じる</button>
      </div>
    </div>
    <script>
    const animals={
      'ミズクラゲ':['🪼','ミズクラゲと呼吸を合わせよう'],
      'ペンギン':['🐧','ペンギンと呼吸を合わせよう'],
      'ウミガメ':['🐢','ウミガメと呼吸を合わせよう'],
      'クマノミ':['🐠','クマノミと呼吸を合わせよう'],
      'チンアナゴ':['🐟','チンアナゴと呼吸を合わせよう'],
      'オットセイ':['🦭','オットセイと呼吸を合わせよう']
    };
    let animal=sessionStorage.getItem('seaAnimal')||'ミズクラゲ';
    document.getElementById('animalIcon').innerText=animals[animal][0];
    document.getElementById('animalTitle').innerText=animals[animal][1];
    let paused=false, step=0;
    const phases=['ゆっくり息を吸って…','ゆっくり息を吐いて…','生き物と一緒に、ひと呼吸。'];
    let timer=setInterval(()=>{if(!paused){step=(step+1)%3;document.getElementById('phase').innerText=phases[step];}},5000);
    function openMenu(){paused=true;document.getElementById('menu').classList.add('show')}
    function closeMenu(){document.getElementById('menu').classList.remove('show')}
    function togglePause(){paused=!paused;document.getElementById('pauseBtn').innerText=paused?'再開する':'一時停止'}
    function saveProgress(){localStorage.setItem('seaBreathSaved',JSON.stringify({animal:animal,step:step,at:new Date().toISOString()}));alert('この端末に体験内容を保存しました。');}
    async function startCamera(){
      const video=document.getElementById('camera');
      if(!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia){alert('このブラウザではカメラを利用できません。');return;}
      try{const stream=await navigator.mediaDevices.getUserMedia({video:true,audio:false});video.srcObject=stream;video.style.display='block';}
      catch(e){alert('カメラを起動できませんでした。ブラウザのカメラ許可を確認してください。');}
    }
    </script>
    """)

@app.route("/services/sea-breath/complete")
def sea_breath_complete():
    animal = request.args.get("animal", "ミズクラゲ")
    return page(f"""
    <div class="hero" style="text-align:center">
      <div class="jelly">✨</div>
      <h1>体験が完了しました！</h1>
      <p>水槽の生き物と一緒に、ひと呼吸。</p>
    </div>
    <div class="card">
      <div class="kicker">YOUR RELAX TYPE</div>
      <h2>ゆらぎに満たされるタイプ</h2>
      <p class="sub">{animal}の動きを眺めながら、ゆっくり過ごす時間を楽しめましたか？今日の小さな休息を、思い出として持ち帰ってね。</p>
    </div>
    <a class="btn" href="/result">診断結果に戻る</a>
    <a class="btn secondary" href="/">トップページへ戻る</a>
    """)

# ============================================================
# PART 7：起動
# ============================================================

if __name__ == "__main__":
    # http://127.0.0.1:5000 でアクセス
    app.run(debug=True)
