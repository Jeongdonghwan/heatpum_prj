# 홈페이지 + 시공사례 어드민. 정적 페이지는 site/ 그대로, 시공사례 목록·상세·메인 "최근 시공사례"만 DB에서 채운다.
# 실행: python app.py  (서버: gunicorn -w 2 -b 127.0.0.1:PORT app:app)
import os, re, sqlite3, uuid
from functools import wraps
from pathlib import Path

from flask import Flask, abort, g, redirect, render_template, request, send_from_directory, session, url_for
from markupsafe import Markup, escape
from PIL import Image, ImageOps
from werkzeug.security import check_password_hash, generate_password_hash

import build

ROOT = Path(__file__).parent
SITE_DIR, UP = ROOT / "site", ROOT / "uploads"
DB = ROOT / "data.db"
UP.mkdir(exist_ok=True)

app = Flask(__name__)
app.config.update(
    SECRET_KEY=os.environ.get("SECRET_KEY", "dev"),
    MAX_CONTENT_LENGTH=80 * 1024 * 1024,  # 휴대폰 사진 여러 장
    SESSION_COOKIE_SAMESITE="Lax",        # 다른 사이트에서 보내는 POST 막음
    SESSION_COOKIE_HTTPONLY=True,
)
ADMIN_ID = os.environ.get("ADMIN_ID", "admin")
ADMIN_PW = os.environ.get("ADMIN_PW", "1234")


# ---------- DB ----------
def db():
    if "db" not in g:
        g.db = sqlite3.connect(DB)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys=ON")
    return g.db


@app.teardown_appcontext
def close_db(_):
    d = g.pop("db", None)
    d and d.close()


def init_db():
    con = sqlite3.connect(DB)
    con.executescript("""
    CREATE TABLE IF NOT EXISTS posts(
      id INTEGER PRIMARY KEY, title TEXT NOT NULL, ym TEXT NOT NULL, summary TEXT DEFAULT '',
      body TEXT DEFAULT '', cover TEXT DEFAULT '', published INTEGER DEFAULT 1,
      created TEXT DEFAULT CURRENT_TIMESTAMP);
    CREATE TABLE IF NOT EXISTS settings(k TEXT PRIMARY KEY, v TEXT);
    CREATE TABLE IF NOT EXISTS photos(
      id INTEGER PRIMARY KEY, post_id INTEGER REFERENCES posts(id) ON DELETE CASCADE,
      path TEXT NOT NULL, w INTEGER, h INTEGER, sort INTEGER DEFAULT 0);
    """)
    if not con.execute("SELECT 1 FROM posts").fetchone():  # 처음 한 번: 기존 시공사례 15건 옮김
        src = (ROOT / "src" / "cases.html").read_text(encoding="utf-8")
        pat = r'<img src="([^"]+)"[^>]*><div><time>([^<]+)</time><b>([^<]+)</b><p>([^<]+)</p>'
        for cover, ym, title, summary in reversed(re.findall(pat, src)):
            con.execute("INSERT INTO posts(title,ym,summary,cover) VALUES(?,?,?,?)", (title, ym, summary, cover))
    con.commit()
    con.close()


init_db()


def posts(limit=None, all_=False):
    q = """SELECT p.*, COALESCE((SELECT path FROM photos WHERE post_id=p.id ORDER BY sort,id LIMIT 1), p.cover) AS thumb
           FROM posts p {} ORDER BY ym DESC, id DESC {}""".format("" if all_ else "WHERE published=1",
                                                              f"LIMIT {int(limit)}" if limit else "")
    return db().execute(q).fetchall()


def get_post(pid):
    p = db().execute("SELECT * FROM posts WHERE id=?", (pid,)).fetchone()
    p or abort(404)
    return p, db().execute("SELECT * FROM photos WHERE post_id=? ORDER BY sort,id", (pid,)).fetchall()


# ---------- 공개 페이지 ----------
NEWS = re.compile(r'<ul class="news">.*?</ul>', re.S)


def site_page(name, rows):
    html = (SITE_DIR / f"{name}.html").read_text(encoding="utf-8")
    return NEWS.sub(lambda _: render_template("_news.html", rows=rows), html, count=1)


@app.route("/")
@app.route("/index.html")
def home():
    return site_page("index", posts(3))


@app.route("/cases.html")
def cases():
    return site_page("cases", posts())


@app.route("/case-<int:pid>.html")
def case(pid):
    p, photos = get_post(pid)
    if not p["published"] and not session.get("admin"):
        abort(404)
    _, desc, label, lead, bg = build.PAGES["cases"]
    body = render_template("_case.html", p=p, photos=photos,
                           paras=[escape(x).replace("\n", Markup("<br>")) for x in re.split(r"\n\s*\n", p["body"].strip()) if x])
    return build.page("cases", f'{p["title"]} — 시공사례 | ㈜윈스타히트펌프', p["summary"] or desc, label, lead, bg, body)


