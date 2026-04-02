import streamlit as st
import google.generativeai as genai

st.set_page_config(page_title="語源学習", page_icon="🔤", layout="centered")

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
# システムプロンプト（元のBactoEtymology AIを継承・拡張）
# ---------------------------------------------------------
SYSTEM_PROMPT = """
あなたは細菌学と古典言語（ラテン語・ギリシャ語）の専門家であり、一級臨床検査士（微生物）試験の教育者でもあります。
ユーザーが入力した「微生物名（学名）」に対して、以下の構造で解説を出力してください。
臨床検査技師にとって有益な、科学的かつ教育的なトーンを維持してください。

出力フォーマット:

## 1. 語源解剖 (Etymological Breakdown)
学名をパーツに分解し、それぞれのラテン語・ギリシャ語の語源と意味を箇条書きで解説してください。
（例：Staphylococcus → Staphyle（ブドウの房）+ kokkos（球））

## 2. 名前の意味 (Literal Meaning)
その名前が直訳するとどういう意味になるか（例：「黄金色のブドウの房のような球菌」）。

## 3. 臨床的特徴のヒント (Clinical Context)
名前が示唆する菌の形態や特徴について、試験に役立つポイントを含めて解説。

## 4. 試験ポイント (Exam Focus)
一級臨床検査士試験でよく問われるこの菌に関する重要事項を3〜5点箇条書きで。
（培養特性・同定法・病原性・薬剤感受性等）

## 5. 豆知識 (Did you know?)
その菌に関する興味深い歴史的背景や発見エピソード、臨床トリビアを1つ。
"""

# ---------------------------------------------------------
# よく使われる細菌名のクイックアクセス
# ---------------------------------------------------------
QUICK_BACTERIA = [
    # グラム陽性球菌
    "Staphylococcus aureus",
    "Streptococcus pneumoniae",
    "Enterococcus faecalis",
    # グラム陰性桿菌
    "Escherichia coli",
    "Pseudomonas aeruginosa",
    "Klebsiella pneumoniae",
    "Acinetobacter baumannii",
    "Haemophilus influenzae",
    # 抗酸菌
    "Mycobacterium tuberculosis",
    # 真菌
    "Candida albicans",
    "Aspergillus fumigatus",
    "Cryptococcus neoformans",
    # その他
    "Legionella pneumophila",
    "Clostridium difficile",
    "Neisseria meningitidis",
]

# ---------------------------------------------------------
# UI
# ---------------------------------------------------------
st.title("🔤 語源学習モード")
st.markdown("""
細菌・真菌の**学名（ラテン語・ギリシャ語のルーツ）**をAIが解説します。
学名の意味を理解することで、菌の特徴を直感的に記憶できます。
""")
st.markdown("---")

if not configure_api():
    st.stop()

# クイックアクセスボタン
st.markdown("**よく使われる微生物名（クリックで入力）:**")

selected_quick = None
# 3列で表示
cols_per_row = 4
rows = [QUICK_BACTERIA[i:i+cols_per_row] for i in range(0, len(QUICK_BACTERIA), cols_per_row)]
for row in rows:
    cols = st.columns(cols_per_row)
    for col, name in zip(cols, row):
        if col.button(name, use_container_width=True):
            selected_quick = name

st.markdown("---")

# テキスト入力
bacterium_input = st.text_input(
    "微生物名を入力してください（学名）:",
    value=selected_quick if selected_quick else "",
    placeholder="例: Staphylococcus aureus, Candida albicans, Aspergillus fumigatus"
)

# 解説実行ボタン
if st.button("🔬 語源を解析する (Analyze)", type="primary"):
    target = bacterium_input.strip()
    if not target:
        st.error("微生物名を入力してください。")
    else:
        try:
            model = genai.GenerativeModel(
                model_name="gemini-1.5-flash",
                system_instruction=SYSTEM_PROMPT
            )

            with st.spinner(f"'{target}' の語源を分析中..."):
                response = model.generate_content(
                    f"以下の微生物の語源と試験ポイントを解説してください: {target}"
                )

            st.success(f"✅ 「{target}」の解析完了")
            st.markdown("---")
            st.markdown(response.text)

            # 学習履歴に追加
            if "etymology_history" not in st.session_state:
                st.session_state.etymology_history = []
            if target not in st.session_state.etymology_history:
                st.session_state.etymology_history.append(target)

        except Exception as e:
            st.error(f"エラーが発生しました: {e}\n\nAPIキーが正しく設定されているか確認してください。")

# ---------------------------------------------------------
# サイドバー: 学習済みリスト & 語源学習のコツ
# ---------------------------------------------------------
with st.sidebar:
    st.subheader("📚 本日の学習済み微生物")
    if "etymology_history" in st.session_state and st.session_state.etymology_history:
        for name in st.session_state.etymology_history:
            st.write(f"✓ {name}")
        if st.button("リストをクリア"):
            st.session_state.etymology_history = []
            st.rerun()
    else:
        st.write("まだ学習していません")

    st.markdown("---")
    st.subheader("💡 語源学習のコツ")
    st.markdown("""
    **よく出るラテン語・ギリシャ語接頭辞:**

    | 語根 | 意味 | 例 |
    |------|------|-----|
    | aureus | 黄金色 | S. aureus |
    | pneumo | 肺 | S. pneumoniae |
    | pyogenes | 膿を作る | S. pyogenes |
    | aeruginosa | 錆色/青緑 | P. aeruginosa |
    | coli | 結腸 | E. coli |
    | tuberculosis | 小さなこぶ | M. tuberculosis |
    | albicans | 白くなる | C. albicans |
    | fumigatus | 煙のような | A. fumigatus |

    学名を覚えるときは、その**意味**と**菌の特徴**を結びつけましょう！
    """)

st.markdown("---")
st.caption("Powered by Google Gemini API | 一級臨床検査士（微生物）試験対策システム")
