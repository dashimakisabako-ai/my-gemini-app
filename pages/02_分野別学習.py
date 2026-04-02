import streamlit as st
import google.generativeai as genai

st.set_page_config(page_title="分野別学習", page_icon="🧬", layout="centered")

# ---------------------------------------------------------
# APIキー設定
# ---------------------------------------------------------
def configure_api():
    try:
        if "GEMINI_API_KEY" in st.secrets:
            genai.configure(api_key=st.secrets["GEMINI_API_KEY"])
            return True
    except Exception:
        pass
    st.error("⚠️ APIキーが設定されていません。Streamlit SecretsにGEMINI_API_KEYを設定してください。")
    return False

# ---------------------------------------------------------
# 分野別の学習コンテキスト
# ---------------------------------------------------------
TOPIC_CONTEXTS = {
    "細菌学総論": {
        "icon": "🔬",
        "description": "グラム染色・培養法・同定技術・滅菌消毒の原理",
        "key_points": [
            "グラム染色の原理と陽性・陰性の違い",
            "各種培地（血液寒天・チョコレート寒天・MacConkey等）の選択性",
            "滅菌（オートクレーブ・EOG・放射線）と消毒の違い",
            "MBL・MALDI-TOF MSによる迅速同定",
        ]
    },
    "グラム陽性球菌": {
        "icon": "🍇",
        "description": "Staphylococcus・Streptococcus・Enterococcusの鑑別と病原性",
        "key_points": [
            "コアグラーゼ試験によるS. aureusの同定",
            "溶血性（α・β・γ）とStreptococcusの分類",
            "MRSAの耐性機序（PBP2a・mecA遺伝子）",
            "VRE（バンコマイシン耐性腸球菌）の問題点",
        ]
    },
    "グラム陽性桿菌": {
        "icon": "🦠",
        "description": "Bacillus・Clostridium・Listeria・Corynebacteriumの特性",
        "key_points": [
            "芽胞形成菌（Bacillus・Clostridium）の熱抵抗性",
            "ボツリヌス毒素・破傷風毒素・ウェルシュ菌毒素の作用機序",
            "Listeriaの冷蔵庫内増殖と免疫不全患者への危険性",
            "Corynebacterium diphtheriae（ジフテリア菌）のトキシン産生",
        ]
    },
    "グラム陰性球菌": {
        "icon": "🟠",
        "description": "Neisseria meningitidis・N. gonorrhoeaeの鑑別と感染症",
        "key_points": [
            "髄膜炎菌と淋菌の培養条件（CO2要求性）",
            "オキシダーゼ試験陽性",
            "Thayer-Martin培地の組成と使用目的",
            "淋菌の薬剤耐性問題（CPDNG）",
        ]
    },
    "腸内細菌科": {
        "icon": "🦠",
        "description": "Enterobacteriaceae（E. coli・Salmonella・Shigella・Klebsiella等）",
        "key_points": [
            "TSI培地・SIM培地による生化学的鑑別",
            "O抗原・H抗原・K抗原の血清型分類",
            "ESBL（基質特異性拡張型β-ラクタマーゼ）産生菌",
            "カルバペネム耐性腸内細菌目細菌（CRE）",
        ]
    },
    "非発酵グラム陰性桿菌": {
        "icon": "💧",
        "description": "Pseudomonas・Acinetobacter・Stenotrophomonas",
        "key_points": [
            "Pseudomonas aeruginosaのマルチドラッグ耐性（MDRP）",
            "Acinetobacter baumannii（MDRAB）の医療環境での問題",
            "OF（酸化発酵）試験による発酵性の確認",
            "Stenotrophomonasの固有のトリメトプリム-スルファメトキサゾール感受性",
        ]
    },
    "その他のグラム陰性桿菌": {
        "icon": "🌊",
        "description": "Haemophilus・Brucella・Legionella・Vibrio・Campylobacter",
        "key_points": [
            "HaemophilusのX因子・V因子要求性",
            "Legionella pneumophilaの培養条件（BCYE培地）と尿中抗原検査",
            "Vibrio cholerae O1/O139のコレラ毒素",
            "Campylobacterの微好気培養条件と食中毒",
        ]
    },
    "抗酸菌": {
        "icon": "🫁",
        "description": "Mycobacterium tuberculosis・MAC・非結核性抗酸菌・迅速発育菌",
        "key_points": [
            "Ziehl-Neelsen染色・Auramine蛍光染色の原理",
            "小川培地・MGIT（液体培地）の長所・短所",
            "NTM（非結核性抗酸菌）の分類とRunyon分類",
            "INH・RIF・PZA・EMBの結核治療と耐性",
        ]
    },
    "スピロヘータ・その他": {
        "icon": "🌀",
        "description": "Treponema・Leptospira・Borrelia・Rickettsia・Chlamydia・Mycoplasma",
        "key_points": [
            "梅毒（T. pallidum）の非トレポネーマ試験・トレポネーマ試験",
            "ライム病（Borrelia burgdorferi）と媒介マダニ",
            "Leptospiraの黄疸出血性レプトスピラ症",
            "Chlamydia trachomatisのLGV・トラコーマ・性感染症",
        ]
    },
    "ウイルス学": {
        "icon": "💉",
        "description": "インフルエンザ・ヘルペス群・HIV・肝炎ウイルス・COVID-19",
        "key_points": [
            "RNA/DNAウイルスの分類と複製戦略",
            "インフルエンザのHA・NA抗原と型別",
            "HIV感染のCD4陽性T細胞への影響とAIDS定義疾患",
            "HBs抗原・HBc抗体・HBe抗原のマーカー解釈",
        ]
    },
    "真菌学": {
        "icon": "🍄",
        "description": "Candida・Aspergillus・Cryptococcus・皮膚糸状菌・接合菌",
        "key_points": [
            "カンジダ症（表在性・深在性）と宿主免疫状態",
            "アスペルギルスの分生子（コニジア）の形態",
            "クリプトコッカスのインド墨汁染色と髄膜炎",
            "Gロカン・ガラクトマンナン検査の意義",
        ]
    },
    "寄生虫学": {
        "icon": "🪱",
        "description": "マラリア・トキソプラズマ・赤痢アメーバ・回虫・条虫・吸虫",
        "key_points": [
            "マラリア4種の鑑別（Plasmodium falciparum等）と検査法",
            "トキソプラズマの先天性感染と免疫不全者への影響",
            "虫卵の形態的特徴による鑑別",
            "寄生虫検査法（直接塗抹・集卵法・血清学的検査）",
        ]
    },
    "薬剤感受性試験": {
        "icon": "💊",
        "description": "MIC・ディスク拡散法・主要耐性機序・判定基準",
        "key_points": [
            "微量液体希釈法によるMIC測定の原理",
            "CLSIブレークポイントの解釈（感性S・中間I・耐性R）",
            "β-ラクタマーゼの種類（TEM・SHV・CTX-M・KPC・NDM）",
            "MRSAスクリーニング（オキサシリン・セフォキシチン）",
        ]
    },
    "感染制御": {
        "icon": "🛡️",
        "description": "標準予防策・経路別予防策・アウトブレーク対応・AMR対策",
        "key_points": [
            "標準予防策の6要素（手指衛生・PPE等）",
            "接触・飛沫・空気感染予防策の適応微生物",
            "アウトブレーク調査の手順と疫学的解析",
            "抗菌薬適正使用支援プログラム（ASP）",
        ]
    },
    "分子診断法": {
        "icon": "🧬",
        "description": "PCR・LAMP・MALDI-TOF MS・次世代シーケンシング",
        "key_points": [
            "リアルタイムPCR（定量PCR）の原理と感度・特異度",
            "LAMP法の等温増幅の特徴とPOCTへの応用",
            "MALDI-TOF MSによる迅速菌種同定の原理",
            "全ゲノムシーケンシング（WGS）による耐性遺伝子解析と疫学調査",
        ]
    },
}