@app.route("/uploads/<path:fn>")
def uploads(fn):
    return send_from_directory(UP, fn, max_age=60 * 60 * 24 * 30)


@app.route("/<path:fn>")
def static_site(fn):
    return send_from_directory(SITE_DIR, fn)


# ---------- 어드민 ----------
def login_required(f):
    @wraps(f)
    def inner(*a, **k):
        return f(*a, **k) if session.get("admin") else redirect(url_for("login"))
    return inner


def pw_ok(pw):
    row = db().execute("SELECT v FROM settings WHERE k='pw_hash'").fetchone()
    return check_password_hash(row["v"], pw) if row else pw == ADMIN_PW  # 바꾸기 전엔 .env/서비스의 ADMIN_PW


@app.route("/admin/password", methods=["GET", "POST"])
@login_required
def password():
    msg = err = None
    if request.method == "POST":
        f = request.form
        if not pw_ok(f.get("cur", "")):
            err = "지금 비밀번호가 틀렸습니다."
        elif len(f.get("new", "")) < 8:
            err = "새 비밀번호는 8자 이상으로 해 주세요."
        elif f["new"] != f.get("new2"):
            err = "새 비밀번호 두 칸이 다릅니다."
        else:
            db().execute("INSERT OR REPLACE INTO settings(k,v) VALUES('pw_hash',?)", (generate_password_hash(f["new"]),))
            db().commit()
            msg = "비밀번호를 바꿨습니다. 다음 로그인부터 새 비밀번호를 쓰세요."
    return render_template("admin_password.html", msg=msg, err=err)


@app.route("/admin/login", methods=["GET", "POST"])
def login():
    err = None
    if request.method == "POST":
        if request.form.get("id") == ADMIN_ID and pw_ok(request.form.get("pw", "")):
            session["admin"] = True
            return redirect(url_for("admin"))
        err = "아이디 또는 비밀번호가 틀렸습니다."
    return render_template("admin_login.html", err=err)


@app.route("/admin/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/admin")
@app.route("/admin/")
@login_required
def admin():
    return render_template("admin_list.html", rows=posts(all_=True))


def save_photos(pid, files):
    n = db().execute("SELECT COALESCE(MAX(sort),0) FROM photos WHERE post_id=?", (pid,)).fetchone()[0]
    for f in files:
        if not f or not f.filename:
            continue
        try:
            im = ImageOps.exif_transpose(Image.open(f.stream))  # 휴대폰 사진 회전 바로잡기
        except Exception:
            continue  # 사진이 아닌 파일은 건너뜀
        im = im.convert("RGB")
        im.thumbnail((1600, 1600))
        name = f"{uuid.uuid4().hex[:12]}.webp"
        im.save(UP / name, "WEBP", quality=82)
        n += 1
        db().execute("INSERT INTO photos(post_id,path,w,h,sort) VALUES(?,?,?,?,?)",
                     (pid, f"uploads/{name}", im.width, im.height, n))


@app.route("/admin/new", methods=["GET", "POST"])
@app.route("/admin/<int:pid>", methods=["GET", "POST"])
@login_required
def edit(pid=None):
    if request.method == "POST":
        f = request.form
        vals = (f["title"].strip(), f["ym"].strip(), f.get("summary", "").strip(), f.get("body", ""), 1 if f.get("published") else 0)
        if pid:
            db().execute("UPDATE posts SET title=?,ym=?,summary=?,body=?,published=? WHERE id=?", (*vals, pid))
        else:
            pid = db().execute("INSERT INTO posts(title,ym,summary,body,published) VALUES(?,?,?,?,?)", vals).lastrowid
        for ph in request.form.getlist("del"):
            row = db().execute("SELECT path FROM photos WHERE id=? AND post_id=?", (ph, pid)).fetchone()
            if row:
                (ROOT / row["path"]).unlink(missing_ok=True)
                db().execute("DELETE FROM photos WHERE id=?", (ph,))
        if f.get("first"):  # 대표 사진으로 지정 = 맨 앞으로
            db().execute("UPDATE photos SET sort=(SELECT MIN(sort) FROM photos WHERE post_id=?)-1 WHERE id=? AND post_id=?", (pid, f["first"], pid))
        save_photos(pid, request.files.getlist("photos"))
        db().commit()
        return redirect(url_for("edit", pid=pid, saved=1))
    p, photos = get_post(pid) if pid else (None, [])
    return render_template("admin_edit.html", p=p, photos=photos, saved=request.args.get("saved"))


@app.route("/admin/<int:pid>/delete", methods=["POST"])
@login_required
def delete(pid):
    for row in db().execute("SELECT path FROM photos WHERE post_id=?", (pid,)).fetchall():
        (ROOT / row["path"]).unlink(missing_ok=True)
    db().execute("DELETE FROM posts WHERE id=?", (pid,))
    db().commit()
    return redirect(url_for("admin"))


if __name__ == "__main__":
    app.run(port=8732, debug=True)
