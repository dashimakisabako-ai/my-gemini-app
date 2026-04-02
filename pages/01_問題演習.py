import streamlit as st
import google.generativeai as genai
import json
import re

st.set_page_config(page_title="問題演習", page_icon="📝", layout="centered")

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
# 出題分野リスト
# ---------------------------------------------------------
TOPICS = {
    "細菌学総論": "グラム染色・培養法・同定・滅菌消毒",
    "グラム陽性球菌": "Staphylococcus・Streptococcus・Enterococcus",
    "グラム陽性桿菌": "Bacillus・Clostridium・Listeria・Corynebacterium",
    "グラム陰性球菌": "Neisseria meningitidis・N. gonorrhoeae",
    "腸内細菌科": "Escherichia・Salmonella・Shigella・Klebsiella・Proteus",
    "非発酵グラム陰性桿菌": "Pseudomonas・Acinetobacter・Stenotrophomonas",
    "その他のグラム陰性桿菌": "Haemophilus・Brucella・Legionella・Vibrio",
    "抗酸菌": "Mycobacterium tuberculosis・MAC・迅速発育菌",
    "スピロヘータ・その他": "Treponema・Leptospira・Borrelia・Rickettsia・Chlamydia",
    "ウイルス学": "インフルエンザ・ヘルペス群・HIV・肝炎ウイルス・COVID-19",
    "真菌学": "Candida・Aspergillus・Cryptococcus・皮膚糸状菌・接合菌",
    "寄生虫学": "マラリア・トキソプラズマ・赤痢アメーバ・回虫・条虫",
    "薬剤感受性試験": "MIC・ディスク拡散法・MRSA・ESBL・カルバペネム耐性",
    "感染制御": "標準予防策・経路別予防策・アウトブレーク対応・AMR対策",
    "分子診断法": "PCR・LAMP・MALDI-TOF MS・次世代シーケンシング・メタゲノム",
}

DIFFICULTY = {"基礎": "basic", "標準": "intermediate", "応用": "advanced"}

# ---------------------------------------------------------
# セッション状態の初期化
# ---------------------------------------------------------
if "quiz_history" not in st.session_state:
    st.session_state.quiz_history = []
if "current_question" not in st.session_state:
    st.session_state.current_question = None
if "answered" not in st.session_state:
    st.session_state.answered = False
if "selected_answer" not in st.session_state:
    st.session_state.selected_answer = None

# ---------------------------------------------------------
# AI問題生成
# ---------------------------------------------------------
def generate_question(topic: str, topic_detail: str, difficulty: str) -> dict | None:
    difficulty_jp = {"basic": "基礎レベル（臨床検査技師国家試験相当）",
                     "intermediate": "標準レベル（一級臨床検査士二次試験相当）",
                     "advanced": "応用レベル（一級臨床検査士試験最高難度）"}

    prompt = f"""
あなたは一級臨床検査士（微生物）試験の専門的な問題作成者です。
以下の条件で試験問題を1問作成してください。

【出題分野】{topic}（{topic_detail}）
【難易度】{difficulty_jp[difficulty]}

【出力形式】必ず以下のJSON形式のみで出力してください。余分なテキストは不要です。
{{
  "question": "問題文（具体的で臨床に即した内容）",
  "choices": [
    "A. 選択肢1",
    "B. 選択肢2",
    "C. 選択肢3",
    "D. 選択肢4"
  ],
  "correct": "A",
  "explanation": "正解の理由と各選択肢の解説（200字程度）。重要なキーワードは**太字**で示すこと。"
}}

【作成基準】
- 実際の臨床現場や検査室で遭遇する状況を反映させる
- 単純な暗記でなく、理解・応用を問う問題を優先する
- 選択肢は紛らわしい内容を含め、思考を要する問題にする
- 正解は必ずA〜Dのいずれか1つにする
"""

    try:
        model = genai.GenerativeModel(model_name="gemini-1.5-flash")
        response = model.generate_content(prompt)
        text = response.text.strip()

        # JSON部分を抽出
        json_match = re.search(r'\{[\s\S]*\}', text)
        if json_match:
            data = json.loads(json_match.group())
            # バリデーション
            required_keys = ["question", "choices", "correct", "explanation"]
            if all(k in data for k in required_keys) and len(data["choices"]) == 4:
                return data
    except Exception as e:
        st.error(f"問題生成エラー: {e}")
    return None

