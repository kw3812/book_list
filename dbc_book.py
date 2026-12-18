from dbc_abc import BookData
from typing import Union, Optional, Literal, Tuple, List

class Book(BookData):
    '''書籍リスト
    引数は、並び替え、読書状態、表示件数（文字列、文字列、文字列）
    戻り値は、ＳＱＬの結果と総件数（タプル、タプル）
    '''        
    def list(self,sort:str,state:str) ->tuple[tuple,tuple[int]]:
        # cur1 = self.conn.cursor()
        # テーブルのカラム
        col_book = 'book_table.id, book_table.title, book_table.rubi, book_table.writer, book_table.publisher, book_table.memo, book_table.state,book_table.disposal, book_table.create_time'
        col_writer = 'writer_table.writer, writer_table.rubi'
        col_publisher = 'publisher_table.publisher'
        # テーブル（外部結合）
        tables ='book_table LEFT JOIN writer_table ON book_table.writer = writer_table.id LEFT JOIN publisher_table ON book_table.publisher = publisher_table.id'
        # WHERE句の条件分岐（全て/未読/読書中/既読）
        if state != '全て':
            read_state = f"book_table.state = '{state}'"
        else:
            read_state = "1=1" # 全件表示
        # ORDER BY（並び替え、デフォルトＩＤ降順）
        match sort:
            case 'タイトル昇順':
                sorted = 'book_table.rubi ASC'
            case 'タイトル降順':
                sorted = 'book_table.rubi DESC'
            case '著者昇順':
                sorted = 'writer_table.rubi ASC'
            case '著者降順':
                sorted = 'writer_table.rubi DESC'
            case 'ＩＤ昇順':
                sorted = 'book_table.id ASC'
            case _:
                sorted = 'book_table.id DESC'
        # SQL  limit 0,100  
        # sql = f"SELECT SQL_CALC_FOUND_ROWS {col_book},{col_writer},{col_publisher} FROM {tables} WHERE {read_state} ORDER BY {sorted} LIMIT {limit}  "
        sql = f"SELECT SQL_CALC_FOUND_ROWS {col_book},{col_writer},{col_publisher} FROM {tables} WHERE {read_state} ORDER BY {sorted}   "
        count = "SELECT FOUND_ROWS()"
        try:
            with self.cursor() as cur:    
                cur.execute(sql)
                result = cur.fetchall()
                cur.execute(count)
                count_all = cur.fetchone()
                # self.logger_name.info("LISTを表示。 ")
                return result,count_all
        except Exception as e:
            self.logger_name.error("LISTを表示に失敗 ")
            print('データベースの接続に失敗しました。',e)


    """
    検索ワード(スペース区切り)
    対象カラム: title, writer, memo
    param str or list
    result 検索結果, 件数
    """
    def search(self, words: Union[str, list]) -> tuple:
        # 引数が文字列　"日本　鈴木　ＳＦ"
        if isinstance(words, str):
            # 前後のスペースを削除
            words = words.strip()
            # 全角スペースを半角スペースに置換してから分割
            keywords = words.replace('　', ' ').split()
        # 引数がリスト["日本", "鈴木", "ＳＦ"]
        elif isinstance(words, list):
            keywords = words
        else:
            keywords = []        
        # 検索ワードが空の場合
        if not keywords:
            return 

        # 検索対象のカラム
        target_col = ["book_table.title", "writer_table.writer", "book_table.memo"]
        where_clause = []   # where句
        params = []         # プレースホルダーの内容（f"%{key}%" * 対象カラム）

        # キーワードごとに (col1 LIKE %s OR col2 LIKE %s OR col3 LIKE %s) を生成
        for key in keywords:
            # 1つのキーワードにつき、各カラムへのOR条件を作成
            where_col=[]
            for col in target_col:
                col_like = f"{col} LIKE %s"
                where_col.append(col_like)
            clause = f"({' OR '.join(where_col)})"
            where_clause.append(clause)
            
            # 各プレースホルダー(%s)にあてるパラメータ (%キーワード%) を追加
            pattern = f"%{key}%"
            params.extend([pattern] * len(target_col))

        # 複数キーワードがある場合はそれぞれの条件を AND で結合
        multi_where = " AND ".join(where_clause)
        
        # テーブル結合や取得カラムの定義
        col_book = 'book_table.id, book_table.title, book_table.rubi, book_table.writer, book_table.publisher, book_table.memo, book_table.state, book_table.disposal, book_table.create_time'
        col_writer = 'writer_table.writer, writer_table.rubi'
        col_publisher = 'publisher_table.publisher'
        tables ='book_table LEFT JOIN writer_table ON book_table.writer = writer_table.id LEFT JOIN publisher_table ON book_table.publisher = publisher_table.id'
        # SQL
        sql = f"SELECT SQL_CALC_FOUND_ROWS {col_book}, {col_writer}, {col_publisher} FROM {tables} WHERE {multi_where} ORDER BY book_table.id DESC"
        count_sql = "SELECT FOUND_ROWS()"
        try:
            with self.cursor() as cur:
                # プレースホルダーで実行
                cur.execute(sql, params)
                result = cur.fetchall() 
                cur.execute(count_sql)
                count_all = cur.fetchone()
                return result, count_all 
        except Exception as e:
            print('データベースの接続に失敗しました。', e)

    '''書籍データ（個別）
    引数は、ＩＤ（数値）
    戻り値は、ＳＱＬの結果（タプル）
    '''        
    def detail(self,id:int)->tuple:
        columns = 'book_table.id, book_table.title, book_table.rubi, book_table.writer,writer_table.writer, book_table.publisher, publisher_table.publisher,book_table.memo, book_table.state, book_table.create_time'
        tables ='book_table LEFT JOIN writer_table ON book_table.writer = writer_table.id LEFT JOIN publisher_table ON book_table.publisher = publisher_table.id' 
        sql = f"SELECT {columns} FROM {tables} WHERE book_table.id = %s"
        try:
            with self.cursor() as cur: 
                cur.execute(sql, (id,) )
                result = cur.fetchall()
                return result
        except Exception as e:
            print('データベースの接続に失敗しました。',e)

    '''
    書籍データ追加し、生成されたＩＤを返す
    引数は、タイトル、フリガナ、著者ID、出版社ID、ＩＤ（テキスト、テキスト、数値、数値、数値）
    戻り値はタプル（自動生成されたＩＤ）
    '''        
    def insert(self,title:str,rubi:str,writer:int,publisher:int,memo:Optional[str],state:Literal['未読', '読書中', '既読'])->tuple:
        #　書籍データ追加のinsert文
        sql = "INSERT INTO book_table(title,rubi,writer,publisher,memo,state) VALUES(%s, %s, %s, %s, %s, %s)"
        val = (title,rubi,writer,publisher,memo,state)
        # 自動生成されたＩＤを取得する
        sql_id ="SELECT LAST_INSERT_ID() FROM book_table"
        try:
            with self.cursor() as cur: 
                cur.execute(sql, val)
                cur.execute(sql_id )
                result = cur.fetchone()
                self.logger_name.info(f"INSERT: {title}を追加。 ")
                return result    
        except Exception as e:
            print('データベースの接続に失敗しました。',e)
            self.logger_name.error(f"{title}の追加に失敗。 {e}", exc_info=True)

    '''書籍データ変更・更新
    引数は、タイトル、フリガナ、著者ID、出版社ID、状態、ＩＤ（テキスト、テキスト、数値、数値、テキスト、数値）
    戻り値はなし
    '''        
    def update(self,title:str,rubi:str,writer:int,publisher:int,memo:Optional[str],state:Literal['未読', '読書中', '既読'],id:int):
        #sql = "INSERT INTO book_table(title,rubi,writer,publisher,memo) VALUES(title,rubi,writer,publisher,memo)"
        sql = "UPDATE book_table SET title=%s,rubi=%s,writer=%s,publisher=%s,memo=%s,state=%s WHERE id = %s "
        val = (title,rubi,writer,publisher,memo,state,id)
        try:
            with self.cursor() as cur: 
                cur.execute(sql, val)
                self.logger_name.info(f"UPDATE: {title}のデータを変更。 ")

        except Exception as e:
            print('データベースの接続に失敗しました。',e)
            self.logger_name.error(f"{title}のデータ更新に失敗。 {e}", exc_info=True)

    '''書籍データ削除
    引数は、ＩＤ（数値）
    戻り値はなし
    '''        
    def delete(self,id:int, title:str):
        sql = "DELETE FROM book_table WHERE id = %s "
        # データはタプルにする必要がある（ , を付けるとタプルに）
        try:
            with self.cursor() as cur: 
                cur.execute(sql, (id,))
                self.logger_name.info(f"Delete: {title}を削除。")

        except Exception as e:
            print('データベースの接続に失敗しました。',e)
            self.logger_name.error(f"{title}の削除に失敗 {e}", exc_info=True)

if __name__ == '__main__':
    words = '日本'
    limit = '0,50'
    sort = 'DESC'
    book = Book()
    result = book.search(words)
    # result = book.build_search_query(words)
    print(result)



