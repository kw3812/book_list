# 御朱印データの検索・視覚化

御朱印データベースを用いて、データ検索とグラフ表示のベースを作る。  
Streamlitをクライアント、APIをFastAPI、DBをMysqlで作成する。  

## 開発環境  

* Windows11  
* xammp 3.2.4  
* Apache 2.4.46  
* MYSQL 15.1  
* Python 3.10  

## データベース構成  

file_table（御朱印データ）  

| field       | type         | etc                                             | 備考                          |
| ----------- | ------------ | ----------------------------------------------- | --------------------------- |
| id          | int          | auto_increment                                  |                             |
| title_name  | varchar(140) |                                                 | ファイルタイトル                    |
| file_name   | varchar(255) |                                                 | 元のファイルネーム                   |
| file_path   | varchar(255) |                                                 | タイムスタンプを付与したパス名             |
| place       | varchar(100) |                                                 | 住所                          |
| visit       | DATE         |                                                 | 訪問日、取得日                     |
| sect        | varchar(30)  |                                                 | 宗派、系列                       |
| bookno      | int(11)      |                                                 | 御朱印帳のNO（book_tableと結合）      |
| category    | int(11)      |                                                 | 寺院or神社（1or2）                |
| memo        | varchar(255) |                                                 | めも                          |
| user_id     | varchar(255) |                                                 | ユーザーID（user_table emailと結合） |
| insert_time | DATETIME     | current_timestamp()                             | アップロード日時                    |
| update_time | DATETIME     | current_timestamp() on update current_timestamp | 更新日時                        |

## ファイル構成(apiフォルダ)  

* main.py(ページルーティング)  
* api.py（API）  

contentsファルダ

* def_param(初期パラメーター)  
* env.py(ＤＢ接続情報)  
* dbc_connect.py(ＤＢ接続)  
* dbc_list.py(リスト表示用SQL)  
* dbc_search.py(検索用SQL)
* dbc_chart.py(チャート用SQL)  
* app_list.py（テーブル表示ページ）
* app_search.py（データ検索ページ）
* app_chart_bar.py（棒グラフ描画ページ）  
* app_chart_pi.py（円グラフ描画ページ）  
* pl_chart.py（グラフ作成）  
* variation.py(本尊/祭神検索用の表記揺れ対策)  
* view_image.py(画像の表示と詳細ダイアログ)  

## 機能  

1. リストテーブル表示（列クリックで詳細ダイアログ）  
1. 各項目でのデータ検索（検索データの画像表示。寺社名クリックで詳細ダイアログ）  
1. 月別棒グラフ（クリックで画像表示、詳細ダイアログ）  
1. 宗派/信仰別円グラフ（クリックで画像表示、詳細ダイアログ）  

## 寺社名検索（@app.get）  

データを一覧表示にし、クリックしたデータを、ダイアログで画像と表示  
例） 寺社名・宗派・本尊・住所・訪問日・画像パス  
app_list → api → dbc_list → api → app_list  
データ選択（クリック）  
app_list →view_image → app_list  

## データ検索（@app.post）  

各項目別のテキストボックに入力しデータ検索  
APIで項目ごとに、呼び出すＳＱＬを分岐  

1. 年で抽出 　
・ラジオボタンで、お寺か神社かを選択  
例） 2026など
app_search → api → dbc_search → api → app_search → view_image  
1. 本尊/神様で検索  
・ラジオボタンで、お寺か神社かを選択  
・表記揺れ（variation）に力技で対応  
例） param：釈迦如来 return ['釈迦如来', '釈迦牟尼如来', '釈迦牟尼佛', '釈迦三尊', '三世仏', '一塔両尊']
app_search → api → dbc_search → api → variation → app_search → view_image  
1. それ以外（寺社名・住所・宗派）  
・ラジオボタンで、お寺か神社かを選択  
app_search → api → dbc_search → api → app_search → view_image  
例）増上寺・神田明神など
例）日蓮宗・八幡信仰など
例）東京都・文京区など

## グラフ作成(@app.post)  

・ラジオボタンで、お寺か神社かを選択  
・クリックで該当画像の表示
・ 寺社名クリックで詳細ダイアログ  

1. 月別カウント(棒グラフ)  
app_chart_bar → api → dbc_chart → api → app_chart_bar → Plotly  
チャートクリック時  
app_chart_bar → api → dbc_chart → api → app_chart_bar  
1. 宗派/信仰割合（円グラフ）  
app_chart_pi → api → dbc_chart → api → app_chart_pi → Plotly  
チャートクリック時  
app_chart_pi → api → dbc_chart → api → app_chart_pi  

## 最後に  

追加・更新・削除も可能だが、streamlitは視覚化のライブラリだと思うので搭載しなかった。  
なので、機能追加するとすれば、グラフや集計表、画像ギャラーなどになりそう。
詳細ダイアログは、当初、画像クリックで開こうとしてが、上手くいかずに寺社名をボタンにして対応した。
検索は、AND検索やOR検索も考えたが、例えば、“東京 日蓮宗”、”真言宗 観音菩薩” などは、現在のデータ量では実用的でないと判断した。
