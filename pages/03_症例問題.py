import streamlit as st
import google.generativeai as genai
import json
import re

st.set_page_config(page_title="症例問題", page_icon="🏥", layout="centered")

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
# 症例カテゴリ
# ---------------------------------------------------------
CASE_CATEGORIES = {
    "市中肺炎": "外来・入院患者の肺炎（S. pneumoniae・M. pneumoniae・Legionella等）",
    "尿路感染症": "膀胱炎・腎盂腎炎・カテーテル関連尿路感染（CAUTI）",
    "血流感染症": "菌血症・敗血症・カテーテル関連血流感染（CRBSI）",
    "髄膜炎": "細菌性・ウイルス性・真菌性髄膜炎の鑑別",
    "消化管感染症": "食中毒・腸炎・C. difficile感染症",
    "皮膚・軟部組織感染症": "蜂窩織炎・壊死性筋膜炎・術後創感染",
    "性感染症": "淋菌・クラミジア・梅毒・HIV",
    "免疫不全患者の感染症": "好中球減少症・HIV/AIDS・移植後患者の日和見感染",
    "院内感染アウトブレーク": "MRSA・VRE・CRE・MDRP等の院内集積",
    "輸入感染症": "マラリア・デング熱・腸チフス等",
}

CASE_PERSPECTIVES = [
    "臨床検査技師の視点で、最優先すべき検体採取と検査を考える",
    "グラム染色所見から鑑別すべき菌種を推定する",
    "薬剤感受性試験の結果解釈と抗菌薬選択への貢献を考える",
    "感染制御の観点から必要な対策を提案する",
]

# ---------------------------------------------------------
# セッション状態の初期化
# ---------------------------------------------------------
if "case_messages" not in st.session_state:
    st.session_state.case_messages = []
if "current_case" not in st.session_state:
    st.session_state.current_case = None
if "case_chat" not in st.session_state:
    st.session_state.case_chat = None
if "case_stage" not in st.session_state:
    st.session_state.case_stage = "select"  # select / active

# ---------------------------------------------------------
# 症例生成
# ---------------------------------------------------------
SYSTEM_PROMPT_CASE = """
あなたは一級臨床検査士（微生物）試験の症例問題指導専門家です。
臨床微生物学的な観点から、段階的な問題解決を通じて学習者を指導します。

【指導方針】
1. 臨床検査技師として何をすべきかという視点を常に維持する
2. 検体の採取・輸送・検査手順の適切さを重視する
3. グラム染色・培養・同定・薬剤感受性試験の流れを意識させる
4. 検査結果を臨床情報と統合して考察させる
5. 感染制御への貢献を意識させる
6. 学習者の回答に対して、正確で建設的なフィードバックを与える

回答は日本語で、専門的かつ教育的な内容にしてください。
重要なキーワードは**太字**で示してください。
"""

def generate_case(category: str, category_detail: str) -> str:
    prompt = f"""
以下の条件で一級臨床検査士（微生物）試験レベルの症例問題を作成してください。

【カテゴリ】{category}（{category_detail}）

【出力形式】
## 📋 症例提示

**患者背景:**
（年齢・性別・基礎疾患・現病歴を3〜5行で）

**バイタルサイン:**
（体温・血圧・脈拍・呼吸数・SpO2）

**身体所見:**
（主要な所見を箇条書きで）

**臨床検査所見（入院時）:**
（血算・生化学・CRP等の主要値）

**提出検体:**
（検体種類・採取状況）

---
**[Question 1]** この症例でグラム染色を実施したところ、〇〇の所見を認めました。この所見から考えられる原因微生物の上位3つを挙げ、それぞれの根拠を説明してください。

（グラム染色所見は具体的に記述してください）

---
症例は{category}に関連するものにし、実際の臨床現場で遭遇しうるリアルな内容にしてください。
"""

    model = genai.GenerativeModel(
        model_name="gemini-1.5-flash",
        system_instruction=SYSTEM_PROMPT_CASE
    )
    response = model.generate_content(prompt)
    return response.text

# ---------------------------------------------------------
# UI
# ---------------------------------------------------------
st.title("🏥 症例問題モード")
st.markdown("実際の臨床症例をもとに、微生物検査の思考プロセスを鍛えましょう。")
st.markdown("---")

if not configure_api():
    st.stop()

