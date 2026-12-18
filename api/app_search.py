import streamlit as st
import requests
from contents.view_image import show_image
from contents.def_param import LOCALHOST

##################################################################
# 検索画面
##################################################################

# セッション状態の初期化
if "search_result" not in st.session_state:
    st.session_state.search_result = None

st.set_page_config(page_title="Image Search ", layout="wide")
# main
def create_widgets():
    # ラジオボタン（セッションに状態を保持）
    cate = st.radio('カテゴリを選択', ['お寺', '神社'], horizontal=True)
    st.session_state.cate = cate

    # 項目ごとの定義（ラベルとキャプションの切り替え）
    widgets_data = {
        'お寺': {
            'title_name': {'label': '寺名', 'caption': '例: 増上寺'},
            'sect': {'label': '宗派', 'caption': '例: 天台宗、浄土宗'},
            'symbol': {'label': '本尊', 'caption': '例: 釈迦如来、阿弥陀如来'},
            'place': {'label': '住所', 'caption': '例： 東京都、文京区'},
            'year': {'label': '訪問年', 'caption': '例: 2026'}
        },
        '神社': {
            'title_name': {'label': '神社名', 'caption': '例: 神田明神'},
            'sect': {'label': '信仰', 'caption': '例: 稲荷信仰、八幡信仰'},
            'symbol': {'label': '祭神', 'caption': '例: 天照大神、大国主命'},
            'place': {'label': '住所', 'caption': '例： 東京都、文京区'},
            'year': {'label': '訪問年', 'caption': '例: 2026'}
        }
    }

    input_data = widgets_data[cate]

    # 入力変更時のコールバック関数（他をクリア＋古い検索結果もクリア）
    def _text_change(changed_key):
        for key in input_data.keys():
            if key != changed_key:
                st.session_state[key] = ""
        # 新しいが入力があったら、古い検索結果をクリア
        st.session_state.search_result = None

    # ウィジェット生成
    for key, info in input_data.items():
        st.caption(info['caption'])
        st.text_input(f"{info['label']}で検索", key=key, on_change=_text_change, args=(key,))

    # 検索実行ボタン
    if st.button("検索", type="primary"):
        search_data = {
            "category": 1 if cate == 'お寺' else 2,
            "col": None,
            "search_word": None
        }
        # テクストボックスのキーを取得
        for key in input_data.keys():
            val = st.session_state.get(key, "")
            # テキストが空欄でなければ
            if val != "":
                search_data["col"] = key
                search_data["search_word"] = val
                break 

        # 検索処理を実行してセッションにデータを保存
        if search_data["col"] is not None:
            try:
                # 'http://127.0.0.1:8000/search'
                url = f'{LOCALHOST}/search'
                res = requests.post(url, json=search_data)
                st.session_state.search_result = res.json()
            except Exception as e:
                st.error(f"通信エラー: {e}")
                st.session_state.search_result = None
    else:
        st.warning("検索ワードを入力してください。")
        
    # 共通化した描画処理を呼び出す
    show_image(st.session_state.search_result)

create_widgets()