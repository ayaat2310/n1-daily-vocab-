import pandas as pd
import random
import smtplib
import os
import json
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import date

# ── Config ────────────────────────────────────────────────────────────────────
EMAIL_ADDRESS  = os.environ["EMAIL_ADDRESS"]
EMAIL_PASSWORD = os.environ["EMAIL_PASSWORD"]
CSV_PATH       = "data/words.csv"
USED_PATH      = "data/used_words.json"

# ── Load words ────────────────────────────────────────────────────────────────
df = pd.read_csv(CSV_PATH)

# ── Load used word tracker ────────────────────────────────────────────────────
if os.path.exists(USED_PATH):
    with open(USED_PATH, "r", encoding="utf-8") as f:
        used = set(json.load(f))
else:
    used = set()

# ── Filter out already-used words ─────────────────────────────────────────────
available = df[~df["kanji"].isin(used)]

# If we've exhausted all words, reset and start over
if len(available) < 10:
    print("All words used — resetting tracker.")
    used = set()
    available = df.copy()

# ── Pick 3 N2 + 7 N1 ─────────────────────────────────────────────────────────
n2_pool = available[available["level"] == "N2"]
n1_pool = available[available["level"] == "N1"]

n2_pick = n2_pool.sample(min(3, len(n2_pool)))
n1_pick = n1_pool.sample(min(7, len(n1_pool)))
words   = pd.concat([n2_pick, n1_pick]).reset_index(drop=True)

# ── Build email body ──────────────────────────────────────────────────────────
today = date.today().strftime("%B %d, %Y")

body_text = f"Today's Vocabulary — {today}\n"
body_text += "=" * 50 + "\n\n"

body_html = f"""
<html><body style="font-family:sans-serif; max-width:600px; margin:auto;">
<h2 style="color:#2c3e50;">📚 Today's Vocabulary — {today}</h2>
<p style="color:#7f8c8d;">3 N2 review words &nbsp;·&nbsp; 7 N1 words</p>
<hr>
"""

for i, row in words.iterrows():
    num        = i + 1
    level      = row["level"]
    kanji      = row["kanji"]
    reading    = row["reading"]
    meaning    = row["meaning"]
    example    = row["example"]
    translation = row["translation"]
    collocation = row["collocation"]

    level_color = "#27ae60" if level == "N2" else "#8e44ad"

    body_text += f"""
{num}. [{level}] {kanji}（{reading}）
   Meaning:     {meaning}
   Example:     {example}
   Translation: {translation}
   Collocation: {collocation}
{'─' * 45}
"""

    body_html += f"""
<div style="margin-bottom:24px; padding:16px; border-left:4px solid {level_color};
            background:#f9f9f9; border-radius:4px;">
  <p style="margin:0 0 4px 0;">
    <span style="background:{level_color}; color:white; padding:2px 8px;
                 border-radius:12px; font-size:12px; font-weight:bold;">{level}</span>
    &nbsp;
    <span style="font-size:22px; font-weight:bold; color:#2c3e50;">{kanji}</span>
    &nbsp;
    <span style="font-size:16px; color:#7f8c8d;">（{reading}）</span>
  </p>
  <p style="margin:6px 0; font-size:16px; color:#e74c3c;"><strong>{meaning}</strong></p>
  <p style="margin:6px 0; color:#2c3e50;">📝 {example}</p>
  <p style="margin:4px 0; color:#7f8c8d; font-size:13px;">↳ {translation}</p>
  <p style="margin:6px 0; font-size:13px;">
    <span style="background:#ecf0f1; padding:2px 8px; border-radius:4px;">
      💬 {collocation}
    </span>
  </p>
</div>
"""

# ── Mini quiz at the bottom ───────────────────────────────────────────────────
quiz_words = words.sample(min(3, len(words))).reset_index(drop=True)

body_text += "\n📝 MINI QUIZ\n" + "=" * 50 + "\n"
body_html += "<hr><h3 style='color:#2c3e50;'>📝 Mini Quiz</h3>"

for j, row in quiz_words.iterrows():
    q_num = j + 1
    body_text += f"\nQ{q_num}. What does 「{row['kanji']}」 mean?\n     (Answer: {row['meaning']})\n"
    body_html += f"""
<div style="margin-bottom:12px; padding:12px; background:#fff3cd; border-radius:4px;">
  <p style="margin:0;"><strong>Q{q_num}.</strong> What does
    <span style="font-size:18px;">「{row['kanji']}」</span> mean?
  </p>
  <details style="margin-top:6px;">
    <summary style="cursor:pointer; color:#856404;">Show answer</summary>
    <p style="margin:4px 0 0 0; color:#155724;"><strong>{row['meaning']}</strong>
       &nbsp;（{row['reading']}）</p>
  </details>
</div>
"""

body_html += "</body></html>"

# ── Send email ────────────────────────────────────────────────────────────────
msg = MIMEMultipart("alternative")
msg["Subject"] = f"📚 Daily Vocab {today} — 10 N2/N1 Words"
msg["From"]    = EMAIL_ADDRESS
msg["To"]      = EMAIL_ADDRESS

msg.attach(MIMEText(body_text, "plain", "utf-8"))
msg.attach(MIMEText(body_html, "html",  "utf-8"))

with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
    smtp.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
    smtp.send_message(msg)

print(f"Email sent — {len(words)} words delivered.")

# ── Update used words tracker ─────────────────────────────────────────────────
used.update(words["kanji"].tolist())
with open(USED_PATH, "w", encoding="utf-8") as f:
    json.dump(list(used), f, ensure_ascii=False, indent=2)

print(f"Tracker updated — {len(used)} words used so far.")