# 症例選択フェーズ
if st.session_state.case_stage == "select":
    st.subheader("症例カテゴリの選択")

    col1, col2 = st.columns(2)
    with col1:
        selected_category = st.selectbox(
            "🏷️ 感染症カテゴリ:",
            list(CASE_CATEGORIES.keys())
        )
    with col2:
        st.info(f"📌 {CASE_CATEGORIES[selected_category]}")

    st.markdown("### 学習フォーカス")
    focus = st.radio(
        "この症例で特に重点を置くポイント:",
        CASE_PERSPECTIVES
    )

    if st.button("🔬 症例を生成する", type="primary", use_container_width=True):
        with st.spinner(f"「{selected_category}」の症例を作成中...（少しお待ちください）"):
            case_text = generate_case(selected_category, CASE_CATEGORIES[selected_category])

        # チャットセッション開始
        model = genai.GenerativeModel(
            model_name="gemini-1.5-flash",
            system_instruction=SYSTEM_PROMPT_CASE
        )
        chat = model.start_chat(history=[])

        # 症例をコンテキストとして設定
        context_message = f"""
以下の症例が提示されました。学習者とインタラクティブに問題を解いていきます。
学習フォーカス: {focus}

症例内容:
{case_text}

学習者が回答を送ってきたら、適切なフィードバックと次の設問・解説を提供してください。
"""
        chat.send_message(context_message)

        st.session_state.current_case = case_text
        st.session_state.case_chat = chat
        st.session_state.case_messages = [{"role": "assistant", "content": case_text}]
        st.session_state.case_stage = "active"
        st.session_state.selected_category = selected_category
        st.rerun()

# 症例解答フェーズ
elif st.session_state.case_stage == "active":
    # ヘッダー
    col_h1, col_h2 = st.columns([3, 1])
    with col_h1:
        category = st.session_state.get("selected_category", "症例")
        st.subheader(f"🏥 {category}")
    with col_h2:
        if st.button("🔄 新しい症例へ", use_container_width=True):
            st.session_state.case_stage = "select"
            st.session_state.case_messages = []
            st.session_state.current_case = None
            st.session_state.case_chat = None
            st.rerun()

    st.markdown("---")

    # 学習のヒント
    with st.expander("💡 解答のヒント"):
        st.markdown("""
        **良い回答のポイント:**
        - グラム染色所見（陽性/陰性・形態・配列）から系統的に絞り込む
        - 臨床情報（宿主背景・発症様式・部位）と組み合わせて考える
        - 最も可能性が高い菌種から順に挙げる
        - 次にすべき検査（培養・同定・感受性試験）を提案する
        """)

    # メッセージ表示
    for msg in st.session_state.case_messages:
        if msg["role"] == "user":
            with st.chat_message("user"):
                st.write(msg["content"])
        else:
            with st.chat_message("assistant", avatar="🏥"):
                st.markdown(msg["content"])

    # クイックアクション
    st.markdown("**クイックアクション:**")
    cols = st.columns(4)
    quick_actions = [
        "次の設問に進む",
        "ヒントをください",
        "正解と解説を教えて",
        "この症例のまとめ",
    ]
    quick_action = None
    for col, action in zip(cols, quick_actions):
        if col.button(action, use_container_width=True):
            quick_action = action

    # ユーザー入力
    user_answer = st.chat_input("あなたの解答・考察を入力してください...")

    final_input = quick_action or user_answer

    if final_input and st.session_state.case_chat:
        st.session_state.case_messages.append({"role": "user", "content": final_input})

        with st.chat_message("user"):
            st.write(final_input)

        with st.chat_message("assistant", avatar="🏥"):
            with st.spinner("AIが評価・解説を生成中..."):
                response = st.session_state.case_chat.send_message(final_input)
            st.markdown(response.text)

        st.session_state.case_messages.append({"role": "assistant", "content": response.text})
        st.rerun()

# ---------------------------------------------------------
# サイドバー: 学習のコツ
# ---------------------------------------------------------
with st.sidebar:
    st.subheader("🎯 症例問題の解き方")
    st.markdown("""
    **Step 1: 患者背景を把握**
    - 年齢・性別・基礎疾患
    - 免疫状態（免疫抑制の有無）
    - 感染経路（市中 vs 院内）

    **Step 2: 部位と症状から推定**
    - 感染部位はどこか
    - 典型的な起因菌は何か
    - 非典型的原因は除外できるか

    **Step 3: 検体・検査の選択**
    - 最適な検体は何か
    - グラム染色で何を見るか
    - どの培地を使うか

    **Step 4: 結果の解釈**
    - 培養結果は臨床と合致するか
    - 薬剤感受性の臨床的意義
    - 報告の優先順位

    **Step 5: 感染制御への貢献**
    - 隔離・予防策は必要か
    - アウトブレークの可能性はあるか
    """)
