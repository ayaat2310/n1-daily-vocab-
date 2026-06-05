# 📚 Daily N2/N1 Vocabulary Email

Sends 10 Japanese vocabulary words (3 N2 + 7 N1) to your email every morning at 8:00 AM JST.
Never repeats words until the entire list is exhausted, then resets automatically.

---

## Features

- **10 words per day** — 3 N2 review + 7 N1 new words
- **No repeats** — tracks used words in `data/used_words.json`
- **Formatted HTML email** — kanji, reading, meaning, example sentence, translation, collocation
- **Mini quiz** at the bottom of every email (tap to reveal answers)
- **Runs automatically** via GitHub Actions at 8:00 AM Japan time

---

## Setup (one time)

### 1. Fork or clone this repository

```bash
git clone https://github.com/YOUR_USERNAME/n1-daily-vocab.git
cd n1-daily-vocab
```

### 2. Enable Gmail App Password

1. Go to [myaccount.google.com/security](https://myaccount.google.com/security)
2. Enable **2-Step Verification**
3. Go to [myaccount.google.com/apppasswords](https://myaccount.google.com/apppasswords)
4. Create a new app password — name it `GitHub Vocab`
5. Copy the 16-character password (e.g. `abcd efgh ijkl mnop`)

### 3. Add GitHub Secrets

In your repository go to:
**Settings → Secrets and variables → Actions → New repository secret**

| Secret name      | Value                        |
|------------------|------------------------------|
| `EMAIL_ADDRESS`  | your Gmail address           |
| `EMAIL_PASSWORD` | the 16-char app password     |

### 4. Test it manually

Go to **Actions → Daily N2/N1 Vocabulary Email → Run workflow**

You should receive an email within ~30 seconds.

---

## Adding more words

Edit `data/words.csv`. Each row needs:

```
level,kanji,reading,meaning,example,translation,collocation
N1,概念,がいねん,concept,新しい概念を導入した。,A new concept was introduced.,概念を理解する
```

- `level` must be `N1` or `N2`
- The script automatically maintains the 3 N2 / 7 N1 ratio

---

## File structure

```
n1-daily-vocab/
├── .github/
│   └── workflows/
│       └── daily.yml        # GitHub Actions schedule
├── data/
│   ├── words.csv            # vocabulary list
│   └── used_words.json      # auto-generated tracker (do not edit)
├── vocab.py                 # main script
├── requirements.txt
└── README.md
```
