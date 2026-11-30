import random
import requests
import streamlit as st

# ==============================================================================
# 1. PAGE CONFIG & COLLECTOR DX THEME
# ==============================================================================
st.set_page_config(
    page_title="POKÉDEX DX · ポケモン図鑑 · 宝可梦图鉴",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

TYPE_META = {
    "normal":   {"color": "#8A8963", "en": "Normal",   "ja": "ノーマル",   "zh": "一般"},
    "fire":     {"color": "#F0501D", "en": "Fire",     "ja": "ほのお",     "zh": "火"},
    "water":    {"color": "#2575FC", "en": "Water",    "ja": "みず",       "zh": "水"},
    "electric": {"color": "#EAB308", "en": "Electric", "ja": "でんき",     "zh": "电"},
    "grass":    {"color": "#16A34A", "en": "Grass",    "ja": "くさ",       "zh": "草"},
    "ice":      {"color": "#06B6D4", "en": "Ice",      "ja": "こおり",     "zh": "冰"},
    "fighting": {"color": "#DC2626", "en": "Fighting", "ja": "かくとう",   "zh": "格斗"},
    "poison":   {"color": "#9333EA", "en": "Poison",   "ja": "どく",       "zh": "毒"},
    "ground":   {"color": "#CA8A04", "en": "Ground",   "ja": "じめん",     "zh": "地面"},
    "flying":   {"color": "#6366F1", "en": "Flying",   "ja": "ひこう",     "zh": "飞行"},
    "psychic":  {"color": "#EC4899", "en": "Psychic",  "ja": "エスパー",   "zh": "超能力"},
    "bug":      {"color": "#65A30D", "en": "Bug",      "ja": "むし",       "zh": "虫"},
    "rock":     {"color": "#A16207", "en": "Rock",     "ja": "いわ",       "zh": "岩石"},
    "ghost":    {"color": "#6D28D9", "en": "Ghost",    "ja": "ゴースト",   "zh": "幽灵"},
    "dragon":   {"color": "#4F46E5", "en": "Dragon",   "ja": "ドラゴン",   "zh": "龙"},
    "dark":     {"color": "#334155", "en": "Dark",     "ja": "あく",       "zh": "恶"},
    "steel":    {"color": "#64748B", "en": "Steel",    "ja": "はがね",     "zh": "钢"},
    "fairy":    {"color": "#F43F5E", "en": "Fairy",    "ja": "フェアリー", "zh": "妖精"},
}

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@500;700&family=Noto+Sans+JP:wght@500;700;900&family=Noto+Sans+SC:wght@500;700;900&family=Space+Grotesk:wght@700&display=swap');

:root {
    --washi: #FAF8F5;
    --ink: #141824;
    --crimson: #E60012;
    --gold: #FFCB05;
}

.stApp {
    background-color: var(--washi);
    background-image: radial-gradient(#CBD5E1 0.85px, transparent 0.85px);
    background-size: 18px 18px;
    color: var(--ink);
    font-family: 'Noto Sans JP', 'Noto Sans SC', sans-serif;
}

section[data-testid="stSidebar"] {
    background-color: #141824;
    color: #FFFFFF;
}
section[data-testid="stSidebar"] * {
    color: #F8FAFC !important;
}

/* Top Banner */
.dx-banner {
    background: linear-gradient(120deg, #E60012 0%, #B8000E 65%, #141824 65.5%, #1E2538 100%);
    border: 3px solid #141824;
    border-radius: 14px;
    padding: 1rem 1.4rem;
    margin-bottom: 1.2rem;
    box-shadow: 5px 5px 0px #141824;
    display: flex;
    justify-content: space-between;
    align-items: center;
    color: #FFFFFF;
}
.dx-title {
    font-family: 'Space Grotesk', 'Noto Sans JP', 'Noto Sans SC', sans-serif;
    font-size: 1.48rem;
    font-weight: 700;
    letter-spacing: 0.03em;
    margin: 0;
}
.dx-sub {
    font-size: 0.78rem;
    font-weight: 700;
    color: #FFCB05;
    letter-spacing: 0.08em;
}
.hud-pill {
    background: rgba(255,255,255,0.12);
    border: 1.5px solid #FFCB05;
    border-radius: 999px;
    padding: 0.35rem 0.95rem;
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.76rem;
    font-weight: 700;
    color: #FFCB05;
}

/* Collector Card & Holographic Shiny Effect */
@keyframes floatSprite {
    0%, 100% { transform: translateY(0px); }
    50% { transform: translateY(-8px); }
}
@keyframes holoShimmer {
    0% { background-position: 0% 50%; }
    50% { background-position: 100% 50%; }
    100% { background-position: 0% 50%; }
}

.collector-card {
    background: #FFFFFF;
    border: 3px solid #141824;
    border-radius: 18px;
    padding: 1.2rem;
    box-shadow: 6px 6px 0px #141824;
    text-align: center;
    position: relative;
    overflow: hidden;
    margin-bottom: 0.9rem;
}
.collector-card.shiny-holo {
    background: linear-gradient(135deg, #FFFDF5 0%, #FEF08A 25%, #E0F2FE 50%, #FCE7F3 75%, #FFFDF5 100%);
    background-size: 300% 300%;
    animation: holoShimmer 5s ease infinite;
}
.watermark-bg {
    font-size: 2.2rem;
    font-weight: 900;
    color: rgba(20, 24, 36, 0.06);
    letter-spacing: 0.08em;
    line-height: 1;
    margin-bottom: -0.5rem;
    user-select: none;
}
.sprite-stage img {
    animation: floatSprite 3.2s ease-in-out infinite;
    filter: drop-shadow(0 10px 12px rgba(20, 24, 36, 0.22));
}

.type-badge {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    padding: 4px 12px;
    margin: 3px;
    border-radius: 6px;
    border: 2px solid #141824;
    box-shadow: 2px 2px 0px #141824;
    color: #FFFFFF;
    font-size: 0.74rem;
    font-weight: 700;
    text-transform: uppercase;
}

.panel-box {
    background: #FFFFFF;
    border: 2.5px solid #141824;
    border-radius: 14px;
    padding: 1.1rem 1.25rem;
    box-shadow: 4px 4px 0px #141824;
    margin-bottom: 1rem;
}
.stat-track {
    width: 100%;
    height: 10px;
    background: #E2E8F0;
    border: 1.5px solid #141824;
    border-radius: 999px;
    overflow: hidden;
}
.stat-fill {
    height: 100%;
    border-radius: 999px;
}
</style>
""", unsafe_allow_html=True)

# ==============================================================================
# 2. TRILINGUAL HELPERS & CACHED POKÉAPI ENGINE (EN + JA + ZH)
# ==============================================================================
LANG_OPTIONS = [
    "Trilingual (EN / 日本語 / 中文)",
    "English",
    "日本語 (Japanese)",
    "中文 (Chinese)"
]

def tr(en_text: str, ja_text: str, zh_text: str) -> str:
    """Returns English, Japanese, Chinese, or all three based on user choice."""
    mode = st.session_state.get("lang_mode", "Trilingual (EN / 日本語 / 中文)")
    if mode == "English":
        return en_text
    if mode == "日本語 (Japanese)":
        return ja_text
    if mode == "中文 (Chinese)":
        return zh_text
    return f"{en_text} · {ja_text} · {zh_text}"

def _extract_evolutions(chain_node):
    stages = []
    curr = chain_node
    while curr:
        s_name = curr["species"]["name"]
        s_id = int(curr["species"]["url"].rstrip("/").split("/")[-1])
        stages.append({"id": s_id, "name": s_name.capitalize()})
        curr = curr["evolves_to"][0] if curr.get("evolves_to") else None
    return stages

@st.cache_data(show_spinner="Scanning PokéAPI // データ受信中 // 正在加载图鉴...")
def fetch_pokemon(identifier):
    clean_id = str(identifier).strip().lower()
    try:
        res = requests.get(f"https://pokeapi.co/api/v2/pokemon/{clean_id}", timeout=10)
        if res.status_code != 200:
            return None
        data = res.json()

        sp_res = requests.get(data["species"]["url"], timeout=10)
        en_name = data["name"].capitalize()
        ja_name = en_name
        zh_name = en_name
        en_genus, ja_genus, zh_genus = "Pokémon", "ポケモン", "宝可梦"
        en_flavor = "No Pokédex entry recorded."
        ja_flavor = "図鑑データがありません。"
        zh_flavor = "暂无图鉴说明。"
        evo_chain = []

        if sp_res.status_code == 200:
            s_data = sp_res.json()
            for n in s_data.get("names", []):
                lang = n["language"]["name"]
                if lang in ("ja-Hrkt", "ja") and ja_name == en_name:
                    ja_name = n["name"]
                elif lang == "zh-Hans":
                    zh_name = n["name"]
                elif lang == "zh-Hant" and zh_name == en_name:
                    zh_name = n["name"]

            for g in s_data.get("genera", []):
                lang = g["language"]["name"]
                if lang == "en":
                    en_genus = g["genus"]
                elif lang in ("ja-Hrkt", "ja") and ja_genus == "ポケモン":
                    ja_genus = g["genus"]
                elif lang == "zh-Hans":
                    zh_genus = g["genus"]

            for entry in s_data.get("flavor_text_entries", []):
                lang = entry["language"]["name"]
                clean_txt = entry["flavor_text"].replace("\n", " ").replace("\f", " ")
                if lang == "en" and en_flavor == "No Pokédex entry recorded.":
                    en_flavor = clean_txt
                elif lang in ("ja-Hrkt", "ja") and ja_flavor == "図鑑データがありません。":
                    ja_flavor = clean_txt
                elif lang in ("zh-Hans", "zh-Hant") and zh_flavor == "暂无图鉴说明。":
                    zh_flavor = clean_txt

            evo_url = s_data.get("evolution_chain", {}).get("url")
            if evo_url:
                evo_res = requests.get(evo_url, timeout=10)
                if evo_res.status_code == 200:
                    evo_chain = _extract_evolutions(evo_res.json()["chain"])

        artwork = data["sprites"]["other"]["official-artwork"]
        return {
            "id": data["id"],
            "en_name": en_name,
            "ja_name": ja_name,
            "zh_name": zh_name,
            "en_genus": en_genus,
            "ja_genus": ja_genus,
            "zh_genus": zh_genus,
            "types": [t["type"]["name"] for t in data["types"]],
            "height_m": data["height"] / 10,
            "weight_kg": data["weight"] / 10,
            "abilities": [a["ability"]["name"].replace("-", " ").title() for a in data["abilities"]],
            "stats": {s["stat"]["name"]: s["base_stat"] for s in data["stats"]},
            "sprite": artwork.get("front_default") or data["sprites"]["front_default"],
            "shiny": artwork.get("front_shiny") or data["sprites"]["front_shiny"],
            "cry": data.get("cries", {}).get("latest"),
            "en_flavor": en_flavor,
            "ja_flavor": ja_flavor,
            "zh_flavor": zh_flavor,
            "evolutions": evo_chain
        }
    except requests.RequestException:
        return None

@st.cache_data
def get_kanto_roster():
    try:
        res = requests.get("https://pokeapi.co/api/v2/pokemon?limit=151", timeout=10)
        if res.status_code != 200:
            return []
        return [{"id": idx + 1, "name": item["name"].capitalize()} for idx, item in enumerate(res.json()["results"])]
    except requests.RequestException:
        return []

# Session State Initialization
if "lang_mode" not in st.session_state:
    st.session_state.lang_mode = "Trilingual (EN / 日本語 / 中文)"
if "dex_id" not in st.session_state:
    st.session_state.dex_id = 25
if "squad" not in st.session_state:
    st.session_state.squad = []
if "quiz_score" not in st.session_state:
    st.session_state.quiz_score = 0
if "quiz_streak" not in st.session_state:
    st.session_state.quiz_streak = 0
if "quiz_round" not in st.session_state:
    st.session_state.quiz_round = None

def format_poke_name(p: dict) -> str:
    mode = st.session_state.lang_mode
    if mode == "English":
        return p["en_name"]
    if mode == "日本語 (Japanese)":
        return p["ja_name"]
    if mode == "中文 (Chinese)":
        return p["zh_name"]
    return f"{p['en_name']} · {p['ja_name']} · {p['zh_name']}"

def render_type_badges(types_list):
    mode = st.session_state.lang_mode
    html = ""
    for t in types_list:
        meta = TYPE_META.get(t, {"color": "#555", "en": t, "ja": t, "zh": t})
        if mode == "English":
            label = meta["en"]
        elif mode == "日本語 (Japanese)":
            label = meta["ja"]
        elif mode == "中文 (Chinese)":
            label = meta["zh"]
        else:
            label = f"{meta['en']} / {meta['ja']} / {meta['zh']}"
        html += f'<span class="type-badge" style="background:{meta["color"]};">{label}</span>'
    return html

def render_banner(en_sub: str, ja_sub: str, zh_sub: str):
    title_main = tr("POKÉDEX DX", "ポケモン図鑑 DX", "宝可梦图鉴 DX")
    sub_line = tr(en_sub, ja_sub, zh_sub)
    hud_txt = tr(
        f"SQUAD {len(st.session_state.squad)}/6 · SCORE {st.session_state.quiz_score}",
        f"手持ち {len(st.session_state.squad)}/6 · スコア {st.session_state.quiz_score}",
        f"队伍 {len(st.session_state.squad)}/6 · 积分 {st.session_state.quiz_score}"
    )
    st.markdown(f"""
    <div class="dx-banner">
        <div>
            <div class="dx-sub">{sub_line}</div>
            <div class="dx-title">⚡ {title_main}</div>
        </div>
        <div class="hud-pill">{hud_txt}</div>
    </div>
    """, unsafe_allow_html=True)

# ==============================================================================
# SIDEBAR LANGUAGE SELECTOR
# ==============================================================================
with st.sidebar:
    st.markdown("## 🔴 POKÉDEX DX")
    st.session_state.lang_mode = st.radio(
        "🌐 Language / 言語 / 语言",
        LANG_OPTIONS,
        index=LANG_OPTIONS.index(st.session_state.lang_mode)
    )
    st.divider()

# ==============================================================================
# PAGE 1: POKÉDEX ENCYCLOPEDIA
# ==============================================================================
def explorer_page():
    render_banner("SPECIMEN ENCYCLOPEDIA", "ポケモン図鑑データベース", "宝可梦图鉴百科")

    q1, q2, q3, q4, q5 = st.columns([3.2, 0.95, 0.95, 1.15, 0.85])
    with q1:
        placeholder = tr(
            "Search English name or Dex # (e.g., pikachu, 6, 94)...",
            "英語名または図鑑番号で検索（例: pikachu, 6, 94）...",
            "输入英文名或图鉴编号搜索（如 pikachu, 6, 94）..."
        )
        query = st.text_input("Search", placeholder=placeholder, label_visibility="collapsed")
        if query:
            st.session_state.dex_id = query.strip().lower()
    with q2:
        if st.button(tr("◀ Prev", "◀ 前へ", "◀ 上一个"), use_container_width=True):
            curr = st.session_state.dex_id if isinstance(st.session_state.dex_id, int) else 1
            st.session_state.dex_id = max(1, curr - 1)
            st.rerun()
    with q3:
        if st.button(tr("Next ▶", "次へ ▶", "下一个 ▶"), use_container_width=True):
            curr = st.session_state.dex_id if isinstance(st.session_state.dex_id, int) else 1
            st.session_state.dex_id = min(1025, curr + 1)
            st.rerun()
    with q4:
        if st.button(tr("🎰 Random", "🎰 ガチャ", "🎰 随机抽取"), use_container_width=True):
            st.session_state.dex_id = random.randint(1, 1025)
            st.rerun()
    with q5:
        if st.button("⚡ #025", use_container_width=True):
            st.session_state.dex_id = 25
            st.rerun()

    poke = fetch_pokemon(st.session_state.dex_id)
    if not poke:
        st.error(tr(
            f"Specimen `{st.session_state.dex_id}` not found.",
            f"「{st.session_state.dex_id}」は見つかりませんでした。",
            f"未找到编号或名称为 `{st.session_state.dex_id}` 的宝可梦。"
        ))
        return
    st.session_state.dex_id = poke["id"]

    primary_color = TYPE_META.get(poke["types"][0], {"color": "#E60012"})["color"]
    col_card, col_details = st.columns([1.15, 1.4])

    with col_card:
        shiny = st.toggle(tr("✨ Shiny Holographic Variant", "✨ 色違いホログラム", "✨ 闪光全息形态"), value=False)
        img_url = poke["shiny"] if (shiny and poke["shiny"]) else poke["sprite"]
        holo_cls = "shiny-holo" if shiny else ""

        mode = st.session_state.lang_mode
        if mode == "English":
            main_title = poke["en_name"].upper()
            sub_title = poke["en_genus"]
            watermark = poke["en_name"].upper()
        elif mode == "日本語 (Japanese)":
            main_title = poke["ja_name"]
            sub_title = poke["ja_genus"]
            watermark = poke["ja_name"]
        elif mode == "中文 (Chinese)":
            main_title = poke["zh_name"]
            sub_title = poke["zh_genus"]
            watermark = poke["zh_name"]
        else:
            main_title = f"{poke['en_name'].upper()}<br><span style='font-size:1.25rem;color:{primary_color};'>{poke['ja_name']} · {poke['zh_name']}</span>"
            sub_title = f"{poke['en_genus']} / {poke['ja_genus']} / {poke['zh_genus']}"
            watermark = poke["ja_name"]

        st.markdown(f"""
        <div class="collector-card {holo_cls}" style="border-top: 8px solid {primary_color};">
            <div style="display:flex;justify-content:space-between;font-family:'IBM Plex Mono',monospace;font-weight:700;font-size:0.78rem;color:#475569;">
                <span>NO. {poke['id']:04d}</span>
                <span>{sub_title}</span>
            </div>
            <div class="watermark-bg">{watermark}</div>
            <div style="font-family:'Space Grotesk','Noto Sans JP','Noto Sans SC',sans-serif;font-size:1.8rem;font-weight:700;color:#141824;margin-top:0.2rem;line-height:1.25;">
                {main_title}
            </div>
            <div class="sprite-stage">
                <img src="{img_url}" width="220">
            </div>
            <div style="margin-top:0.5rem;">{render_type_badges(poke['types'])}</div>
        </div>
        """, unsafe_allow_html=True)

        if poke["cry"]:
            st.audio(poke["cry"], format="audio/ogg")

        already_in = any(p["id"] == poke["id"] for p in st.session_state.squad)
        if already_in:
            st.success(tr(
                f"✅ {poke['en_name']} is in your Squad!",
                f"✅ {poke['ja_name']} は手持ちに加わっています！",
                f"✅ {poke['zh_name']} 已加入你的队伍！"
            ))
        elif len(st.session_state.squad) >= 6:
            st.warning(tr(
                "Squad full (6/6). Manage slots in Squad Builder.",
                "手持ちがいっぱいです（6/6）。チーム編成で管理してください。",
                "队伍已满（6/6），请前往队伍配置页管理。"
            ))
        else:
            btn_txt = tr(
                f"➕ RECRUIT {poke['en_name'].upper()}",
                f"➕ {poke['ja_name']} を仲間にする",
                f"➕ 将 {poke['zh_name']} 加入队伍"
            )
            if st.button(btn_txt, type="primary", use_container_width=True):
                st.session_state.squad.append(poke)
                st.rerun()

    with col_details:
        # Field Log
        if mode == "English":
            flavor_html = poke["en_flavor"]
        elif mode == "日本語 (Japanese)":
            flavor_html = poke["ja_flavor"]
        elif mode == "中文 (Chinese)":
            flavor_html = poke["zh_flavor"]
        else:
            flavor_html = (
                f"<div>{poke['en_flavor']}</div>"
                f"<div style='color:#334155;font-size:0.9rem;margin-top:0.35rem;'>🇯🇵 {poke['ja_flavor']}</div>"
                f"<div style='color:#475569;font-size:0.9rem;margin-top:0.25rem;'>🇨🇳 {poke['zh_flavor']}</div>"
            )

        st.markdown(f"""
        <div class="panel-box" style="border-left: 6px solid {primary_color};">
            <div style="font-size:0.74rem;font-weight:700;letter-spacing:0.08em;color:#64748B;">{tr("POKÉDEX ENTRY", "図鑑説明", "图鉴生态记录")}</div>
            <div style="font-size:0.96rem;line-height:1.55;margin-top:0.35rem;font-weight:500;">{flavor_html}</div>
        </div>
        """, unsafe_allow_html=True)

        # Evolution Chain Stepper
        if len(poke["evolutions"]) > 1:
            st.markdown(f"**🧬 {tr('EVOLUTION LINE', '進化ライン', '进化路线')}**")
            evo_cols = st.columns(len(poke["evolutions"]))
            for idx, stage in enumerate(poke["evolutions"]):
                with evo_cols[idx]:
                    is_current = (stage["id"] == poke["id"])
                    lbl = f"★ {stage['name']}" if is_current else f"→ {stage['name']}"
                    if st.button(lbl, key=f"evo_{stage['id']}", use_container_width=True, disabled=is_current):
                        st.session_state.dex_id = stage["id"]
                        st.rerun()

        # Biometrics & Base Stats
        st.markdown('<div class="panel-box">', unsafe_allow_html=True)
        b1, b2, b3 = st.columns(3)
        b1.metric(tr("HEIGHT", "高さ", "身高"), f"{poke['height_m']:.1f} m")
        b2.metric(tr("WEIGHT", "重さ", "体重"), f"{poke['weight_kg']:.1f} kg")
        b3.metric(tr("BASE TOTAL", "種族値合計", "种族值总和"), sum(poke["stats"].values()))

        st.markdown(f"**{tr('ABILITIES', '特性', '特性')}:** " + " · ".join(f"`{a}`" for a in poke["abilities"]))
        st.divider()
        st.markdown(f"**{tr('BASE STATS', '種族値', '基础种族值')}**")
        stat_labels = {
            "hp": tr("HP", "HP", "生命 HP"),
            "attack": tr("ATK", "こうげき", "攻击 ATK"),
            "defense": tr("DEF", "ぼうぎょ", "防御 DEF"),
            "special-attack": tr("SP.ATK", "とくこう", "特攻 SP.ATK"),
            "special-defense": tr("SP.DEF", "とくぼう", "特防 SP.DEF"),
            "speed": tr("SPD", "すばやさ", "速度 SPD")
        }
        for key, label in stat_labels.items():
            val = poke["stats"].get(key, 0)
            pct = min(int((val / 220) * 100), 100)
            c1, c2 = st.columns([1.5, 2.5])
            c1.markdown(f"**{label}:** `{val}`")
            c2.markdown(f'<div class="stat-track"><div class="stat-fill" style="width:{pct}%;background:{primary_color};"></div></div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

# ==============================================================================
# PAGE 2: "WHO'S THAT POKÉMON?" QUIZ
# ==============================================================================
def quiz_page():
    render_banner("WHO'S THAT POKÉMON?", "だれだ？シルエットクイズ", "猜猜我是谁？图鉴挑战")
    roster = get_kanto_roster()

    def next_round():
        picks = random.sample(roster, 4)
        option_objs = [fetch_pokemon(p["id"]) for p in picks]
        target = random.choice(option_objs)
        st.session_state.quiz_round = {
            "target": target,
            "options": option_objs,
            "answered": False,
            "correct": False
        }

    if st.session_state.quiz_round is None:
        next_round()

    q = st.session_state.quiz_round
    target = q["target"]

    m1, m2, m3 = st.columns(3)
    m1.metric(tr("SCORE", "スコア", "总积分"), f"{st.session_state.quiz_score} PTS")
    m2.metric(tr("STREAK", "連勝記録", "连胜纪录"), f"{st.session_state.quiz_streak} 🔥")
    with m3:
        if st.button(tr("⏭️ SKIP ROUND", "⏭️ スキップ", "⏭️ 跳过此题"), use_container_width=True):
            next_round()
            st.rerun()

    col_left, col_right = st.columns([1, 1.3])
    with col_left:
        st.markdown('<div class="collector-card">', unsafe_allow_html=True)
        if not q["answered"]:
            st.markdown(f"### ❓ {tr('WHO IS THIS?', 'だれのシルエット？', '猜猜它是谁？')}")
            st.markdown(f'<img src="{target["sprite"]}" width="215" style="filter: brightness(0);">', unsafe_allow_html=True)
            st.caption(tr(
                "Listen to the audio cry or check the clues!",
                "鳴き声とヒントからポケモンを当てよう！",
                "点击下方播放叫声，结合线索猜出它的名字！"
            ))
        else:
            st.markdown(f"### {format_poke_name(target)}")
            st.markdown(f'<div class="sprite-stage"><img src="{target["sprite"]}" width="215"></div>', unsafe_allow_html=True)
            st.markdown(render_type_badges(target["types"]), unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

        if target["cry"]:
            st.caption(f"🔊 {tr('Audio Clue (Cry):', '音声ヒント（鳴き声）：', '声音线索（宝可梦叫声）：')}")
            st.audio(target["cry"], format="audio/ogg")

    with col_right:
        st.markdown('<div class="panel-box">', unsafe_allow_html=True)
        st.markdown(f"#### 🔍 {tr('SCANNER CLUES', '図鑑ヒント', '图鉴线索')}")
        st.markdown(f"**{tr('Type', 'タイプ', '属性')}:** {render_type_badges(target['types'])}", unsafe_allow_html=True)
        st.markdown(f"**{tr('Category', 'ぶんるい', '分类')}:** {tr(target['en_genus'], target['ja_genus'], target['zh_genus'])}")
        st.markdown(f"**{tr('Size', '大きさ', '体型')}:** {target['height_m']:.1f} m · {target['weight_kg']:.1f} kg")
        st.divider()

        option_labels = [format_poke_name(opt) for opt in q["options"]]
        target_label = format_poke_name(target)

        if not q["answered"]:
            choice = st.radio(tr("Select matching Pokémon:", "ポケモンを選択してください：", "请选择对应的宝可梦："), option_labels, index=None)
            if st.button(tr("⚡ LOCK IN ANSWER", "⚡ 回答する", "⚡ 确认提交"), type="primary", use_container_width=True, disabled=(choice is None)):
                q["answered"] = True
                if choice == target_label:
                    q["correct"] = True
                    st.session_state.quiz_score += 10
                    st.session_state.quiz_streak += 1
                    st.balloons()
                else:
                    q["correct"] = False
                    st.session_state.quiz_streak = 0
                st.rerun()
        else:
            if q["correct"]:
                st.success(tr(
                    f"🎉 Correct! It's **{target_label}** (+10 PTS)",
                    f"🎉 正解！ **{target_label}** でした！（+10 PTS）",
                    f"🎉 回答正确！它就是 **{target_label}**（+10 积分）"
                ))
            else:
                st.error(tr(
                    f"❌ Not quite! It was **{target_label}**",
                    f"❌ 残念！正解は **{target_label}** でした！",
                    f"❌ 差一点！正确答案是 **{target_label}**"
                ))
            st.info(tr(target["en_flavor"], target["ja_flavor"], target["zh_flavor"]))
            if st.button(tr("➡️ NEXT POKÉMON", "➡️ 次の問題へ", "➡️ 下一题"), type="primary", use_container_width=True):
                next_round()
                st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

# ==============================================================================
# PAGE 3: 6-SLOT SQUAD SELECTION SYSTEM
# ==============================================================================
def squad_builder_page():
    render_banner("6-SLOT SQUAD SELECTION", "手持ちポケモン6匹編成", "六人主力队伍配置系统")
    roster = get_kanto_roster()

    c1, c2, c3, c4 = st.columns([3, 1.2, 1.3, 1])
    with c1:
        selected = st.selectbox("Select Specimen", [f"#{p['id']:03d} — {p['name']}" for p in roster], label_visibility="collapsed")
    with c2:
        if st.button(tr("➕ RECRUIT", "➕ 仲間にする", "➕ 加入队伍"), type="primary", use_container_width=True):
            pid = int(selected.split("—")[0].replace("#", "").strip())
            if len(st.session_state.squad) >= 6:
                st.warning(tr("Squad full (6/6)!", "手持ちがいっぱいです（6/6）！", "队伍已满（6/6）！"))
            elif any(p["id"] == pid for p in st.session_state.squad):
                st.info(tr("Already in squad!", "すでに手持ちにいます！", "该宝可梦已在队伍中！"))
            else:
                p_obj = fetch_pokemon(pid)
                if p_obj:
                    st.session_state.squad.append(p_obj)
                    st.rerun()
    with c3:
        if st.button(tr("🎲 RANDOM 6", "🎲 おまかせ6匹", "🎲 随机六只"), use_container_width=True):
            st.session_state.squad = [fetch_pokemon(i) for i in random.sample(range(1, 152), 6)]
            st.rerun()
    with c4:
        if st.button(tr("🗑️ CLEAR", "🗑️ リセット", "🗑️ 清空"), use_container_width=True):
            st.session_state.squad = []
            st.rerun()

    st.markdown("<br>", unsafe_allow_html=True)

    grid = st.columns(3)
    for idx in range(6):
        with grid[idx % 3]:
            if idx < len(st.session_state.squad):
                m = st.session_state.squad[idx]
                t_col = TYPE_META.get(m["types"][0], {"color": "#E60012"})["color"]
                st.markdown(f"""
                <div class="collector-card" style="border-top:6px solid {t_col};padding:0.9rem;">
                    <div style="font-family:'IBM Plex Mono',monospace;font-size:0.75rem;color:#64748B;">SLOT 0{idx+1} · #{m['id']:03d}</div>
                    <div style="font-weight:900;font-size:1.05rem;margin:0.15rem 0;">{format_poke_name(m)}</div>
                    <img src="{m['sprite']}" width="115">
                    <div>{render_type_badges(m['types'])}</div>
                </div>
                """, unsafe_allow_html=True)
                if st.button(tr(f"Release {m['en_name']}", f"{m['ja_name']} を逃がす", f"放生 {m['zh_name']}"), key=f"rel_{idx}", use_container_width=True):
                    st.session_state.squad.pop(idx)
                    st.rerun()
            else:
                st.markdown(f"""
                <div class="panel-box" style="text-align:center;border-style:dashed;opacity:0.55;padding:3rem 1rem;">
                    <div style="font-family:'IBM Plex Mono',monospace;font-weight:700;">SLOT 0{idx+1}</div>
                    <div>{tr("Empty Pokéball", "空きスロット", "空精灵球槽位")}</div>
                </div>
                """, unsafe_allow_html=True)

    if st.session_state.squad:
        unique_types = sorted({t for m in st.session_state.squad for t in m["types"]})
        avg_bst = round(sum(sum(m["stats"].values()) for m in st.session_state.squad) / len(st.session_state.squad), 1)
        synergy_score = len(unique_types) * 12 + (avg_bst / 10)
        if synergy_score >= 125:
            rank = tr("S-RANK LEAGUE CHAMPION 🏆", "Sランク リーグチャンピオン 🏆", "S级 联盟冠军阵容 🏆")
        elif synergy_score >= 95:
            rank = tr("A-RANK ELITE FOUR ⭐", "Aランク 四天王クラス ⭐", "A级 四天王阵容 ⭐")
        else:
            rank = tr("B-RANK ACE TRAINER 🎖️", "Bランク エリートトレーナー 🎖️", "B级 精英训练家阵容 🎖️")

        st.markdown(f"""
        <div class="panel-box" style="background:#141824;color:#FFFFFF;border-color:#FFCB05;">
            <div style="font-size:0.75rem;color:#FFCB05;font-weight:700;letter-spacing:0.1em;">{tr("LEAGUE SQUAD EVALUATION", "リーグ戦力評価", "联盟战力评估")}</div>
            <div style="font-family:'Space Grotesk','Noto Sans JP','Noto Sans SC',sans-serif;font-size:1.55rem;font-weight:700;margin:0.2rem 0;">{rank}</div>
            <div style="font-size:0.9rem;color:#CBD5E1;">
                {tr("Active Roster", "手持ち数", "出战数量")}: <strong>{len(st.session_state.squad)}/6</strong> ·
                {tr("Type Coverage", "タイプ数", "属性覆盖")}: <strong>{len(unique_types)}</strong> ·
                {tr("Avg Base Total", "平均種族値", "平均种族值")}: <strong>{avg_bst}</strong>
            </div>
        </div>
        """, unsafe_allow_html=True)

# ==============================================================================
# SIDEBAR NAVIGATION ROUTER
# ==============================================================================
pg = st.navigation([
    st.Page(explorer_page, title=tr("Encyclopedia", "ポケモン図鑑", "宝可梦图鉴"), icon="🔴"),
    st.Page(quiz_page, title=tr("Poké Quiz", "シルエットクイズ", "猜猜我是谁"), icon="⚡"),
    st.Page(squad_builder_page, title=tr("Squad Builder (6)", "手持ち編成 (6)", "六人队伍配置"), icon="🏆"),
])
pg.run()
