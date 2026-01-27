import sqlite3
import pandas as pd

# إنشاء أو الاتصال بقاعدة البيانات
def init_db():
    conn = sqlite3.connect('finance_data.db')
    c = conn.cursor()
    # إنشاء جدول لحفظ سجلات الرواتب
    c.execute('''CREATE TABLE IF NOT EXISTS records
                 (date TEXT, country TEXT, net_salary REAL, remaining REAL)''')
    conn.commit()
    conn.close()

# وظيفة حفظ سجل جديد
def save_record(country, net, rem):
    conn = sqlite3.connect('finance_data.db')
    c = conn.cursor()
    from datetime import datetime
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    c.execute("INSERT INTO records VALUES (?, ?, ?, ?)", (now, country, net, rem))
    conn.commit()
    conn.close()

# وظيفة جلب البيانات لعرضها كجدول
def get_all_records():
    conn = sqlite3.connect('finance_data.db')
    df = pd.read_sql_query("SELECT * FROM records ORDER BY date DESC", conn)
    conn.close()
    return df
