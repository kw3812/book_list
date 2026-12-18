import streamlit as st

# ルーティング
def main():
    app_list = st.Page(
        page="contents/app_list.py", 
        title="Data List", default=True
    )
    app_search = st.Page(
        page="contents/app_search.py", 
        title="Data Seach"
    )
    app_chart_bar = st.Page(
        page="contents/app_chart_bar.py", 
        title="Month Count BarChart"
    )
    app_chart_pi = st.Page(
        page="contents/app_chart_pi.py", 
        title="Category PercentChart"
    )
    pg = st.navigation([app_list, app_search, app_chart_bar, 
                        app_chart_pi])
    pg.run()
    
if __name__ == '__main__':
    main()
   