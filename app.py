import streamlit as st
import sqlite3
from datetime import date

# DB初期化
def init_db():
    conn = sqlite3.connect("shift.db")
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            password TEXT
        )
    ''')
    c.execute('''
        CREATE TABLE IF NOT EXISTS shifts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            work_date TEXT NOT NULL,
            shift_type TEXT NOT NULL,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
    ''')
    conn.commit()
    conn.close()

# ユーザー登録
def register_user(username, password):
    conn = sqlite3.connect("shift.db")
    c = conn.cursor()
    try:
        c.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()

# ログイン認証
def login_user(username, password):
    conn = sqlite3.connect("shift.db")
    c = conn.cursor()
    c.execute("SELECT id FROM users WHERE username = ? AND password = ?", (username, password))
    result = c.fetchone()
    conn.close()
    return result[0] if result else None

# シフト登録
def add_shift(user_id, work_date, shift_type):
    conn = sqlite3.connect("shift.db")
    c = conn.cursor()
    c.execute("INSERT INTO shifts (user_id, work_date, shift_type) VALUES (?, ?, ?)",
              (user_id, work_date, shift_type))
    conn.commit()
    conn.close()

# シフト取得
def get_shifts(user_id):
    conn = sqlite3.connect("shift.db")
    c = conn.cursor()
    c.execute("SELECT work_date, shift_type FROM shifts WHERE user_id = ? ORDER BY work_date", (user_id,))
    data = c.fetchall()
    conn.close()
    return data

# セッション状態初期化
if "user_id" not in st.session_state:
    st.session_state.user_id = None
if "username" not in st.session_state:
    st.session_state.username = ""

# アプリ開始
init_db()
st.title("👤 ユーザーログイン付きシフト管理アプリ")

# ログインしていない場合
if st.session_state.user_id is None:
    st.subheader("🔐 ログイン")
    login_username = st.text_input("ユーザー名")
    login_password = st.text_input("パスワード", type="password")
    if st.button("ログイン"):
        user_id = login_user(login_username, login_password)
        if user_id:
            st.session_state.user_id = user_id
            st.session_state.username = login_username
            st.success("ログイン成功！")
        else:
            st.error("ログイン失敗。ユーザー名またはパスワードが違います。")

    st.subheader("📝 ユーザー登録")
    new_username = st.text_input("新しいユーザー名")
    new_password = st.text_input("新しいパスワード", type="password")
    if st.button("登録"):
        if register_user(new_username, new_password):
            st.success("ユーザー登録成功！ログインしてください。")
        else:
            st.error("このユーザー名はすでに使われています。")
else:
    st.success(f"ようこそ、{st.session_state.username} さん！")
    if st.button("ログアウト"):
        st.session_state.user_id = None
        st.session_state.username = ""
        st.experimental_rerun()

    st.subheader("📅 シフト登録")
    with st.form("shift_form"):
        work_date = st.date_input("日付", date.today())
        shift_type = st.selectbox("シフト時間", ["早番", "中番", "遅番"])
        submitted = st.form_submit_button("登録")

        if submitted:
            add_shift(st.session_state.user_id, work_date.strftime('%Y-%m-%d'), shift_type)
            st.success("シフトを登録しました！")

    st.subheader("📋 あなたのシフト一覧")
    shifts = get_shifts(st.session_state.user_id)
    if shifts:
        for s in shifts:
            st.write(f"{s[0]}（{s[1]}）")
    else:
        st.info("まだシフトが登録されていません。")
