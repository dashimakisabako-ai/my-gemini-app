import streamlit as st

# ---------------------------------------------------------
# ページ設定
# ---------------------------------------------------------
st.set_page_config(
    page_title="一級臨床検査士（微生物）試験対策",
    page_icon="🔬",
    layout="wide"
)

# ---------------------------------------------------------
# セッション状態の初期化（全ページ共通）
# ---------------------------------------------------------
if "quiz_history" not in st.session_state:
    st.session_state.quiz_history = []  # {"topic": str, "correct": bool}

# ---------------------------------------------------------
# ホームページ
# ---------------------------------------------------------
st.title("🔬 一級臨床検査士（微生物）試験対策システム")
st.markdown("""
**Gemini AI**を活用した、一級臨床検査士（微生物）国家試験合格のための総合学習プラットフォームです。
""")

st.markdown("---")

# ---------------------------------------------------------
# 学習進捗サマリー
# ---------------------------------------------------------
st.subheader("📊 本日の学習進捗")

history = st.session_state.quiz_history
total = len(history)
correct = sum(1 for h in history if h["correct"])

col1, col2, col3 = st.columns(3)
with col1:
    st.metric("回答済み問題数", f"{total} 問")
with col2:
    st.metric("正答数", f"{correct} 問")
with col3:
    rate = f"{correct/total*100:.1f}%" if total > 0 else "－"
    st.metric("正答率", rate)

if total > 0:
    # 分野別正答率
    topic_stats = {}
    for h in history:
        t = h["topic"]
        if t not in topic_stats:
            topic_stats[t] = {"total": 0, "correct": 0}
        topic_stats[t]["total"] += 1
        if h["correct"]:
            topic_stats[t]["correct"] += 1

    st.markdown("**分野別成績:**")
    for topic, stats in topic_stats.items():
        rate_val = stats["correct"] / stats["total"] * 100
        bar_color = "🟢" if rate_val >= 70 else ("🟡" if rate_val >= 50 else "🔴")
        st.write(f"{bar_color} {topic}: {stats['correct']}/{stats['total']} 問正解 ({rate_val:.0f}%)")

    if st.button("進捗をリセット"):
        st.session_state.quiz_history = []
        st.rerun()

st.markdown("---")

# ---------------------------------------------------------
# 機能一覧
# ---------------------------------------------------------
st.subheader("📚 学習メニュー")

col_a, col_b = st.columns(2)

with col_a:
    st.markdown("""
    ### 📝 問題演習モード
    AIが分野別の四択問題を自動生成します。解答後に詳細な解説が表示されます。
    スコアが蓄積され、弱点分野を把握できます。

    **→ サイドバーから「問題演習」を選択**

    ---

    ### 🧬 分野別学習モード
    各分野の重要事項をAIが解説します。
    「MRSA耐性機序を説明して」「ESBL産生菌の臨床的意義は？」など、
    自由に質問できるAIチュータリングです。

    **→ サイドバーから「分野別学習」を選択**
    """)

with col_b:
    st.markdown("""
    ### 🏥 症例問題モード
    実際の臨床像を提示し、原因微生物の推定・検査計画・治療方針を
    AIと対話しながら考察します。

    **→ サイドバーから「症例問題」を選択**

    ---

    ### 🔤 語源学習モード
    細菌の学名（ラテン語・ギリシャ語）の語源を解説します。
    学名の意味を理解することで記憶の定着を助けます。

    **→ サイドバーから「語源学習」を選択**
    """)

st.markdown("---")

# ---------------------------------------------------------
# 試験概要
# ---------------------------------------------------------
with st.expander("📋 一級臨床検査士（微生物）試験について"):
    st.markdown("""
    ### 試験概要
    - **主催**: 日本臨床検査同学院
    - **受験資格**: 二級臨床検査士（微生物）取得者
    - **試験形式**: 筆記試験（選択問題・記述問題）+ 実技試験

    ### 主要出題分野
    | 分野 | 主な内容 |
    |------|---------|
    | 細菌学総論 | グラム染色、培養・同定法、滅菌・消毒 |
    | グラム陽性菌 | Staphylococcus, Streptococcus, Enterococcus, Bacillus, Clostridium |
    | グラム陰性菌 | 腸内細菌科、Pseudomonas, Haemophilus, Neisseria |
    | 抗酸菌 | Mycobacterium tuberculosis, MAC, 迅速発育菌 |
    | ウイルス学 | インフルエンザ、ヘルペス群、HIV、肝炎ウイルス |
    | 真菌学 | Candida, Aspergillus, Cryptococcus, 皮膚糸状菌 |
    | 寄生虫学 | 原虫（マラリア、トキソプラズマ）、蠕虫 |
    | 薬剤感受性 | MIC、ディスク法、MRSA・ESBL・カルバペネム耐性 |
    | 感染制御 | 標準予防策、経路別予防策、アウトブレーク対応 |
    | 分子診断 | PCR、LAMP、MALDI-TOF MS、次世代シーケンシング |

    ### 合格のポイント
    1. **基礎固め**: グラム染色・培養特性・生化学的性状の確実な習得
    2. **耐性機序**: 主要な薬剤耐性機序（β-ラクタマーゼ、修飾酵素等）の理解
    3. **臨床との連携**: 検査結果の臨床的意義と感染症診療への応用
    4. **最新情報**: 新興・再興感染症、薬剤耐性菌の動向
    """)

st.markdown("---")
st.caption("Powered by Google Gemini API | 一級臨床検査士（微生物）試験対策システム v1.0")
