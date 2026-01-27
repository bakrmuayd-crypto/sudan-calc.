import sqlite3
import pandas as pd
from datetime import datetime

def init_db():
    conn = sqlite3.connect('finance_data.db')
    c = conn.cursor()
    # جدول المستخدمين: لحفظ الاسم وكلمة السر
    c.execute('''CREATE TABLE IF NOT EXISTS users
                 (username TEXT PRIMARY KEY, password TEXT)''')
    # جدول السجلات: ربط كل سجل باسم مستخدم معين
    c.execute('''CREATE TABLE IF NOT EXISTS records
                 (username TEXT, date TEXT, country TEXT, net_salary REAL, remaining REAL)''')
    conn.commit()
    conn.close()

# وظيفة تسجيل مستخدم جديد
def register_user(username, password):
    try:
        conn = sqlite3.connect('finance_data.db')
        c = conn.cursor()
        c.execute("INSERT INTO users VALUES (?, ?)", (username, password))
        conn.commit()
        conn.close()
        return True
    except:
        return False

# وظيفة التحقق من كلمة السر
def login_user(username, password):
    conn = sqlite3.connect('finance_data.db')
    c = conn.cursor()
    c.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
    user = c.fetchone()
    conn.close()
    return user is not None

# تعديل وظيفة الحفظ لتشمل اسم المستخدم
def save_record(username, country, net, rem):
    conn = sqlite3.connect('finance_data.db')
    c = conn.cursor()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    c.execute("INSERT INTO records VALUES (?, ?, ?, ?, ?)", (username, now, country, net, rem))
    conn.commit()
    conn.close()

# جلب بيانات مستخدم محدد فقط
def get_user_records(username):
    conn = sqlite3.connect('finance_data.db')
    df = pd.read_sql_query("SELECT date, country, net_salary, remaining FROM records WHERE username=? ORDER BY date DESC", conn, params=(username,))
    conn.close()
    return df
