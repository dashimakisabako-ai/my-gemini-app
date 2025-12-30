import streamlit as st
import google.generativeai as genai
import os

# ---------------------------------------------------------
# 1. アプリの設定とデザイン（Clean Lab Aesthetic）
# ---------------------------------------------------------
st.set_page_config(
    page_title="BactoEtymology AI",
    page_icon="🧫",
    layout="centered"
)

# タイトルと説明
st.title("🧫 Bacterial Nomenclature AI")
st.markdown("""
細菌名の**語源（ラテン語・ギリシャ語のルーツ）**や意味をAIが解説します。
臨床検査技師や学生のための学習・実務サポートツールです。
""")

# ---------------------------------------------------------
# 2. AIの設定 (System Instruction)
# ---------------------------------------------------------
# あなたの構想に基づき、Geminiへの指示を詳細に定義しました
SYSTEM_PROMPT = """
あなたは細菌学と古典言語（ラテン語・ギリシャ語）の専門家です。
ユーザーが入力した「細菌名（学名）」に対して、以下の構造で解説を出力してください。
臨床検査技師にとって有益な、科学的かつ教育的なトーンを維持してください。

出力フォーマット:
## 1. 語源解剖 (Etymological Breakdown)
学名をパーツに分解し、それぞれのラテン語・ギリシャ語の語源と意味を箇条書きで解説してください。
（例：Staphylococcus -> Staphyle（ブドウの房）+ kokkos（球））

## 2. 名前の意味 (Literal Meaning)
その名前が直訳するとどういう意味になるか（例：「黄金色のブドウの房のような球菌」）。

## 3. 臨床的特徴のヒント (Clinical Context)
名前が示唆する菌の形態や特徴について簡潔に。

## 4. 豆知識 (Did you know?)
その菌に関する興味深い歴史的背景やトリビアを1つ。
"""

# APIキーの設定（Streamlit CloudのSecretsから読み込む設定）
# ローカルで動かす場合は、この行の代わりに os.environ["GEMINI_API_KEY"] = "あなたのキー" と書いても動きます
try:
    if "GEMINI_API_KEY" in st.secrets:
        genai.configure(api_key=st.secrets["GEMINI_API_KEY"])
    else:
        # ローカルテスト用（環境変数などが設定されていない場合）
        st.warning("APIキーが設定されていません。")
except Exception:
    pass # エラー処理は後段で行う

# ---------------------------------------------------------
# 3. ユーザーインターフェース
# ---------------------------------------------------------

# 検索バー
bacterium_name = st.text_input("細菌名を入力してください（例: Staphylococcus aureus, Pseudomonas aeruginosa）", "")

# 検索ボタン
if st.button("AI解説を実行 (Analyze)"):
    if not bacterium_name:
        st.error("細菌名を入力してください。")
    else:
        try:
            # モデルの準備
            model = genai.GenerativeModel(
                model_name="gemini-1.5-flash",
                system_instruction=SYSTEM_PROMPT
            )
            
            # 読み込み中の表示
            with st.spinner(f"'{bacterium_name}' の語源を分析中..."):
                response = model.generate_content(bacterium_name)
            
            # 結果の表示エリア
            st.success("分析完了")
            st.markdown("---")
            st.markdown(response.text)
            
        except Exception as e:
            st.error(f"エラーが発生しました: {e}\n\nAPIキーが正しく設定されているか確認してください。")

# ---------------------------------------------------------
# フッター
# ---------------------------------------------------------
st.markdown("---")
st.caption("Powered by Google Gemini API | Designed for Clinical Laboratory Scientists")
