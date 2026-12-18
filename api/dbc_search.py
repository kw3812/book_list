import contents.dbc_connect as dbc_connect

#########################################################
# 寺社名 or 宗派/信仰 or 住所 で検索 
# category お寺 or 神社
# pram : title 検索用ワード
# Return : result ＳＱＬの結果
#########################################################
def search_image(category:int, col:str, word:str) -> tuple:
    with dbc_connect.cursor() as cur:
        try:
            if col not in ['title_name', 'sect', 'place']:
                print('不正なカラム名です') 
                # return () # 不正な場合は即座に空のタプルを返す                   
            name = f'%{word}%'   # 部分一致
            search_data = f"{col} LIKE %s"

            sql = f"SELECT title_name, file_path, sect, symbol, place, visit FROM file_table WHERE {search_data} AND category = %s ORDER BY visit DESC"
            cur.execute(sql, (name, category))
            result = cur.fetchall()
            return result
        except Exception as e:
            print('データベースの接続に失敗しました。',e)

#########################################################
# 取得（訪問）年で検索 
# category お寺 or 神社
# pram : year 検索年
# Return : result ＳＱＬの結果
#########################################################
def search_year_image(category:int, year:str)->tuple:
    with dbc_connect.cursor() as cur:
        try:
            sql = f"SELECT title_name, file_path, sect, symbol, place, visit FROM file_table WHERE DATE_FORMAT(visit,'%%Y') = %s AND category = %s ORDER BY visit DESC"
            cur.execute(sql, (year, category))
            result = cur.fetchall()
            return result
        except Exception as e:
            print('データベースの接続に失敗しました。',e)

#########################################################
# 本尊 or 祭神で検索 
# pram : symbol_list 検索リスト
# ex : ['阿弥陀如来', '阿彌陀', '阿彌陀如来'] 
# Return : result ＳＱＬの結果
#########################################################
def search_symbol_image(symbol_list:list)->tuple:
    # symbol = tuple(symbol_list)
    # 要素の数だけプレースホルダー（%s）を作成する 
    placeholders = ', '.join(['%s'] * len(symbol_list))

    with dbc_connect.cursor() as cur:    
        try:
            sql = f"SELECT title_name, file_path, sect, symbol, place, visit FROM file_table WHERE symbol IN ({placeholders}) ORDER BY id DESC "
            cur.execute(sql, symbol_list)
            result = cur.fetchall()
            return result
        except Exception as e:
            print('データベースの接続に失敗しました。',e)

if __name__ == '__main__':
    title = "神田明神"
    category = 1
    sect = "日蓮宗"
    symbol = ['釈迦如来','釈迦牟尼如来', '釈迦牟尼佛','釈迦三尊','三世仏','一塔両尊']
    # result = get_image_category(category,sect)
    result = search_symbol_image(symbol)
    print(result)
