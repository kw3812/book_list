import contents.dbc_connect as dbc_connect

# テスト表示用
def get_category(category:int)->tuple:
    with dbc_connect.cursor() as cur:    
        try:
            sql = f"SELECT symbol FROM file_table WHERE category = %s GROUP BY symbol ORDER BY COUNT(id) DESC "
            cur.execute(sql, (category,))
            result = cur.fetchall()
            return result
        except Exception as e:
            print('データベースの接続に失敗しました。',e)
            
#########################################################
# タイトル検索 APIテスト用 
# pram : title 検索用ワード
# Return : result ＳＱＬの結果
#########################################################
def get_list() -> tuple:
    with dbc_connect.cursor() as cur:
        try:
            sql = "SELECT title_name, file_path, sect, symbol, place, visit FROM file_table ORDER BY visit DESC"
            cur.execute(sql)
            result = cur.fetchall()
            return result
        except Exception as e:
            print('データベースの接続に失敗しました。',e)            

if __name__ == '__main__':
    title = "神田明神"
    category = 1
    # insert_test_data(title, path, date)
    # result = get_image_category(category,sect)
    result = get_list()
    print(result)
