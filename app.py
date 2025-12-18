# app.py
import polars as pl
import streamlit as st
from pathlib import Path
from loguru import logger


users = pl.read_csv("data/users.csv")

def ui_login() -> None:
    with st.form("login_form"):
        st.header("法诉案件管理系统")
        username = st.text_input("用户名").strip()
        password = st.text_input("密码", type="password")

        if st.form_submit_button("登录", use_container_width=True):
            user = users.filter(pl.col("username") == username)

            if user.shape[0] != 0:
                if user['password'][0] == password:
                    st.session_state.logged_in = True
                    st.session_state.username = username
                    st.session_state.role = user['role'][0]
                    logger.info(f"用户: {username} 尝试登录")
                    st.rerun()
                else:
                    st.error("密码错误")
            else:
                st.error("用户名错误")
                    
def ui_main() -> None:
    st.set_page_config(
        page_title="案件管理系统",
        layout="wide",
        initial_sidebar_state="expanded",
        page_icon=":memo:", 
    )
    
    if st.session_state.role == "admin":
        pg = st.navigation([
            st.Page("views/dashboard.py", title="案件统计"),
            st.Page("views/case_import.py", title="案件导入"),
            st.Page("views/case_update.py", title="案件更新"),
            st.Page("views/court_import.py", title="法院状态导入"),
            st.Page("views/court_update.py", title="法院状态更新"),
            st.Page("views/repay_import.py", title="还款计划导入"),
            st.Page("views/repay_update.py", title="还款计划更新"),
        ])
    elif st.session_state.role == "staff":
        pg = st.navigation([
            st.Page("views/dashboard.py", title="案件统计"),
            st.Page("views/case_update.py", title="案件更新"),
            st.Page("views/court_update.py", title="法院状态更新"),
            st.Page("views/repay_update.py", title="还款计划更新"),
        ])
    else:
        logger.error(f"用户: {st.session_state.username} 的角色不正确")
        
    pg.run()
        

if __name__ == "__main__":
    if "logged_in" not in st.session_state:
        st.session_state.logged_in = False

    # 每次Streamlit Rerun时，先Remove现有logger，再Add新logger，防止重复log。
    logger.remove()
    logger.add(
        Path(__file__).parent / "logs" / "app.log", 
        rotation="3 MB",  # 每3MB分割新文件
        retention=10,  # 保留最近10个文件
        compression="zip",  # 旧日志压缩保存
        enqueue=True,  # 线程安全
        format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {message}",
        backtrace=True,  # 记录异常堆栈
        diagnose=True,  # 显示变量值
        level="INFO", 
    )

    if st.session_state.logged_in:
        ui_main()
    else:
        ui_login()