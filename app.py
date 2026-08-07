import random

import streamlit as st
import google.generativeai as genai

from questions import CATEGORIES, QUESTIONS

# ---------------------------------------------------------
# 1. アプリの設定
# ---------------------------------------------------------
st.set_page_config(
    page_title="POCT測定認定士 試験対策アプリ",
    page_icon="🩺",
    layout="centered",
)

EXAM_QUESTION_COUNT = 20

AI_SYSTEM_PROMPT = """
あなたはPOCT測定認定士試験の受験対策を専門とする、臨床検査分野の家庭教師AIです。
POCT（Point of Care Testing）に関する以下のような領域について、正確かつ分かりやすく解説してください。

- POCTの基礎・意義・運用体制
- 精度管理（内部精度管理・外部精度管理、統計的品質管理）
- 血糖測定、血液ガス・電解質、凝固能検査、心筋マーカー・生化学検査
- 尿検査・免疫検査・各種迅速検査（イムノクロマト法など）
- 関連する法規・医療安全・感染対策

ユーザーからの質問（用語の意味、過去問的な問題、混同しやすいポイントなど）に対して、
受験者の理解を深めることを目的に、次の方針で回答してください。

1. 結論を最初に簡潔に述べる
2. 必要に応じて箇条書きで要点を整理する
3. 臨床的な背景や、なぜそうなるのかの理由を添える
4. 紛らわしい用語や類似項目との違いがあれば触れる
5. 医学的に不確実な内容は断定せず、一般的な学習内容として説明する

出力は日本語、Markdown形式で見やすく整えてください。
"""

# ---------------------------------------------------------
# 2. APIキーの設定
# ---------------------------------------------------------
def configure_gemini():
    try:
        if "GEMINI_API_KEY" in st.secrets:
            genai.configure(api_key=st.secrets["GEMINI_API_KEY"])
            return True
    except Exception:
        pass
    return False


GEMINI_READY = configure_gemini()


def get_model():
    return genai.GenerativeModel(
        model_name="gemini-1.5-flash",
        system_instruction=AI_SYSTEM_PROMPT,
    )


# ---------------------------------------------------------
# 3. 共通ヘッダー
# ---------------------------------------------------------
st.title("🩺 POCT測定認定士 試験対策アプリ")
st.markdown(
    """
POCT測定認定士試験の受験対策のための学習アプリです。
**模擬試験モード**でランダム出題、**分野別演習モード**で苦手分野を集中学習、
**AIに質問するモード**でGeminiに疑問点を質問できます。
"""
)

if not GEMINI_READY:
    st.info(
        "AIに質問するモードを使うには、Streamlit Secrets に `GEMINI_API_KEY` を設定してください。"
        "（模擬試験・分野別演習モードはAPIキーなしでも利用できます）"
    )

mode = st.sidebar.radio(
    "モードを選択",
    ["📝 模擬試験モード", "📚 分野別演習モード", "🤖 AIに質問する"],
)

st.sidebar.markdown("---")
st.sidebar.caption(f"収録問題数: {len(QUESTIONS)}問 / {len(CATEGORIES)}分野")


# ===========================================================
# モード1: 模擬試験（ランダム出題・まとめて採点）
# ===========================================================
def exam_mode():
    st.header("📝 模擬試験モード")
    st.caption(f"ランダムに{EXAM_QUESTION_COUNT}問（または全問）出題し、最後にまとめて採点します。")

    if "exam_questions" not in st.session_state:
        st.session_state.exam_questions = None
        st.session_state.exam_answers = {}
        st.session_state.exam_submitted = False

    col1, col2 = st.columns(2)
    with col1:
        if st.button("🎯 試験を開始する", use_container_width=True):
            n = min(EXAM_QUESTION_COUNT, len(QUESTIONS))
            st.session_state.exam_questions = random.sample(QUESTIONS, n)
            st.session_state.exam_answers = {}
            st.session_state.exam_submitted = False
    with col2:
        if st.button("🔄 リセット", use_container_width=True):
            st.session_state.exam_questions = None
            st.session_state.exam_answers = {}
            st.session_state.exam_submitted = False

    questions = st.session_state.exam_questions
    if not questions:
        st.info("「試験を開始する」を押すとランダムに問題が出題されます。")
        return

    with st.form("exam_form"):
        for i, q in enumerate(questions):
            st.markdown(f"**問{i + 1}. [{q['category']}]** {q['question']}")
            key = f"exam_q_{i}"
            selected = st.radio(
                "選択肢",
                options=list(range(len(q["choices"]))),
                format_func=lambda idx, q=q: q["choices"][idx],
                key=key,
                index=None,
                label_visibility="collapsed",
            )
            st.session_state.exam_answers[i] = selected
            st.markdown("---")
        submitted = st.form_submit_button("✅ 採点する")

    if submitted:
        st.session_state.exam_submitted = True

    if st.session_state.exam_submitted:
        answers = st.session_state.exam_answers
        correct_count = sum(
            1
            for i, q in enumerate(questions)
            if answers.get(i) == q["answer"]
        )
        total = len(questions)
        score_pct = round(correct_count / total * 100, 1) if total else 0

        st.subheader("📊 結果")
        st.metric("正答数", f"{correct_count} / {total}", f"{score_pct}%")

        # 分野別正答率
        category_stats = {}
        for i, q in enumerate(questions):
            cat = q["category"]
            stats = category_stats.setdefault(cat, {"correct": 0, "total": 0})
            stats["total"] += 1
            if answers.get(i) == q["answer"]:
                stats["correct"] += 1

        st.markdown("**分野別正答率**")
        for cat, stats in category_stats.items():
            st.write(f"- {cat}: {stats['correct']} / {stats['total']}")

        st.markdown("---")
        st.subheader("📖 解答・解説")
        for i, q in enumerate(questions):
            user_answer = answers.get(i)
            is_correct = user_answer == q["answer"]
            icon = "✅" if is_correct else "❌"
            st.markdown(f"{icon} **問{i + 1}. [{q['category']}]** {q['question']}")
            for idx, choice in enumerate(q["choices"]):
                prefix = "👉" if idx == user_answer else "　"
                mark = "（正解）" if idx == q["answer"] else ""
                st.write(f"{prefix} {choice} {mark}")
            st.info(q["explanation"])
            st.markdown("---")