# ---------------------------------------------------------
# セッション状態の初期化
# ---------------------------------------------------------
if "study_messages" not in st.session_state:
    st.session_state.study_messages = []
if "study_topic" not in st.session_state:
    st.session_state.study_topic = None
if "study_chat" not in st.session_state:
    st.session_state.study_chat = None

# ---------------------------------------------------------
# AIチュートリアルのシステムプロンプト
# ---------------------------------------------------------
def get_system_prompt(topic: str, topic_info: dict) -> str:
    key_points_text = "\n".join(f"- {kp}" for kp in topic_info["key_points"])
    return f"""
あなたは一級臨床検査士（微生物）試験の専門家教師です。
現在のセッションでは「{topic}」（{topic_info["description"]}）を指導しています。

【教育方針】
1. 臨床検査士の実務と試験に直結した説明をする
2. 重要語句は**太字**でハイライトする
3. 表や箇条書きで情報を整理する
4. 記憶の定着を助ける語呂合わせや臨床エピソードを活用する
5. 質問には深く答えつつ、関連する試験頻出ポイントも補足する
6. 正確な情報のみを提供し、不明点は明確に示す

【この分野の重要学習ポイント】
{key_points_text}

学習者のレベルに合わせて、基礎から応用まで丁寧に説明してください。
日本語で回答してください。
"""

