"""HealthValors - Enquiry Form (Flask, single file).

Run:   pip install flask
       python app.py
Open:  http://127.0.0.1:5000
Every enquiry is emailed to inquiry@healthvalors.com. Nothing is saved on the server.
Set these before running (get the values from your email provider):
  SMTP_HOST      mail.healthvalors.com (confirm in cPanel > Email Accounts > Connect Devices)
  SMTP_PORT      465 (default)
  SMTP_USER      full email address that sends the mail
  SMTP_PASSWORD  that mailbox's password (never write it in this file)
  SECRET_KEY     any long random text
"""
import os
import re
import secrets
import smtplib
import ssl
from email.message import EmailMessage

import flask

TO_EMAIL = "inquiry@healthvalors.com"

STATES = [
    "Andhra Pradesh", "Arunachal Pradesh", "Assam", "Bihar", "Chhattisgarh", "Goa",
    "Gujarat", "Haryana", "Himachal Pradesh", "Jharkhand", "Karnataka", "Kerala",
    "Madhya Pradesh", "Maharashtra", "Manipur", "Meghalaya", "Mizoram", "Nagaland",
    "Odisha", "Punjab", "Rajasthan", "Sikkim", "Tamil Nadu", "Telangana", "Tripura",
    "Uttar Pradesh", "Uttarakhand", "West Bengal",
]
CITIES = ["Ahmedabad", "Bengaluru", "Chennai", "Delhi", "Hyderabad",
          "Kolkata", "Mumbai", "Pune", "Other"]
FIELDS = ["hospital", "first_name", "last_name", "email", "designation",
          "state", "city", "phone", "beds", "purpose"]

app = flask.Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY") or secrets.token_hex(32)

PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>HealthValors | Enquiry Form</title>
<style>
  :root{--navy:#0b2d4f;--blue:#1266b0;--teal:#0fa3a3;--line:#d5e0ea;--bad:#c0392b}
  *{box-sizing:border-box;margin:0;padding:0}
  body{font-family:"Segoe UI",system-ui,Arial,sans-serif;color:var(--navy);
       min-height:100vh;display:grid;place-items:center;padding:16px;
       background:linear-gradient(135deg,#0b2d4f,#1266b0 55%,#0fa3a3)}
  .card{width:100%;max-width:960px;display:grid;grid-template-columns:260px 1fr;
        background:#fff;border-radius:20px;overflow:hidden;
        box-shadow:0 25px 60px rgba(0,0,0,.3)}
  aside{background:linear-gradient(160deg,#e9f6f8,#d8ebfa);padding:28px 22px;
        display:flex;flex-direction:column;align-items:center;justify-content:center;
        text-align:center;gap:12px}
  .logo{width:130px;height:auto}
  aside h2{font-size:1.5rem;color:var(--blue)}
  aside h1{font-size:1.25rem}
  .pill{background:var(--teal);color:#fff;padding:6px 16px;border-radius:30px;
        font-size:.85rem;font-weight:600}
  main{padding:24px 28px}
  form{display:grid;grid-template-columns:repeat(6,1fr);gap:12px 14px}
  .f{grid-column:span 3;min-width:0}
  .third{grid-column:span 2}
  .full{grid-column:1/-1}
  label{display:block;font-size:.8rem;font-weight:600;margin-bottom:4px}
  label b{color:var(--bad)}
  input,select,textarea{width:100%;font:inherit;font-size:.92rem;color:var(--navy);
        padding:9px 12px;border:1.5px solid var(--line);border-radius:10px;
        background:#f8fbfd;transition:.2s}
  textarea{resize:vertical;height:64px}
  input:focus,select:focus,textarea:focus{outline:none;border-color:var(--teal);
        background:#fff;box-shadow:0 0 0 3px rgba(15,163,163,.18)}
  .err{color:var(--bad);font-size:.74rem;display:block;margin-top:2px}
  .bad{border-color:var(--bad)}
  button,.btn{grid-column:1/-1;border:0;cursor:pointer;color:#fff;font:inherit;
        font-weight:700;padding:12px 28px;border-radius:12px;text-decoration:none;
        background:linear-gradient(90deg,var(--blue),var(--teal));transition:.2s}
  button:hover,.btn:hover{transform:translateY(-2px);
        box-shadow:0 8px 18px rgba(18,102,176,.35)}
  .trap{position:absolute;left:-9999px}
  .done{height:100%;display:flex;flex-direction:column;align-items:center;
        justify-content:center;gap:14px;text-align:center;min-height:300px}
  .tick{width:110px;height:110px;fill:none;stroke-linecap:round;stroke-linejoin:round;
        animation:pop .5s .9s ease-out}
  .tick circle{stroke:#7bbf47;stroke-width:6;stroke-dasharray:290;stroke-dashoffset:290;
        animation:draw .6s ease-out forwards}
  .tick path{stroke:#7bbf47;stroke-width:8;stroke-dasharray:80;stroke-dashoffset:80;
        animation:draw .4s .55s ease-out forwards}
  .done h2,.done p,.done .btn{animation:rise .5s 1s both}
  @keyframes draw{to{stroke-dashoffset:0}}
  @keyframes pop{50%{transform:scale(1.15)}}
  @keyframes rise{from{opacity:0;transform:translateY(12px)}}
  .alert{background:#fdecea;color:var(--bad);border-radius:10px;padding:10px;
        margin-bottom:12px;font-size:.85rem}
  @media (max-width:760px){
    .card{grid-template-columns:1fr}
    aside{padding:16px;gap:6px}
    .logo{width:70px}
    main{padding:18px}
    .third{grid-column:span 3}
    .third.last{grid-column:1/-1}
  }
  @media (max-width:480px){.f,.third{grid-column:1/-1}}
</style>
</head>
<body>
<div class="card">
  <aside>
    <svg class="logo" viewBox="30 20 860 1040" role="img" aria-label="HealthValors logo"><path d="M480 245 L413 190 C320 265 205 325 80 357 L80 715 C80 755 95 785 125 815 C215 900 315 960 413 1006 C515 955 615 893 700 815 C732 785 746 755 746 715 L746 320" fill="none" stroke="#2d517c" stroke-width="64" stroke-linejoin="round" stroke-linecap="round"/><path d="M411 750 C340 700 267 650 267 580 C267 535 300 505 342 505 C372 505 398 522 411 548 C424 522 450 505 482 505 C522 505 553 537 553 580 C553 650 480 700 411 750 Z" fill="none" stroke="#7bbf47" stroke-width="48" stroke-linejoin="round"/><path fill="#7bbf47" d="M598 123 H642 Q670 123 670 151 V238 H746 Q775 238 775 267 V313 Q775 342 746 342 H670 V418 Q670 446 642 446 H598 Q570 446 570 418 V342 H486 Q456 342 456 313 V267 Q456 238 486 238 H570 V151 Q570 123 598 123 Z"/><polygon points="658.8,245.1 667.5,246.5 667.5,257.5 658.8,258.9 658.1,260.4 663.3,267.5 655.5,275.3 648.4,270.1 646.9,270.8 645.5,279.5 634.5,279.5 633.1,270.8 631.6,270.1 624.5,275.3 616.7,267.5 621.9,260.4 621.2,258.9 612.5,257.5 612.5,246.5 621.2,245.1 621.9,243.6 616.7,236.5 624.5,228.7 631.6,233.9 633.1,233.2 634.5,224.5 645.5,224.5 646.9,233.2 648.4,233.9 655.5,228.7 663.3,236.5 658.1,243.6" fill="#329614"/><circle cx="640" cy="252" r="9" fill="#7bbf47"/><polygon points="653.1,301.3 667.1,303.3 667.1,320.7 653.1,322.7 652.1,325.0 660.6,336.4 648.4,348.6 637.0,340.1 634.7,341.1 632.7,355.1 615.3,355.1 613.3,341.1 611.0,340.1 599.6,348.6 587.4,336.4 595.9,325.0 594.9,322.7 580.9,320.7 580.9,303.3 594.9,301.3 595.9,299.0 587.4,287.6 599.6,275.4 611.0,283.9 613.3,282.9 615.3,268.9 632.7,268.9 634.7,282.9 637.0,283.9 648.4,275.4 660.6,287.6 652.1,299.0" fill="#2d517c"/><circle cx="624" cy="312" r="14" fill="#7bbf47"/><rect x="673" y="131" width="108" height="98" rx="28" fill="#2d517c"/><rect x="692" y="55" width="78" height="72" rx="20" fill="#7bbf47"/><rect x="778" y="78" width="92" height="84" rx="34" fill="#7bbf47"/><rect x="777" y="34" width="38" height="38" rx="13" fill="#2d517c"/></svg>
    <h2>HealthValors</h2>
    <h1>Enquiry Form</h1>
    <span class="pill">Book for demo</span>
  </aside>
  <main>
  {% if done %}
    <div class="done">
      <svg class="tick" viewBox="0 0 100 100" aria-hidden="true"><circle cx="50" cy="50" r="45"/><path d="M29 52 L44 67 L72 36"/></svg>
      <h2>Thank you!</h2>
      <p>Your enquiry has been sent. Our team will contact you soon.</p>
      <a class="btn" href="{{ url_for('index') }}">Submit another</a>
    </div>
  {% else %}
    {% macro field(name, label, cls="f", type="text", ph="", extra="") %}
      <div class="{{ cls }}">
        <label for="{{ name }}">{{ label }} <b>*</b></label>
        <input id="{{ name }}" name="{{ name }}" type="{{ type }}" required
               value="{{ data.get(name, '') }}" placeholder="{{ ph }}"
               class="{{ 'bad' if name in errors }}" {{ extra|safe }}>
        {% if name in errors %}<span class="err">{{ errors[name] }}</span>{% endif %}
      </div>
    {% endmacro %}
    {% macro dropdown(name, label, ph, options) %}
      <div class="f third">
        <label for="{{ name }}">{{ label }} <b>*</b></label>
        <select id="{{ name }}" name="{{ name }}" required
                class="{{ 'bad' if name in errors }}">
          <option value="">{{ ph }}</option>
          {% for o in options %}
          <option {{ 'selected' if data.get(name) == o }}>{{ o }}</option>
          {% endfor %}
        </select>
        {% if name in errors %}<span class="err">{{ errors[name] }}</span>{% endif %}
      </div>
    {% endmacro %}
    {% if failed %}<p class="alert">Sorry, your enquiry could not be sent. Please try again.</p>{% endif %}
    <form method="post">
      <input type="hidden" name="csrf" value="{{ csrf }}">
      <input class="trap" name="website" tabindex="-1" autocomplete="off" aria-hidden="true">
      {{ field("hospital", "Hospital Name", "full", ph="Hospital name") }}
      {{ field("first_name", "Your Full Name - First", ph="First Name") }}
      {{ field("last_name", "Last Name", ph="Last Name") }}
      {{ field("email", "Email", type="email", ph="example@example.com") }}
      {{ field("designation", "Person Designation", ph="Role to be specified") }}
      {{ dropdown("state", "State", "Select a state", states) }}
      {{ dropdown("city", "City", "Select a city", cities) }}
      {{ field("beds", "Beds (In hospital)", "f third last", "number", "No of beds",
               'min="1" step="1"') }}
      {{ field("phone", "Phone Number", "full", "tel", "0000000000",
               'pattern="[0-9]{10}" maxlength="10" inputmode="numeric" title="10 digit number"') }}
      <div class="full">
        <label for="purpose">Purpose <b>*</b></label>
        <textarea id="purpose" name="purpose" required
                  class="{{ 'bad' if 'purpose' in errors }}">{{ data.get('purpose', '') }}</textarea>
        {% if 'purpose' in errors %}<span class="err">{{ errors['purpose'] }}</span>{% endif %}
      </div>
      <button type="submit">Submit</button>
    </form>
  {% endif %}
  </main>
</div>
</body>
</html>"""


def validate(d):
    errors = {f: "This field is required." for f in FIELDS if not d[f]}
    if d["email"] and not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", d["email"]):
        errors["email"] = "Enter a valid email address."
    if d["phone"] and not re.fullmatch(r"[0-9]{10}", d["phone"]):
        errors["phone"] = "Enter a 10 digit phone number."
    if d["beds"] and not re.fullmatch(r"[1-9][0-9]{0,4}", d["beds"]):
        errors["beds"] = "Enter a valid number of beds."
    if d["state"] and d["state"] not in STATES:
        errors["state"] = "Select a state from the list."
    if d["city"] and d["city"] not in CITIES:
        errors["city"] = "Select a city from the list."
    return errors


def send_email(d):
    user = os.environ["SMTP_USER"]
    msg = EmailMessage()
    msg["Subject"] = "New demo enquiry - " + " ".join(d["hospital"].split())
    msg["From"] = user
    msg["To"] = TO_EMAIL
    msg["Reply-To"] = d["email"]
    labels = ["Hospital Name", "First Name", "Last Name", "Email", "Person Designation",
              "State", "City", "Phone Number", "Beds", "Purpose"]
    msg.set_content("\n".join(f"{label}: {d[f]}" for label, f in zip(labels, FIELDS)))
    host = os.environ["SMTP_HOST"]
    port = int(os.environ.get("SMTP_PORT", 465))
    context = ssl.create_default_context()
    if port == 465:                              # cPanel's SSL/TLS port
        server = smtplib.SMTP_SSL(host, port, timeout=20, context=context)
    else:                                        # e.g. 587 with STARTTLS
        server = smtplib.SMTP(host, port, timeout=20)
    with server as smtp:
        if port != 465:
            smtp.starttls(context=context)
        smtp.login(user, os.environ["SMTP_PASSWORD"])
        smtp.send_message(msg)


@app.route("/", methods=["GET", "POST"])
def index():
    data, errors, failed = {}, {}, False
    if flask.request.method == "POST":
        if not secrets.compare_digest(flask.request.form.get("csrf", "").encode(),
                                      flask.session.get("csrf", "-").encode()):
            flask.abort(400, "Session expired. Reload the page and try again.")
        if flask.request.form.get("website"):          # spam bot filled the hidden field
            return flask.redirect(flask.url_for("thanks"))
        data = {f: flask.request.form.get(f, "").strip()[:1000] for f in FIELDS}
        errors = validate(data)
        if not errors:
            try:
                send_email(data)
            except (KeyError, OSError, ValueError, smtplib.SMTPException):
                app.logger.exception("Enquiry email failed")
                failed = True
            else:
                return flask.redirect(flask.url_for("thanks"))
    flask.session.setdefault("csrf", secrets.token_hex(16))
    return page(data=data, errors=errors, failed=failed, done=False)


@app.route("/thanks")
def thanks():
    return page(data={}, errors={}, failed=False, done=True)


def page(**context):
    return flask.render_template_string(PAGE, states=STATES, cities=CITIES,
                                  csrf=flask.session.get("csrf", ""), **context)


if __name__ == "__main__":
    app.run()