# -*- coding: utf-8 -*-
"""
寶可夢融合大師 V5.1 - 最終修好版
修復：選項生成、融合圖片整體化、輪廓自然
"""

import streamlit as st
from PIL import Image, ImageFilter, ImageEnhance
import requests
import io
import random
import time
import datetime

# ===================== 1. 頁面設定 & CSS 美化 =====================
st.set_page_config(page_title="寶可夢融合大師 V5.1", page_icon="pokemon", layout="wide")

st.markdown("""
<style>
    .main { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; }
    .stButton>button {
        background: #ff6b6b; color: white; font-weight: bold;
        border-radius: 12px; border: none; padding: 12px 24px;
        box-shadow: 0 4px 10px rgba(0,0,0,0.2);
        transition: all 0.3s; font-size: 16px;
    }
    .stButton>button:hover { transform: translateY(-3px); box-shadow: 0 6px 15px rgba(0,0,0,0.3); }
    .pokemon-card { background: rgba(255,255,255,0.95); padding: 20px; border-radius: 20px; box-shadow: 0 8px 25px rgba(0,0,0,0.15); text-align: center; color: #333; }
    .timer-red { color: #e74c3c; font-size: 2.2em; font-weight: bold; animation: pulse 1s infinite; }
    .achievement { background: #f1c40f; color: #2c3e50; padding: 8px 16px; border-radius: 20px; font-weight: bold; margin: 5px; display: inline-block; }
    @keyframes pulse { 0% { transform: scale(1); } 50% { transform: scale(1.1); } 100% { transform: scale(1); } }
    .stRadio > div { flex-direction: row; flex-wrap: wrap; gap: 10px; }
    .stRadio > div > label { background: #3498db; color: white; padding: 8px 16px; border-radius: 12px; margin: 5px; }
</style>
""", unsafe_allow_html=True)

