import cv2, os, csv
from flask import Flask, render_template, Response, request, redirect, session, send_file

from detector import detect
from ocr import read_text
from blacklist import is_blacklisted
from database import init_db, log_plate, get_logs, get_stats
from playsound import playsound
from flask import jsonify
import sqlite3



app = Flask(__name__)
app.secret_key = "anpr_secret"

UPLOAD = "uploads"
os.makedirs(UPLOAD, exist_ok=True)

init_db()

USERNAME="admin"
PASSWORD="1234"

camera_on = False
cap = None

# ---------- SOUND ALERT ----------
def play_alert():
    try:
        playsound("alert.wav")
    except:
        print("Sound failed")

# ---------- STATS API ----------
@app.route("/stats")
def stats_api():
    conn = sqlite3.connect("plates.db")
    c = conn.cursor()

    c.execute("""
        SELECT DATE(time), COUNT(*) 
        FROM logs
        GROUP BY DATE(time)
        ORDER BY DATE(time)
    """)

    data = c.fetchall()
    conn.close()

    labels = [d[0] for d in data]
    counts = [d[1] for d in data]

    return jsonify({"labels":labels,"counts":counts})


# ---------- LATEST API ----------
@app.route("/latest")
def latest_api():
    conn = sqlite3.connect("plates.db")
    c = conn.cursor()

    c.execute("SELECT plate,time FROM logs ORDER BY id DESC LIMIT 1")
    row = c.fetchone()
    conn.close()

    if row:
        return jsonify({"plate":row[0],"time":row[1]})
    return jsonify({})

# ---------- LOGIN ----------
@app.route('/',methods=["GET","POST"])
def login():
    if request.method=="POST":
        if request.form["username"]==USERNAME and request.form["password"]==PASSWORD:
            session["user"]=USERNAME
            return redirect("/dashboard")
    return render_template("login.html")

# ---------- DASHBOARD ----------
@app.route('/dashboard')
def dashboard():
    if "user" not in session:
        return redirect("/")
    total,unique=get_stats()
    return render_template("dashboard.html",
                           logs=get_logs(),
                           total=total,
                           unique=unique,
                           camera_on=camera_on)

# ---------- CAMERA STREAM ----------
def gen_frames():
    global cap,camera_on

    cap=cv2.VideoCapture(0)

    while camera_on:
        success,frame=cap.read()
        if not success:
            break

        plates=detect(frame)

        for (x1,y1,x2,y2) in plates:
            crop=frame[y1:y2,x1:x2]
            text=read_text(crop)

            if text:
                print("OCR READ:", text)  # DEBUG

                log_plate(text)

                if is_blacklisted(text):
                    print("⚠️ BLACKLISTED:", text)
                    play_alert()
                    color=(0,0,255)
                else:
                    color=(0,255,0)

                cv2.rectangle(frame,(x1,y1),(x2,y2),color,2)
                cv2.putText(frame,text,(x1,y1-10),
                            cv2.FONT_HERSHEY_SIMPLEX,1,color,2)

        _,buffer=cv2.imencode('.jpg',frame)
        yield(b'--frame\r\nContent-Type:image/jpeg\r\n\r\n'+buffer.tobytes()+b'\r\n')

    if cap:
        cap.release()

@app.route('/start')
def start():
    global camera_on
    camera_on=True
    return redirect("/dashboard")

@app.route('/stop')
def stop():
    global camera_on
    camera_on=False
    return redirect("/dashboard")

@app.route('/video')
def video():
    if camera_on:
        return Response(gen_frames(),
            mimetype='multipart/x-mixed-replace; boundary=frame')
    return ""

# ---------- UPLOAD ----------
@app.route('/upload',methods=['POST'])
def upload():
    file=request.files['file']
    path=os.path.join(UPLOAD,file.filename)
    file.save(path)

    frame=cv2.imread(path)
    plates=detect(frame)

    for (x1,y1,x2,y2) in plates:
        crop=frame[y1:y2,x1:x2]
        text=read_text(crop)

        if text:
            print("OCR READ:", text)

            log_plate(text)

            if is_blacklisted(text):
                print("⚠️ BLACKLISTED:", text)
                play_alert()

    return redirect("/dashboard")

# ---------- EXPORT CSV ----------
@app.route('/export')
def export():
    logs=get_logs()

    with open("logs.csv","w",newline="") as f:
        writer=csv.writer(f)
        writer.writerow(["ID","Plate","Time"])
        writer.writerows(logs)

    return send_file("logs.csv",as_attachment=True)

if __name__=="__main__":
    app.run(debug=True)
