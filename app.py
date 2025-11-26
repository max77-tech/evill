from flask import Flask, render_template_string, request, redirect, send_from_directory, session, url_for
import os
import json

app = Flask(__name__)
app.secret_key = "super_secret_key_for_session"

# ---------------- USERS ----------------
USER_FILE = "users.json"
if not os.path.exists(USER_FILE):
    users = {
        "moderator": {"password": "evilmodawm111", "role": "admin"},
        "user": {"password": "user123", "role": "viewer"}
    }
    with open(USER_FILE, "w") as f:
        json.dump(users, f, indent=4)
else:
    with open(USER_FILE, "r") as f:
        users = json.load(f)

UPLOAD_FOLDER = "files"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# ---------------- LOGIN PAGE ----------------
login_page = """
<html>
<head>
<style>
body {{
    margin:0;
    font-family: 'Arial', sans-serif;
    height:100vh;
    background: url('{bg_url}') no-repeat center center fixed;
    background-size: cover;
    display:flex;
    justify-content:center;
    align-items:center;
}}
.login-box {{
    background: rgba(0,0,0,0.7);
    padding:50px;
    border-radius:20px;
    text-align:center;
    color:white;
    width:350px;
    box-shadow: 0 0 20px #1abc9c;
}}
.login-box h1 {{
    margin-bottom: 30px;
    font-size:32px;
    letter-spacing:2px;
}}
input {{
    width:80%;
    padding:12px;
    margin:10px 0;
    border-radius:10px;
    border:none;
    outline:none;
    font-size:16px;
}}
button {{
    width:85%;
    padding:12px;
    margin-top:20px;
    border:none;
    border-radius:10px;
    font-size:18px;
    background: linear-gradient(45deg, #f39c12, #e74c3c);
    color:white;
    font-weight:bold;
    cursor:pointer;
    transition: 0.3s;
}}
button:hover {{
    background: linear-gradient(45deg, #e74c3c, #f1c40f);
}}
.error-msg {{
    color:red;
    margin-top:10px;
}}
</style>
</head>
<body>
<div class="login-box">
    <h1>LOGIN PANEL</h1>
    <form method="POST">
        <input name="username" placeholder="Username"><br>
        <input name="password" type="password" placeholder="Password"><br>
        <button>LOGIN</button>
    </form>
    {error_msg}
</div>
</body>
</html>
"""

# ---------------- DASHBOARD PAGE ----------------
dashboard_page = """
<html>
<head>
<style>
body {{
    margin:0;
    font-family: 'Arial', sans-serif;
    height:100vh;
    background: url('{bg_url}') no-repeat center center fixed;
    background-size: cover;
}}
.container {{
    background: rgba(0,0,0,0.8);
    margin:50px auto;
    padding:30px;
    border-radius:20px;
    width:80%;
    color:white;
    box-shadow:0 0 30px #1abc9c;
}}
h1 {{
    font-size:32px;
    margin-bottom:20px;
}}
ul {{
    list-style:none;
    padding:0;
}}
li {{
    margin:10px 0;
}}
a {{
    color:#1abc9c;
    text-decoration:none;
    font-weight:bold;
}}
a:hover {{
    color:#f39c12;
}}
button {{
    padding:8px 15px;
    margin-left:10px;
    border:none;
    border-radius:10px;
    background: linear-gradient(45deg, #e74c3c, #f39c12);
    color:white;
    font-weight:bold;
    cursor:pointer;
    transition:0.3s;
}}
button:hover {{
    background: linear-gradient(45deg, #f1c40f, #e74c3c);
}}
input {{
    padding:8px;
    margin:5px 0;
    border-radius:10px;
    border:none;
    outline:none;
}}
.logout {{
    float:right;
    color:red;
    font-weight:bold;
    font-size:16px;
}}
</style>
</head>
<body>
<div class="container">
    <a href="/logout" class="logout">LOGOUT</a>
    <h1>DASHBOARD ({role})</h1>
    <p>Welcome, {username}</p>

    <h2>Available Files:</h2>
    <ul>
        {file_list}
    </ul>

    {upload_section}
    {admin_section}
</div>
</body>
</html>
"""

# ---------------- LOGIN ROUTE ----------------
@app.route("/", methods=["GET","POST"])
def login():
    error_msg = ""
    if request.method=="POST":
        username = request.form["username"]
        password = request.form["password"]
        if username in users and users[username]["password"] == password:
            session["username"] = username
            session["role"] = users[username]["role"]
            return redirect("/dashboard")
        else:
            error_msg = '<p class="error-msg">Invalid Credentials</p>'
    return render_template_string(login_page, bg_url=url_for('static', filename='neon-bg.jpg'), error_msg=error_msg)

# ---------------- DASHBOARD ROUTE ----------------
@app.route("/dashboard", methods=["GET","POST"])
def dashboard():
    if "username" not in session:
        return redirect("/")
    # list files
    file_list_html = ""
    for f in os.listdir(UPLOAD_FOLDER):
        file_list_html += f"<li><a href='/files/{f}' target='_blank'>{f}</a>"
        if session["role"]=="admin":
            file_list_html += f"<button onclick=\"location.href='/delete/{f}'\">DELETE</button>"
        file_list_html += "</li>"

    upload_html = ""
    if session["role"]=="admin":
        upload_html = """
        <h2>Upload File:</h2>
        <form method="POST" enctype="multipart/form-data" action="/upload">
            <input type="file" name="file">
            <button type="submit">UPLOAD</button>
        </form>
        """
    admin_html = ""
    if session["role"]=="admin":
        admin_html = """
        <h2>Change User Password:</h2>
        <form method="POST" action="/change_password">
            <input name="target_user" placeholder="Username"><br>
            <input name="new_password" placeholder="New Password"><br>
            <button type="submit">CHANGE PASSWORD</button>
        </form>
        """
    return render_template_string(dashboard_page,
                                  bg_url=url_for('static', filename='neon-bg.jpg'),
                                  role=session["role"],
                                  username=session["username"],
                                  file_list=file_list_html,
                                  upload_section=upload_html,
                                  admin_section=admin_html)

# ---------------- FILE DOWNLOAD ----------------
@app.route("/files/<filename>")
def download_file(filename):
    return send_from_directory(UPLOAD_FOLDER, filename)

# ---------------- UPLOAD ----------------
@app.route("/upload", methods=["POST"])
def upload():
    if session.get("role")!="admin":
        return "Not allowed"
    file = request.files["file"]
    if file:
        file.save(os.path.join(UPLOAD_FOLDER, file.filename))
    return redirect("/dashboard")

# ---------------- DELETE ----------------
@app.route("/delete/<filename>")
def delete_file(filename):
    if session.get("role")!="admin":
        return "Not allowed"
    os.remove(os.path.join(UPLOAD_FOLDER, filename))
    return redirect("/dashboard")

# ---------------- CHANGE PASSWORD ----------------
@app.route("/change_password", methods=["POST"])
def change_password():
    if session.get("role")!="admin":
        return "Not allowed"
    target_user = request.form["target_user"]
    new_password = request.form["new_password"]
    if target_user in users:
        users[target_user]["password"] = new_password
        with open(USER_FILE, "w") as f:
            json.dump(users, f, indent=4)
    return redirect("/dashboard")

# ---------------- LOGOUT ----------------
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

# ---------------- RUN SERVER ----------------
if __name__=="__main__":
    app.run(host="0.0.0.0", port=5000)