# ---------------------------------------------------------
# UI
# ---------------------------------------------------------
st.title("🧬 分野別学習モード")
st.markdown("AIチューターと対話しながら、各分野を深く理解しましょう。")
st.markdown("---")

if not configure_api():
    st.stop()

# 分野選択
col1, col2 = st.columns([2, 1])
with col1:
    topic_names = list(TOPIC_CONTEXTS.keys())
    selected_topic = st.selectbox("📚 学習する分野を選択:", topic_names)

with col2:
    st.markdown("<br>", unsafe_allow_html=True)
    start_btn = st.button("🚀 学習開始", type="primary", use_container_width=True)

topic_info = TOPIC_CONTEXTS[selected_topic]

# 分野情報カード
with st.expander(f"{topic_info['icon']} {selected_topic} - 学習ポイント", expanded=True):
    st.markdown(f"**{topic_info['description']}**")
    st.markdown("**重要学習ポイント:**")
    for kp in topic_info["key_points"]:
        st.markdown(f"- {kp}")

# 分野変更または開始時にチャットをリセット
if start_btn or st.session_state.study_topic != selected_topic:
    st.session_state.study_topic = selected_topic
    st.session_state.study_messages = []

    # Geminiチャットセッションを初期化
    model = genai.GenerativeModel(
        model_name="gemini-1.5-flash",
        system_instruction=get_system_prompt(selected_topic, topic_info)
    )
    st.session_state.study_chat = model.start_chat(history=[])

    # ウェルカムメッセージを生成
    with st.spinner(f"「{selected_topic}」の学習を準備中..."):
        welcome_prompt = f"「{selected_topic}」の学習を始めましょう。この分野の全体像と最も重要な試験ポイントを、わかりやすく説明してください。"
        response = st.session_state.study_chat.send_message(welcome_prompt)
        st.session_state.study_messages = [
            {"role": "assistant", "content": response.text}
        ]
    st.rerun()

st.markdown("---")

# クイックアクセスボタン
st.markdown("**よく使う質問:**")
quick_questions = [
    "この分野の試験頻出ポイントをまとめて",
    "重要な鑑別のポイントを教えて",
    "臨床での実際の検査手順は？",
    "覚えやすいゴロや記憶法はある？",
    "この分野で間違えやすい問題は？",
]
cols = st.columns(len(quick_questions))
quick_input = None
for col, q in zip(cols, quick_questions):
    if col.button(q, use_container_width=True):
        quick_input = q

# チャット履歴の表示
for msg in st.session_state.study_messages:
    if msg["role"] == "user":
        with st.chat_message("user"):
            st.write(msg["content"])
    else:
        with st.chat_message("assistant", avatar="🧬"):
            st.markdown(msg["content"])

# 入力フォーム
user_input = st.chat_input("質問を入力してください（例: MRSAとMSSAの違いは？）")

# クイックアクセスまたは入力処理
final_input = quick_input or user_input

if final_input and st.session_state.study_chat:
    st.session_state.study_messages.append({"role": "user", "content": final_input})

    with st.chat_message("user"):
        st.write(final_input)

    with st.chat_message("assistant", avatar="🧬"):
        with st.spinner("AIが考えています..."):
            response = st.session_state.study_chat.send_message(final_input)
        st.markdown(response.text)

    st.session_state.study_messages.append({"role": "assistant", "content": response.text})
    st.rerun()

elif not st.session_state.study_messages:
    st.info("⬆️ 分野を選択して「学習開始」ボタンを押してください")