# ===================== 2. 初始化 Session State =====================
def initialize_session_state():
    defaults = {
        'score': 0, 'current_round': 0, 'game_over': True,
        'coins': 100, 'current_stage': 1,
        'inventory': {'hint_p1': 1, 'hint_p2': 1},
        'difficulty': 'Normal', 'time_limit': 30,
        'message': "歡迎來到寶可夢融合大師！點擊開始挑戰！",
        'mode': '融合猜猜',
        'achievements': [],
        'p1_correct_chinese': "", 'p2_correct_chinese': "",
        'p1_correct_english': "", 'p2_correct_english': "",
        'options_p1': [], 'options_p2': [], 'start_time': 0,
        'fused_image': None, 'boss_mode': False
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value
    if not isinstance(st.session_state.get('inventory'), dict):
        st.session_state.inventory = defaults['inventory']

# 必須執行！
initialize_session_state()

# ===================== 3. 資料準備（擴充更多寶可夢） =====================
POKEMON_CHINESE_MAP = {
        "bulbasaur": "妙蛙種子", "ivysaur": "妙蛙草", "venusaur": "妙蛙花",
        "charmander": "小火龍", "charmeleon": "火恐龍", "charizard": "噴火龍",
        "squirtle": "傑尼龜", "wartortle": "卡咪龜", "blastoise": "水箭龜",
        "caterpie": "綠毛蟲", "metapod": "鐵甲蛹", "butterfree": "巴大蝶",
        "weedle": "獨角蟲", "kakuna": "鐵殼蛹", "beedrill": "大針蜂",
        "pidgey": "波波", "pidgeotto": "比比鳥", "pidgeot": "大比鳥",
        "rattata": "小拉達", "raticate": "拉達", "spearow": "烈雀",
        "fearow": "大嘴雀", "ekans": "阿柏蛇", "arbok": "阿柏怪",
        "pikachu": "皮卡丘", "raichu": "雷丘", "sandshrew": "穿山鼠",
        "sandslash": "穿山王", "nidoran-f": "尼多蘭", "nidorina": "尼多娜",
        "nidoqueen": "尼多后", "nidoran-m": "尼多朗", "nidorino": "尼多力諾",
        "nidoking": "尼多王", "clefairy": "皮皮", "clefable": "皮可西",
        "vulpix": "六尾", "ninetales": "九尾", "jigglypuff": "胖丁",
        "wigglytuff": "胖可丁", "zubat": "超音蝠", "golbat": "大嘴蝠",
        "oddish": "走路草", "gloom": "臭臭花", "vileplume": "霸王花",
        "paras": "派拉斯", "parasect": "派拉斯特", "venonat": "毛球",
        "venomoth": "摩魯蛾", "diglett": "地鼠", "dugtrio": "三地鼠",
        "meowth": "喵喵", "persian": "貓老大", "psyduck": "可達鴨",
        "golduck": "哥達鴨", "mankey": "猴怪", "primeape": "火爆猴",
        "growlithe": "卡蒂狗", "arcanine": "風速狗", "poliwag": "蚊香蝌蚪",
        "poliwhirl": "蚊香君", "poliwrath": "快泳蛙", "abra": "凱西",
        "kadabra": "勇基拉", "alakazam": "胡地", "machop": "腕力",
        "machoke": "豪力", "machamp": "怪力", "bellsprout": "喇叭芽",
        "weepinbell": "口呆花", "victreebel": "大食花", "tentacool": "瑪瑙水母",
        "tentacruel": "毒刺水母", "geodude": "小拳石", "graveler": "隆隆石",
        "golem": "隆隆岩", "ponyta": "小火馬", "rapidash": "烈焰馬",
        "slowpoke": "呆呆獸", "slowbro": "呆殼獸", "magnemite": "小磁怪",
        "magneton": "三合一磁怪", "farfetchd": "大蔥鴨", "doduo": "嘟嘟",
        "dodrio": "嘟嘟利", "seel": "小海獅", "dewgong": "白海獅",
        "grimer": "臭泥", "muk": "臭臭泥", "shellder": "大舌貝",
        "cloyster": "刺甲貝", "gastly": "鬼斯", "haunter": "鬼斯通",
        "gengar": "耿鬼", "onix": "大岩蛇", "drowzee": "催眠貘",
        "hypno": "引夢貘人", "krabby": "大鉗蟹", "kingler": "巨鉗蟹",
        "voltorb": "霹靂電球", "electrode": "頑皮雷彈", "exeggcute": "蛋蛋",
        "exeggutor": "椰蛋樹", "cubone": "卡拉卡拉", "marowak": "嘎啦嘎啦",
        "hitmonlee": "飛腿郎", "hitmonchan": "快拳郎", "lickitung": "大舌頭",
        "koffing": "瓦斯彈", "weezing": "雙彈瓦斯", "rhyhorn": "獨角犀牛",
        "rhydon": "鑽角犀獸", "chansey": "吉利蛋", "tangela": "蔓藤怪",
        "kangaskhan": "袋獸", "horsea": "墨海馬", "seadra": "海刺龍",
        "goldeen": "角金魚", "seaking": "金魚王", "staryu": "海星星",
        "starmie": "寶石海星", "mr-mime": "魔牆人偶", "scyther": "飛天螳螂",
        "jynx": "迷唇姐", "electabuzz": "電擊獸", "magmar": "鴨嘴火獸",
        "pinsir": "大甲", "tauros": "肯泰羅", "magikarp": "鯉魚王",
        "gyarados": "暴鯉龍", "lapras": "拉普拉斯", "ditto": "百變怪",
        "eevee": "伊布", "vaporeon": "水伊布", "jolteon": "雷伊布",
        "flareon": "火伊布", "porygon": "多邊獸", "omanyte": "菊石獸",
        "omastar": "多刺菊石獸", "kabuto": "化石盔", "kabutops": "鐮刀盔",
        "aerodactyl": "化石翼龍", "snorlax": "卡比獸", "articuno": "急凍鳥",
        "zapdos": "閃電鳥", "moltres": "火焰鳥", "dratini": "迷你龍",
        "dragonair": "哈克龍", "dragonite": "快龍", "mewtwo": "超夢",
        "mew": "夢幻"
        }
POKEMON_LIST = list(POKEMON_CHINESE_MAP.keys())
CHINESE_NAMES = list(POKEMON_CHINESE_MAP.values())
IMAGE_URL = "https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/{id}.png"
POKEMON_MAP = {name: i + 1 for i, name in enumerate(POKEMON_LIST)}

# 進化鏈
EVOLUTION_CHAINS = {
    "bulbasaur": "ivysaur", "ivysaur": "venusaur",
    "charmander": "charmeleon", "charmeleon": "charizard",
    "squirtle": "wartortle", "wartortle": "blastoise",
    "poliwag": "poliwhirl", "poliwhirl": "poliwrath"
}

# ===================== 4. 核心函式 =====================
@st.cache_data(ttl=3600)
def get_pokemon_image(name):
    pokemon_id = POKEMON_MAP.get(name)
    if not pokemon_id: return None
    url = IMAGE_URL.format(id=pokemon_id)
    try:
        response = requests.get(url, timeout=5)
        response.raise_for_status()
        img = Image.open(io.BytesIO(response.content)).convert("RGBA")
        # Fallback：如果載入失敗，用簡單顏色塊
        if img.size[0] < 10:
            img = Image.new('RGBA', (96, 96), (random.randint(100,200), random.randint(100,200), random.randint(100,200), 255))
        return img
    except:
        return Image.new('RGBA', (96, 96), (random.randint(100,200), random.randint(100,200), random.randint(100,200), 255))

def fuse_images(img1, img2):
    # 升級：左右融合，尺寸 200x100，更像新寶可夢
    img1 = img1.resize((100, 100))
    img2 = img2.resize((100, 100))
    
    # 頭部（左側）
    head = img1.crop((0, 0, 100, 100))
    # 身體（右側）
    body = img2.crop((0, 0, 100, 100))
    
    # 創建新畫布 200x100
    fused = Image.new('RGBA', (200, 100))
    
    # 貼頭部（左）
    fused.paste(head, (0, 0))
    
    # 貼身體（右），並羽化邊緣（自然輪廓）
    body_with_alpha = body.copy()
    # 右邊緣漸變透明（羽化）
    for x in range(90, 100):
        alpha = int(255 * (100 - x) / 10)
        for y in range(100):
            if body_with_alpha.getpixel((x, y))[3] > 0:
                r, g, b, a = body_with_alpha.getpixel((x, y))
                body_with_alpha.putpixel((x, y), (r, g, b, alpha))
    
    fused.paste(body_with_alpha, (100, 0), body_with_alpha)
    
    # 加陰影提升輪廓（簡單濾鏡）
    enhancer = ImageEnhance.Contrast(fused)
    fused = enhancer.enhance(1.2)
    
    # 整體邊框圓角
    mask = Image.new('L', (200, 100), 0)
    mask_draw = ImageDraw.Draw(mask)
    mask_draw.rounded_rectangle([0, 0, 200, 100], radius=20, fill=255)
    fused.putalpha(mask)
    
    return fused

def play_sound(effect):
    sounds = {
        "start": "https://www.soundjay.com/buttons/button-3.mp3",
        "correct": "https://www.soundjay.com/misc/success-1.mp3",
        "wrong": "https://www.soundjay.com/buttons/button-4.mp3",
        "timeup": "https://www.soundjay.com/misc/fail-buzzer-01.mp3",
        "victory": "https://assets.mixkit.co/sfx/preview/mixkit-achievement-bell-600.mp3",
        "boss": "https://assets.mixkit.co/sfx/preview/mixkit-arcade-game-level-up-2064.mp3"
    }
    if effect in sounds:
        st.markdown(f'<audio autoplay><source src="{sounds[effect]}" type="audio/mpeg"></audio>', unsafe_allow_html=True)

def unlock_achievement(name, desc):
    if name not in st.session_state.achievements:
        st.session_state.achievements.append(name)
        st.toast(f"解鎖成就：{desc}", icon="trophy")

def generate_options(correct, decoys_pool, num_options):
    """安全生成選項：確保正確答案在內，無重複"""
    if len(decoys_pool) < num_options - 1:
        decoys = decoys_pool  # 如果池子不足，用所有
    else:
        decoys = random.choices(decoys_pool, k=num_options - 1)  # choices 允許重複但我們後檢查
        while len(set(decoys)) < len(decoys):  # 確保無重複
            decoys = random.choices(decoys_pool, k=num_options - 1)
    
    options = decoys + [correct]
    random.shuffle(options)
    # 雙重檢查：正確答案必須在內
    if correct not in options:
        options = [correct] + random.sample(decoys_pool, min(num_options - 1, len(decoys_pool)))
        random.shuffle(options)
    return options

# ===================== 5. 遊戲邏輯 =====================
def start_new_round():
    play_sound("start")
    mode = st.session_state.mode
    difficulty = st.session_state.difficulty

    # 難度設定
    settings = {
        'Easy': {'opts': 3, 'time': 45},
        'Normal': {'opts': 4, 'time': 30},
        'Hard': {'opts': 5, 'time': 20},
        'Hell': {'opts': 0, 'time': 10},
        'Nightmare': {'opts': 6, 'time': 15}
    }
    s = settings.get(difficulty, settings['Normal'])
    st.session_state.time_limit = s['time']

    # BOSS 關卡
    is_boss = (st.session_state.current_stage % 5 == 0 and st.session_state.current_round % 5 == 0)
    st.session_state.boss_mode = is_boss
    if is_boss:
        play_sound("boss")
        st.session_state.message = "BOSS戰！傳說寶可夢登場！"
        pool = ["mewtwo", "mew"]
    else:
        pool = POKEMON_LIST

    if mode == '融合猜猜':
        p1_en, p2_en = random.sample(pool, 2)
        # 存英文 + 中文
        st.session_state.p1_correct_english = p1_en
        st.session_state.p2_correct_english = p2_en
        st.session_state.p1_correct_chinese = POKEMON_CHINESE_MAP[p1_en]
        st.session_state.p2_correct_chinese = POKEMON_CHINESE_MAP[p2_en]

        img1, img2 = get_pokemon_image(p1_en), get_pokemon_image(p2_en)
        if img1 and img2:
            fused = fuse_images(img1, img2)  # 新融合邏輯
            if difficulty == 'Nightmare':
                fused = fused.convert('L').convert('RGBA').filter(ImageFilter.GaussianBlur(2))
            st.session_state.fused_image = fused

            if difficulty != 'Hell':
                decoys_pool = [n for n in CHINESE_NAMES if n not in (st.session_state.p1_correct_chinese, st.session_state.p2_correct_chinese)]
                st.session_state.options_p1 = generate_options(st.session_state.p1_correct_chinese, decoys_pool, s['opts'])
                st.session_state.options_p2 = generate_options(st.session_state.p2_correct_chinese, decoys_pool, s['opts'])
            else:
                st.session_state.options_p1 = st.session_state.options_p2 = []

    elif mode == '進化猜猜':
        base = random.choice(list(EVOLUTION_CHAINS.keys()))
        evo = EVOLUTION_CHAINS[base]
        st.session_state.p1_correct_english = base
        st.session_state.p2_correct_english = evo
        st.session_state.p1_correct_chinese = POKEMON_CHINESE_MAP[base]
        st.session_state.p2_correct_chinese = POKEMON_CHINESE_MAP[evo]
        img = get_pokemon_image(base)
        st.session_state.fused_image = img.resize((200, 100)) if img else None
        decoys_pool = [n for n in CHINESE_NAMES if n != POKEMON_CHINESE_MAP[evo]]
        st.session_state.options_p1 = generate_options(POKEMON_CHINESE_MAP[evo], decoys_pool, 4)
        st.session_state.options_p2 = []

    st.session_state.start_time = time.time()
    st.session_state.game_over = False
    st.session_state.current_round += 1

def check_answer(guess_p1, guess_p2):
    elapsed = time.time() - st.session_state.start_time
    if elapsed > st.session_state.time_limit:
        play_sound("timeup")
        p1_cn = POKEMON_CHINESE_MAP[st.session_state.p1_correct_english]
        p2_cn = POKEMON_CHINESE_MAP[st.session_state.p2_correct_english]
        st.session_state.message = f"時間到！正確答案：{p1_cn} + {p2_cn}"
        st.session_state.game_over = True
        return

    correct_p1 = st.session_state.p1_correct_chinese
    correct_p2 = st.session_state.p2_correct_chinese
    is_correct = (
        (guess_p1 == correct_p1 and guess_p2 == correct_p2) or
        (guess_p1 == correct_p2 and guess_p2 == correct_p1)
    ) if st.session_state.mode == '融合猜猜' else (guess_p1 == correct_p2)

    if is_correct:
        play_sound("correct")
        reward = 50 * (3 if st.session_state.boss_mode else 2 if st.session_state.difficulty in ['Hard', 'Hell', 'Nightmare'] else 1)
        st.session_state.score += 10
        st.session_state.coins += reward
        p1_cn = POKEMON_CHINESE_MAP[st.session_state.p1_correct_english]
        p2_cn = POKEMON_CHINESE_MAP[st.session_state.p2_correct_english]
        st.session_state.message = f"完美！就是 {p1_cn} + {p2_cn}！獲得 {reward} 金幣！"
        st.balloons()
        if st.session_state.current_round % 5 == 0:
            st.session_state.current_stage += 1
            play_sound("victory")
            st.session_state.message += f"\n進入關卡 {st.session_state.current_stage}！"
            unlock_achievement(f"關卡{st.session_state.current_stage}", f"到達關卡 {st.session_state.current_stage}")
    else:
        play_sound("wrong")
        st.session_state.message = "猜錯了！再試一次！"
    st.session_state.game_over = True

# ===================== 6. 主畫面 =====================
st.title("寶可夢融合大師 V5.1")
st.caption("升級融合｜選項修復｜輪廓自然")

# 側邊欄
with st.sidebar:
    st.header("基地功能")
    st.metric("金幣", st.session_state.coins)
    st.metric("關卡", st.session_state.current_stage)
    st.metric("回合", st.session_state.current_round)

    st.write("---")
    st.subheader("道具欄")
    for item, count in st.session_state.inventory.items():
        label = item.replace('hint_p1', '頭部提示').replace('hint_p2', '身體提示')
        st.write(f"**{label}**: {count}")

    with st.expander("道具商店", expanded=False):
        col1, col2 = st.columns(2)
        with col1:
            if st.button("頭部提示 (50)", key="shop1"):
                if st.session_state.coins >= 50:
                    st.session_state.coins -= 50
                    st.session_state.inventory['hint_p1'] += 1
                    st.success("購買成功！")
                else: st.error("金幣不足")
        with col2:
            if st.button("身體提示 (50)", key="shop2"):
                if st.session_state.coins >= 50:
                    st.session_state.coins -= 50
                    st.session_state.inventory['hint_p2'] += 1
                    st.success("購買成功！")
                else: st.error("金幣不足")

    st.write("---")
    st.session_state.difficulty = st.radio("難度", ['Easy', 'Normal', 'Hard', 'Hell', 'Nightmare'],
                                          index=['Easy', 'Normal', 'Hard', 'Hell', 'Nightmare'].index(st.session_state.difficulty))

    # 安全模式選擇
    mode_options = ["融合猜猜", "進化猜猜"]
    if st.session_state.mode not in mode_options:
        st.session_state.mode = "融合猜猜"
    mode_index = mode_options.index(st.session_state.mode)
    st.session_state.mode = st.selectbox("遊戲模式", mode_options, index=mode_index, key="mode_select")

# 計分板
col1, col2, col3, col4 = st.columns(4)
col1.metric("得分", st.session_state.score)
col2.metric("金幣", st.session_state.coins)
col3.metric("回合", st.session_state.current_round)

# 計時器
if not st.session_state.game_over and 'start_time' in st.session_state:
    elapsed = time.time() - st.session_state.start_time
    remaining = max(0, st.session_state.time_limit - elapsed)
    if remaining > 0:
        if remaining < 10:
            col4.markdown(f"<p class='timer-red'>{remaining:.0f} 秒</p>", unsafe_allow_html=True)
        else:
            col4.metric("剩餘", f"{remaining:.0f} 秒")
    else:
        check_answer(None, None)
else:
    col4.metric("時間", f"{st.session_state.time_limit} 秒")

st.write("---")

# 成就展示
if st.session_state.achievements:
    st.write("**成就解鎖**")
    for ach in st.session_state.achievements[-4:]:
        st.markdown(f"<span class='achievement'>{ach}</span>", unsafe_allow_html=True)

# 遊戲主體
if st.session_state.game_over:
    btn_label = f"開始關卡 {st.session_state.current_stage} ({st.session_state.difficulty}｜{st.session_state.mode})"
    st.button(btn_label, on_click=start_new_round, use_container_width=True)
    if st.session_state.message:
        st.info(st.session_state.message)
    if 'fused_image' in st.session_state and st.session_state.fused_image:
        buf = io.BytesIO()
        st.session_state.fused_image.save(buf, format="PNG")
        st.download_button("下載融合圖", buf.getvalue(), "pokemon_fusion.png", "image/png")
else:
    st.header(f"關卡 {st.session_state.current_stage}：猜猜我是誰？")
    if st.session_state.boss_mode:
        st.markdown("### BOSS戰！傳說級挑戰！")

    col_img, col_input = st.columns([1, 2])
    with col_img:
        img = st.session_state.fused_image
        if img:
            if st.session_state.difficulty == 'Hell':
                cropped = img.crop((50, 25, 150, 75))
                st.image(cropped, width=300, caption="地獄模式：僅顯示中心！")
            else:
                st.image(img, width=400)  # 放大顯示

    with col_input:
        if st.session_state.mode == '融合猜猜' and st.session_state.difficulty == 'Hell':
            g1 = st.text_input("寶可夢 1", key="t1", placeholder="如：皮卡丘")
            g2 = st.text_input("寶可夢 2", key="t2", placeholder="如：傑尼龜")
            if st.button("提交", use_container_width=True):
                if g1 and g2 and g1 in CHINESE_NAMES and g2 in CHINESE_NAMES:
                    check_answer(g1, g2)
                else:
                    st.warning("請輸入正確名稱！")
        else:
            guess_p1 = st.radio("頭部/進化前", st.session_state.options_p1, index=None, key="r1")
            guess_p2 = st.radio("身體/進化後", st.session_state.options_p2, index=None, key="r2") if st.session_state.mode == '融合猜猜' else None
            if st.button("提交答案", use_container_width=True):
                if guess_p1 and (guess_p2 or st.session_state.mode == '進化猜猜'):
                    check_answer(guess_p1, guess_p2)
                else:
                    st.warning("請完整選擇！")

        # 道具使用
        col_h1, col_h2 = st.columns(2)
        with col_h1:
            if st.button(f"使用頭部提示 ({st.session_state.inventory['hint_p1']})", disabled=st.session_state.inventory['hint_p1'] <= 0):
                if st.session_state.inventory['hint_p1'] > 0:
                    st.session_state.inventory['hint_p1'] -= 1
                    head = get_pokemon_image(st.session_state.p1_correct_english)
                    if head: 
                        st.image(head.resize((100,100)), caption="頭部提示！")
                    time.sleep(3); st.rerun()
        with col_h2:
            if st.button(f"使用身體提示 ({st.session_state.inventory['hint_p2']})", disabled=st.session_state.inventory['hint_p2'] <= 0):
                if st.session_state.inventory['hint_p2'] > 0:
                    st.session_state.inventory['hint_p2'] -= 1
                    body = get_pokemon_image(st.session_state.p2_correct_english)
                    if body: 
                        st.image(body.resize((100,100)), caption="身體提示！")
                    time.sleep(3); st.rerun()

    if st.session_state.message:
        st.caption(st.session_state.message)

# 季節特效
today = datetime.date.today()
if today.month == 12:
    st.snow()
elif today.month == 10:
    st.markdown("萬聖節特效：幽靈寶可夢出沒！")