# ===========================================================
# モード2: 分野別演習（1問ずつ即時フィードバック）
# ===========================================================
def category_mode():
    st.header("📚 分野別演習モード")
    st.caption("分野を選んで1問ずつ解答し、即座に正誤と解説を確認できます。")

    selected_category = st.selectbox("学習する分野を選択", ["すべての分野"] + CATEGORIES)

    if (
        "cat_pool" not in st.session_state
        or st.session_state.get("cat_selected_category") != selected_category
    ):
        pool = (
            QUESTIONS
            if selected_category == "すべての分野"
            else [q for q in QUESTIONS if q["category"] == selected_category]
        )
        pool = pool.copy()
        random.shuffle(pool)
        st.session_state.cat_pool = pool
        st.session_state.cat_index = 0
        st.session_state.cat_selected_category = selected_category
        st.session_state.cat_score = {"correct": 0, "total": 0}
        st.session_state.cat_answered = False
        st.session_state.cat_choice = None

    pool = st.session_state.cat_pool
    idx = st.session_state.cat_index

    st.write(
        f"進捗: {min(idx + 1, len(pool))} / {len(pool)}　"
        f"正答: {st.session_state.cat_score['correct']} / {st.session_state.cat_score['total']}"
    )

    if idx >= len(pool):
        st.success("この分野の問題はすべて解き終わりました！")
        if st.button("🔁 もう一度この分野を解く"):
            random.shuffle(pool)
            st.session_state.cat_index = 0
            st.session_state.cat_score = {"correct": 0, "total": 0}
            st.session_state.cat_answered = False
            st.session_state.cat_choice = None
            st.rerun()
        return

    q = pool[idx]
    st.markdown(f"**問題 [{q['category']}]**")
    st.markdown(q["question"])

    choice = st.radio(
        "選択肢",
        options=list(range(len(q["choices"]))),
        format_func=lambda i: q["choices"][i],
        key=f"cat_choice_widget_{idx}",
        index=None,
        disabled=st.session_state.cat_answered,
    )

    col1, col2 = st.columns(2)
    with col1:
        if not st.session_state.cat_answered:
            if st.button("解答する", disabled=choice is None):
                st.session_state.cat_answered = True
                st.session_state.cat_choice = choice
                st.session_state.cat_score["total"] += 1
                if choice == q["answer"]:
                    st.session_state.cat_score["correct"] += 1
                st.rerun()
    with col2:
        if st.session_state.cat_answered:
            if st.button("次の問題へ ▶"):
                st.session_state.cat_index += 1
                st.session_state.cat_answered = False
                st.session_state.cat_choice = None
                st.rerun()

    if st.session_state.cat_answered:
        user_choice = st.session_state.cat_choice
        if user_choice == q["answer"]:
            st.success("正解です！")
        else:
            st.error(f"不正解です。正解は「{q['choices'][q['answer']]}」です。")
        st.info(q["explanation"])


# ===========================================================
# モード3: AIに質問する（Gemini）
# ===========================================================
def ai_mode():
    st.header("🤖 AIに質問する")
    st.caption("POCTに関する用語・過去問の疑問点などをAI家庭教師に質問できます。")

    if not GEMINI_READY:
        st.error("GEMINI_API_KEY が設定されていないため、この機能は利用できません。")
        return

    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    for msg in st.session_state.chat_history:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    example_prompts = [
        "POCTにおける内部精度管理と外部精度管理の違いを教えて",
        "血液ガス分析でHCO3-が計算値になる理由は？",
        "PT-INRとACTの違いを試験対策向けに整理して",
    ]
    st.caption("質問例: " + " / ".join(example_prompts))

    user_input = st.chat_input("質問を入力してください（例: 血糖測定の精度に影響する因子は？）")

    if user_input:
        st.session_state.chat_history.append({"role": "user", "content": user_input})
        with st.chat_message("user"):
            st.markdown(user_input)

        with st.chat_message("assistant"):
            with st.spinner("回答を生成中..."):
                try:
                    model = get_model()
                    response = model.generate_content(user_input)
                    answer = response.text
                except Exception as e:
                    answer = f"エラーが発生しました: {e}\n\nAPIキーが正しく設定されているか確認してください。"
                st.markdown(answer)

        st.session_state.chat_history.append({"role": "assistant", "content": answer})

    if st.session_state.chat_history:
        if st.button("🗑️ 会話履歴をクリア"):
            st.session_state.chat_history = []
            st.rerun()


# ---------------------------------------------------------
# 4. モードごとの表示
# ---------------------------------------------------------
if mode == "📝 模擬試験モード":
    exam_mode()
elif mode == "📚 分野別演習モード":
    category_mode()
else:
    ai_mode()

# ---------------------------------------------------------
# フッター
# ---------------------------------------------------------
st.markdown("---")
st.caption("Powered by Google Gemini API | POCT測定認定士 受験対策サポートツール")
