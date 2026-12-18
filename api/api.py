from fastapi import FastAPI
import uvicorn
from pydantic import BaseModel
from typing import Union
from contents.dbc_search import search_image, search_year_image, search_symbol_image
from contents.dbc_chart import get_category_count, get_month_count, get_image_sect, get_image_month
from contents.dbc_list import get_list
from contents.variation import hotoke_name_list, kami_name_list

app = FastAPI()

####################################################
# リスト表示用（app_list.py）
# return list ＳＱＬの結果
####################################################
@app.get("/list")
def get_image_data() -> list:
    result = get_list()
    # FastAPIは辞書やリスト、タプルを自動的にJSONに変換
    return result  

####################################################
# 円グラフ（app_chart_pi.py）
# param category int お寺 or 神社
# param  sect [str| None] 宗派/信仰 or None
# return list (category, sect) or (category)
####################################################
class ChartPi(BaseModel):
    category : int
    sect : Union[str, None]

@app.post("/chart/pi/")
def get_chart_data(data : ChartPi) -> list:
    category = data.category
    sect = data.sect
    if sect != None:
        # 円グラフクリックで表示するデータを取得
        result = get_image_sect(category, sect)
    else:
        # 円グラフ表示
        result = get_category_count(category)
    return result

####################################################
# 棒グラフ（app_chart_bar.py）
# param category int お寺 or 神社
# param  month [str| None] 月 or None
# return list (category, month) or (category)
####################################################
class ChartBar(BaseModel):
    category : int
    month : Union[str, None]

@app.post("/chart/bar/")
def get_chart_data(data : ChartBar) -> list:
    category = data.category
    month = data.month
    if month != None:
        # 棒グラフクリックで表示するデータを取得
        result = get_image_month(category, month)
    else: 
        # 棒グラフ表示   
        result = get_month_count(category)
    return result

####################################################
# データ検索（app_search.py）
# param category int お寺 or 神社
# pram str (col) 検索するカラム
# pram str (search_word) 検索文字列
# return list ＳＱＬの結果
####################################################
# Streamlitから送られてくるデータの構造を定義
class SearchData(BaseModel):
    category: int
    col: str | None = None          # 入力がない場合はNone
    search_word: str | None = None  # 入力がない場合はNone

@app.post("/search")
def search_data(data: SearchData) -> list:
    # 送られてきたデータを変数に展開
    category = data.category
    col = data.col
    search_word = data.search_word

    # 何も入力されずに検索ボタンが押された場合
    if not col or not search_word:
        return [{"message": "検索ワードを入力してください"}]

    # カラム名（col）によってSQL（関数）を分岐
    if col == 'year':
        # 訪問年の場合のSQL処理を呼び出す
        result = search_year_image(category, search_word)
    elif col == 'symbol':
        if category == 1:
            # 本尊の場合
            word_list= hotoke_name_list(search_word)
        else:
            # 神様の場合
            word_list= kami_name_list(search_word)
        result = search_symbol_image(word_list)
    else:    
        # それ以外（name, sect, place）の場合のSQL処理を呼び出す
        result = search_image(category, col, search_word)
    # データベースエラー等で result が None の場合は空リストを返す
    # return result if result is not None else []
    return result

if __name__ == '__main__':
    uvicorn.run('api:app', host='127.0.0.1', port=8000, reload=True)
    
#uv run api/main_api.py     
