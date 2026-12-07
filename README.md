# MoodMate — Daily Employee Wellbeing Check-in

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com)
[![GitHub repo](https://img.shields.io/badge/GitHub-Repository-black?logo=github)](https://github.com/csrahul-eng/MHEWS.git)

Daily wellbeing check-in for employees. Anonymous to HR, fully visible to Medical, aggregate-only dashboards. Lean Django 5, playful UI with iOS-flavoured emoji ratings and star boundary fallback.

- **GitHub Repository**: [https://github.com/csrahul-eng/MHEWS.git](https://github.com/csrahul-eng/MHEWS.git)

---

## 🚀 One-Click Deploy to Render

This repository is pre-configured with `render.yaml`, `build.sh`, `gunicorn`, and `whitenoise`.

### Steps to Deploy on Render:
1. Push your code to your GitHub repository: `https://github.com/csrahul-eng/MHEWS.git`.
2. Go to your [Render Dashboard](https://dashboard.render.com/).
3. Click **New +** &rarr; **Web Service**.
4. Connect your GitHub repository `harsh-is-art/moodmate`.
5. Render will automatically detect the settings:
   - **Environment**: `Python 3`
   - **Build Command**: `./build.sh` (or `pip install -r req.txt && python manage.py collectstatic --no-input && python manage.py migrate && python init_demo_data.py`)
   - **Start Command**: `gunicorn moodmate.wsgi:application`
6. Click **Deploy Web Service**!

The `build.sh` script automatically runs migrations and initializes the demo accounts upon deployment.

---

## 🔑 Demo Login Credentials

The login screen features an embedded one-click credential selector for demonstration:

| Role | Username | Password | Access / Scope |
|---|---|---|---|
| **Medical** | `medical1` | `password123` | Full visibility: `/medical/`, alerts queue, resolution |
| **HR** | `hr_eng` | `password123` | Anonymous aggregates for Engineering: `/hr/`, flagged list, silent refer |
| **Employees** | `emp_eng_1` | `password123` | Daily 5-question check-in: `/checkin/`, trend & streak: `/me/` |
| | `emp_eng_2` | `password123` | |
| | `emp_eng_3` | `password123` | |
| **Admin** | `admin` | *(Restricted)* | `/admin/users/`, `/admin/groups/`, `/admin/settings/` |

*(Note: In accordance with security guidelines, the Admin password is kept private and not shown on the frontend demo card).*

---

## 🛠️ Local Development Setup

```bash
# 1. Clone repository
git clone https://github.com/csrahul-eng/MHEWS.git
cd moodmate

# 2. Install dependencies
pip install -r req.txt

# 3. Apply migrations & seed demo data
python manage.py migrate
python init_demo_data.py

# 4. Start local server
python manage.py runserver
```
Visit `http://127.0.0.1:8000/` in your browser.

---

## 📌 Architecture Highlights
- **100 Hardcoded Questions**: Stored directly in `checkin/questions_data.py` across 6 dimensions (`mood`, `screen`, `social`, `energy`, `sleep`, `stress`). No database seeding needed.
- **Rotation Engine**: 5 questions/day via `EmployeeDeck` (guarded by `PendingDraw` against mid-form browser refresh).
- **Anti-Bug Polarity Rule**: Stored as `'positive'` or `'negative'` string. Inverted scores calculate as `6 - v`.
- **k-Anonymity Lite**: HR cannot see aggregates or flagged records unless group size $\ge 3$.
- **Silent Referrals**: HR referrals create silent alerts routed strictly to Medical.
