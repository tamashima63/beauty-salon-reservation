from flask import Flask, render_template, request, redirect, session
import sqlite3
from datetime import date,datetime

app = Flask(__name__)
app.secret_key = "secret123"

# DB初期化
def init_db():

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS reservations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        date TEXT,
        time TEXT,
        menu TEXT,
        memo TEXT,
        stylist TEXT,
        phone TEXT,
        email TEXT
    )
    """)

    conn.commit()
    conn.close()

# 客ページ
@app.route("/")
def home():

    today = date.today().isoformat()

    return render_template(
        "index.html",
        today=today
    )

# 管理画面
@app.route("/admin")
def admin():

    # ログインしてなければログイン画面へ
    if not session.get("logged_in"):
        return redirect("/login")

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM reservations")
    reservations = cursor.fetchall()

    conn.close()

    return render_template(
        "admin.html",
        reservations=reservations
    )
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        password = request.form["password"]

        # パスワード判定
        if password == "1234":

            session["logged_in"] = True

            return redirect("/admin")

        else:

            return  render_template(
                "login.html",
                error="パスワードが違います"
)
        

    return render_template("login.html")
@app.route("/logout")
def logout():

    session.clear()

    return redirect("/login")

@app.route("/delete/<int:id>")
def delete(id):

    if not session.get("logged_in"):
        return redirect("/login")

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM reservations WHERE id = ?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect("/admin")

# 予約追加
@app.route("/add", methods=["POST"])
def add():

    name = request.form["name"]
    date = request.form["date"]
    time = request.form["time"]
    menu = request.form["menu"]
    memo = request.form["memo"]
    phone = request.form["phone"]
    email = request.form["email"]

    stylist = request.form["stylist"]

    # 現在日時取得
    now = datetime.now()

    # 今日の日付
    today = now.strftime("%Y-%m-%d")

    # 現在時間
    current_time = now.strftime("%H:%M")

    # 今日で過去時間ならNG
    if date == today and time < current_time:

        return """
        過去の時間は予約できません！<br>
        <a href="/">戻る</a>
        """
    # 予約日時を作成
    reservation_datetime = datetime.strptime(
    f"{date} {time}",
    "%Y-%m-%d %H:%M"
    )

    # 現在との差
    difference = reservation_datetime - now

    # 1時間以内ならNG
    if difference.total_seconds() < 3600:

        return """
        予約は1時間前までにお願いします！<br>
        <a href="/">戻る</a>
        """

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    # 同時間の予約数チェック
    cursor.execute("""
    SELECT COUNT(*) FROM reservations
    WHERE date = ? AND time = ?
    """, (date, time))

    count = cursor.fetchone()[0]

    # 美容師2人までOK
    if count >= 2:

        conn.close()

        return """
        この時間は予約がいっぱいです！<br>
        <a href="/">戻る</a>
        """

    # DB保存
    cursor.execute("""
    INSERT INTO reservations
    (name, date, time, menu, stylist, memo, phone, email)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (name, date, time, menu, stylist, memo, phone, email))

    conn.commit()
    conn.close()

    return """
    予約完了！<br>
    <a href="/">戻る</a>
    """

if __name__ == "__main__":
    init_db()
    app.run(debug=True)