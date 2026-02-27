from flask import Flask, request
import cv2
import numpy as np
import base64

app = Flask(__name__)

# ------------------ STYLES ------------------

def comic_style(img):
    img = cv2.resize(img, (800, 800))
    smooth = cv2.bilateralFilter(img, 15, 250, 250)
    gray = cv2.cvtColor(smooth, cv2.COLOR_BGR2GRAY)
    edges = cv2.Canny(gray, 60, 140)
    edges = cv2.dilate(edges, np.ones((3,3), np.uint8), 1)
    edges = cv2.bitwise_not(edges)
    edges = cv2.cvtColor(edges, cv2.COLOR_GRAY2BGR)
    return cv2.bitwise_and(smooth, edges)

def anime_style(img):
    img = cv2.resize(img, (800, 800))
    smooth = cv2.bilateralFilter(img, 9, 200, 200)
    gray = cv2.cvtColor(smooth, cv2.COLOR_BGR2GRAY)
    edges = cv2.adaptiveThreshold(
        gray,255,
        cv2.ADAPTIVE_THRESH_MEAN_C,
        cv2.THRESH_BINARY,9,2)
    edges = cv2.cvtColor(edges, cv2.COLOR_GRAY2BGR)
    return cv2.bitwise_and(smooth, edges)

def pokemon_style(img):
    img = cv2.resize(img, (800, 800))
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    h,s,v = cv2.split(hsv)
    s = cv2.add(s, 80)
    v = cv2.add(v, 40)
    hsv = cv2.merge((h,s,v))
    return cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)

# ------------------ AI COMMANDS ------------------

def apply_ai(img, text):
    text = text.lower()

    if "bright" in text:
        img = cv2.convertScaleAbs(img, alpha=1.2, beta=30)

    if "dark" in text:
        img = cv2.convertScaleAbs(img, alpha=0.8, beta=-20)

    if "smooth" in text:
        img = cv2.bilateralFilter(img, 25, 300, 300)

    if "border" in text:
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        edges = cv2.Canny(gray, 80, 200)
        edges = cv2.dilate(edges, np.ones((2,2), np.uint8), 1)
        edges = cv2.cvtColor(edges, cv2.COLOR_GRAY2BGR)
        img = cv2.bitwise_and(img, cv2.bitwise_not(edges))

    return img

# ------------------ WEBSITE ------------------

@app.route("/", methods=["GET", "POST"])
def home():

    result = ""
    original = ""

    if request.method == "POST":

        file = request.files["image"]
        style = request.form["style"]
        ai_text = request.form["ai_text"]

        file_bytes = np.frombuffer(file.read(), np.uint8)
        img = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)

        # Save original preview
        _, buffer = cv2.imencode(".jpg", img)
        original = base64.b64encode(buffer).decode("utf-8")

        # Apply style
        if style == "comic":
            img = comic_style(img)
        elif style == "anime":
            img = anime_style(img)
        elif style == "pokemon":
            img = pokemon_style(img)

        # Apply AI commands
        img = apply_ai(img, ai_text)

        _, buffer = cv2.imencode(".jpg", img)
        result = base64.b64encode(buffer).decode("utf-8")

    return f"""
<!DOCTYPE html>
<html>
<head>
<title>Wizklub AI Studio</title>

<style>

body {{
margin:0;
font-family:Segoe UI;
background:linear-gradient(135deg,#141e30,#243b55);
color:white;
}}

.header {{
text-align:center;
padding:25px;
font-size:30px;
font-weight:bold;
letter-spacing:2px;
}}

.container {{
display:flex;
justify-content:center;
gap:40px;
padding:20px;
flex-wrap:wrap;
}}

.panel {{
background:rgba(255,255,255,0.08);
padding:25px;
border-radius:20px;
width:320px;
backdrop-filter:blur(10px);
}}

.canvas {{
background:rgba(255,255,255,0.05);
padding:25px;
border-radius:20px;
min-width:700px;
text-align:center;
}}

input, select {{
width:100%;
padding:10px;
margin:10px 0;
border-radius:10px;
border:none;
}}

button {{
width:100%;
padding:12px;
border-radius:10px;
border:none;
background:linear-gradient(45deg,#00f5a0,#00d9f5);
font-weight:bold;
cursor:pointer;
}}

button:hover {{
transform:scale(1.05);
}}

.loader {{
display:none;
margin:auto;
margin-top:15px;
border:6px solid #f3f3f3;
border-top:6px solid #00f5a0;
border-radius:50%;
width:40px;
height:40px;
animation:spin 1s linear infinite;
}}

@keyframes spin {{
0%{{transform:rotate(0deg);}}
100%{{transform:rotate(360deg);}}
}}

.image-box {{
display:flex;
gap:30px;
justify-content:center;
flex-wrap:wrap;
}}

.image-box img {{
width:350px;
border-radius:15px;
}}

</style>

<script>
function showLoader() {{
document.getElementById("loader").style.display="block";
}}
</script>

</head>

<body>

<div class="header">✨ Wizklub AI Studio</div>

<div class="container">

<div class="panel">

<form method="POST" enctype="multipart/form-data" onsubmit="showLoader()">

<label>Upload Image</label>
<input type="file" name="image" required>

<label>Select Style</label>
<select name="style">
<option value="comic">2D Comic</option>
<option value="anime">Anime Style</option>
<option value="pokemon">Pokemon Style</option>
</select>

<label>AI Command</label>
<input type="text" name="ai_text"
placeholder="bright, smooth, dark, border...">

<button type="submit">Generate</button>

</form>

<div id="loader" class="loader"></div>

</div>

<div class="canvas">

{f"""
<div class='image-box'>

<div>
<h3>Before</h3>
<img src='data:image/jpeg;base64,{original}'>
</div>

<div>
<h3>After</h3>
<img src='data:image/jpeg;base64,{result}'>
</div>

</div>

<br>

<a download='wizklub_result.jpg'
href='data:image/jpeg;base64,{result}'>
<button style="width:200px;">Download Image</button>
</a>
""" if result else "<h3>Your Edited Image Will Appear Here</h3>"}

</div>

</div>

</body>
</html>
"""

if __name__ == "__main__":
    app.run()