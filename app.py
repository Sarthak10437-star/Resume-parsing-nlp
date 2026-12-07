from flask import Flask, render_template_string, request

from resume_parser import match_job, parse_resume, read_file

app = Flask(__name__)

PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Resume Parser</title>
<style>
*{box-sizing:border-box}
body{margin:0;font-family:'Segoe UI',system-ui,sans-serif;background:#f1f3f9;color:#1f2540}
header{background:linear-gradient(120deg,#4338ca,#7c3aed);color:#fff;text-align:center;padding:36px 16px 70px}
header h1{margin:0;font-size:32px}header p{margin:8px 0 0;opacity:.85}
main{max-width:820px;margin:-44px auto 40px;padding:0 16px}
.card{background:#fff;border-radius:14px;padding:22px;margin-bottom:18px;box-shadow:0 6px 20px rgba(30,30,80,.08)}
h2{font-size:17px;margin:0 0 12px;color:#4338ca}
label{display:block;font-weight:600;margin-bottom:8px}
input[type=file]{width:100%;border:2px dashed #b9b4f0;border-radius:10px;padding:18px;background:#f8f7ff;margin-bottom:18px}
textarea{width:100%;height:110px;border:1px solid #d5d8e6;border-radius:10px;padding:12px;font:inherit}
button{width:100%;margin-top:14px;border:0;border-radius:10px;padding:13px;font-size:16px;font-weight:600;color:#fff;background:#4f46e5;cursor:pointer}
button:hover{background:#4338ca}
.error{background:#fee2e2;color:#991b1b}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:18px}
.grid .card{margin-bottom:18px}
.num{font-size:34px;font-weight:700}
.bar{height:10px;background:#e8e9f3;border-radius:9px;overflow:hidden}
.bar div{height:100%;background:linear-gradient(90deg,#4f46e5,#a855f7)}
.chip{display:inline-block;padding:6px 12px;margin:0 6px 8px 0;border-radius:20px;background:#eef2ff;color:#3730a3;font-size:14px}
.good{background:#dcfce7;color:#166534}.bad{background:#fee2e2;color:#991b1b}
ul{margin:0;padding-left:18px;line-height:1.7}
p{overflow-wrap:anywhere}
</style></head><body>
<header><h1>Resume Parser</h1><p>NLP-based resume analysis and job matching</p></header>
<main>
<form class="card" method="post" enctype="multipart/form-data">
<label>Upload resume (PDF, DOCX or TXT)</label>
<input type="file" name="resume" accept=".pdf,.docx,.txt" required>
<label>Job description (optional)</label>
<textarea name="job" placeholder="Paste the job description with the required skills">{{ job }}</textarea>
<button>Analyse Resume</button>
</form>
{% if error %}<div class="card error">{{ error }}</div>{% endif %}
{% if r %}
<div class="card"><h2>Candidate</h2>
<div class="num">{{ r['Name'] }}</div>
<p>Email: {{ r['Email'] }}<br>Phone: {{ r['Phone'] }}<br>File: {{ filename }}</p></div>
{% if 'Skill match (%)' in r %}
{% if r['Matched skills'] or r['Missing skills'] %}
<div class="grid">
{% for title in ['Skill match (%)', 'Text similarity (%)'] %}
<div class="card"><h2>{{ title[:-4] }}</h2><div class="num">{{ r[title] }}%</div>
<div class="bar"><div style="width:{{ r[title] }}%"></div></div></div>
{% endfor %}
</div>
<div class="grid">
<div class="card"><h2>Matched skills</h2>{% for s in r['Matched skills'] %}<span class="chip good">{{ s }}</span>{% else %}None{% endfor %}</div>
<div class="card"><h2>Missing skills</h2>{% for s in r['Missing skills'] %}<span class="chip bad">{{ s }}</span>{% else %}None{% endfor %}</div>
</div>
{% else %}<div class="card">No known skills found in the job description. List the required skills to get a match score.</div>{% endif %}
{% endif %}
<div class="card"><h2>Skills found</h2>{% for s in r['Skills'] %}<span class="chip">{{ s }}</span>{% else %}None{% endfor %}</div>
{% for title in ['Education', 'Experience', 'Projects'] %}
<div class="card"><h2>{{ title }}</h2>{% if r[title] %}<ul>{% for i in r[title] %}<li>{{ i }}</li>{% endfor %}</ul>{% else %}Not found{% endif %}</div>
{% endfor %}
{% endif %}
</main></body></html>"""


@app.route("/", methods=["GET", "POST"])
def home():
    result, error, job = None, "", request.form.get("job", "")
    if request.method == "POST":
        try:
            file = request.files["resume"]
            text = read_file(file.stream, file.filename)
            if not text.strip():
                raise ValueError("No text found. Scanned image resumes are not supported.")
            result = parse_resume(text)
            if job.strip():
                result.update(match_job(text, job))
        except Exception as e:
            error = f"Could not read the file: {e}"
    filename = request.files["resume"].filename if result else ""
    return render_template_string(PAGE, r=result, error=error, job=job, filename=filename)


if __name__ == "__main__":
    app.run()