# ---------------------------------------------------------
# UI
# ---------------------------------------------------------
st.title("📝 問題演習モード")
st.markdown("AIが分野・難易度に応じた試験問題を自動生成します。")
st.markdown("---")

if not configure_api():
    st.stop()

# 設定パネル
with st.container():
    col1, col2 = st.columns(2)
    with col1:
        selected_topic = st.selectbox("📚 出題分野", list(TOPICS.keys()))
    with col2:
        selected_diff = st.selectbox("🎯 難易度", list(DIFFICULTY.keys()))

col_btn1, col_btn2 = st.columns([1, 4])
with col_btn1:
    generate_btn = st.button("🎲 問題を生成", type="primary", use_container_width=True)

if generate_btn:
    with st.spinner("AIが問題を生成中..."):
        q = generate_question(
            selected_topic,
            TOPICS[selected_topic],
            DIFFICULTY[selected_diff]
        )
    if q:
        st.session_state.current_question = q
        st.session_state.answered = False
        st.session_state.selected_answer = None

st.markdown("---")

# 問題表示
if st.session_state.current_question:
    q = st.session_state.current_question

    st.markdown(f"**🏷️ 分野:** {selected_topic}　**⚡ 難易度:** {selected_diff}")
    st.markdown("### 問題")

    # 問題文をボックスで表示
    st.info(q["question"])

    # 選択肢
    if not st.session_state.answered:
        choice_labels = [c.split(". ", 1)[0] if ". " in c else c[0] for c in q["choices"]]
        choice_texts = [c.split(". ", 1)[1] if ". " in c else c[2:] for c in q["choices"]]

        selected = st.radio(
            "解答を選んでください:",
            options=q["choices"],
            key="answer_radio"
        )

        if st.button("✅ 解答する", type="primary"):
            st.session_state.selected_answer = selected
            st.session_state.answered = True

            # 正誤判定
            selected_letter = selected.split(".")[0].strip()
            is_correct = (selected_letter == q["correct"].strip())

            # 進捗に記録
            st.session_state.quiz_history.append({
                "topic": selected_topic,
                "correct": is_correct,
                "difficulty": selected_diff
            })
            st.rerun()

    else:
        # 解答済み表示
        selected_letter = st.session_state.selected_answer.split(".")[0].strip()
        is_correct = (selected_letter == q["correct"].strip())

        # 各選択肢の表示
        for choice in q["choices"]:
            letter = choice.split(".")[0].strip()
            if letter == q["correct"].strip():
                st.success(f"✅ {choice}（正解）")
            elif letter == selected_letter and not is_correct:
                st.error(f"❌ {choice}（あなたの解答）")
            else:
                st.write(f"　　{choice}")

        # 結果表示
        if is_correct:
            st.success("## 🎉 正解！")
        else:
            st.error(f"## ❌ 不正解　正解は **{q['correct']}**")

        # 解説
        with st.expander("📖 解説を見る", expanded=True):
            st.markdown(q["explanation"])

        # 次の問題
        if st.button("➡️ 次の問題へ", type="primary"):
            st.session_state.current_question = None
            st.session_state.answered = False
            st.session_state.selected_answer = None
            st.rerun()

else:
    st.markdown("""
    <div style="text-align:center; color:#888; padding: 40px;">
        ⬆️ 分野と難易度を選択して「問題を生成」ボタンを押してください
    </div>
    """, unsafe_allow_html=True)

# ---------------------------------------------------------
# サイドバー: セッション成績
# ---------------------------------------------------------
with st.sidebar:
    st.subheader("📊 本セッションの成績")
    history = st.session_state.quiz_history
    if history:
        total = len(history)
        correct = sum(1 for h in history if h["correct"])
        st.metric("正答率", f"{correct/total*100:.1f}%", f"{correct}/{total}問")

        st.markdown("**分野別:**")
        topic_stats = {}
        for h in history:
            t = h["topic"]
            if t not in topic_stats:
                topic_stats[t] = [0, 0]
            topic_stats[t][0] += 1
            if h["correct"]:
                topic_stats[t][1] += 1

        for topic, (tot, cor) in topic_stats.items():
            icon = "🟢" if cor/tot >= 0.7 else ("🟡" if cor/tot >= 0.5 else "🔴")
            st.write(f"{icon} {topic[:8]}…: {cor}/{tot}")
    else:
        st.write("まだ問題を解いていません")
