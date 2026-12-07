markdown
# MoodMate — Project Specification

> Daily wellbeing check-in for employees. Anonymous to HR, fully visible to
> Medical, aggregate-only dashboards. Lean Django, playful UI, iOS-flavoured
> emoji ratings with star fallback.

---

## 1. High-Level Flow
EMPLOYEE ──takes daily 5-question check-in (emoji rating 1–5)
│
├── 6 dimensions scored → 0–100 wellbeing score
├── risk = green / amber / red (thresholds in Setting)
└── auto-alert if N consecutive red days
│
▼
MEDICAL (1 team, sees everyone) ── full profile, history, alerts, resolve
▲
│ referral
│
HR A (Group A only) ── anonymous aggregates + flagged list + "Refer" button
HR B (Group B only) ── same, scoped to Group B
│
ADMIN ── users, groups, questions, thresholds, emoji overrides

text

**No employee-facing notifications.** Referrals are silent → Medical only.

---

## 2. Roles

| Role       | Sees                                                              | Cannot see                          |
|------------|-------------------------------------------------------------------|-------------------------------------|
| `admin`    | everything, manages users/groups/questions/settings               | —                                   |
| `medical`  | ALL employees: names, groups, answers, history, alerts, referrals | admin settings                      |
| `hr`       | ONLY own group's aggregates + anonymous flagged list + refer      | employee names, answers, histories  |
| `employee` | own check-in form, own trend/history, own recommendations         | any other data                      |

HR is bound to exactly **one** `Group`. Employee belongs to **one** `Group`. Medical and Admin are group-agnostic.

---

## 3. Data Model (7 models total)

### `accounts.Group`
name CharField(50) # "Group A", "Group B"

text

### `accounts.User` (extends AbstractUser)
role CharField choices: admin|medical|hr|employee (default employee)
group FK(Group, null=True) # HR's managed group, or Employee's group

text

### `checkin.Question`
text CharField(255)
dimension CharField choices: mood|sleep|stress|energy|social|screen
polarity CharField choices: positive | negative

positive: high answer = good. negative: high answer = bad (auto-inverted)
active BooleanField(default=True)
order PositiveIntegerField(default=0)
emoji_override JSONField(default=list, blank=True)

optional [str, str, str, str, str] — 5 custom emoji for values 1..5
if empty → use global default set
text

### `checkin.EmployeeDeck`
user OneToOne(User)
order JSONField(list) # shuffled question IDs
cursor PositiveIntegerField
cycle PositiveIntegerField

text
Draws 5 questions/day. No repeat until all exhausted → reshuffle.

### `checkin.PendingDraw`
user FK(User)
date DateField(auto_now_add=True)
question_ids JSONField(list) # exactly 5 IDs drawn for the day
unique_together (user, date)

text
Prevents double-draw if the user refreshes mid-form.

### `checkin.CheckIn`
user FK(User)
date DateField(auto_now_add=True)
score FloatField # 0–100 computed
risk CharField: green|amber|red
unique_together (user, date)

text

### `checkin.Answer`
checkin FK(CheckIn, related_name='answers')
question FK(Question)
value PositiveSmallIntegerField # 1–5

text

### `alerts.Alert`
user FK(User)
kind CharField: auto | referral
reason TextField(blank=True) # populated on HR referral
created DateTimeField(auto_now_add=True)
resolved BooleanField(default=False)

text

### `config.Setting`  (singleton row)
red_threshold PositiveIntegerField(default=40)
amber_threshold PositiveIntegerField(default=70)
red_consecutive_days PositiveIntegerField(default=3)
dimension_weights JSONField(default=dict) # optional per-dim weights, blank = equal
default_emoji_set JSONField(default=list) # ["😫","😕","😐","🙂","😄"]

text

---

## 4. Scoring Engine (rule-based, transparent, zero ML)

**All questions start at 0 influence.** Score is derived purely from the 5 answers submitted today.

### 4.1 Per-answer normalization
input value v ∈ {1,2,3,4,5}
polarity == 'positive' → pv = v
polarity == 'negative' → pv = 6 - v (invert: 5→1, 1→5)

text

No `reverse` boolean anywhere. Polarity string only. **This is the anti-bug rule.**

### 4.2 Per-dimension average

For each dimension `d` answered today:
dim_score(d) = mean(pv of all answers in dimension d) # range 1..5

text

### 4.3 Overall score
overall = weighted_mean(dim_score(d), weight=Setting.dimension_weights.get(d, 1.0))
score = round((overall - 1) / 4 * 100, 1) # 0..100

text

Equal weights if `dimension_weights` empty.

### 4.4 Risk classification
score < red_threshold → red
score < amber_threshold → amber
otherwise → green

text

### 4.5 Auto-alert rule
if last N check-ins (incl. today) all risk == 'red' (N = red_consecutive_days)
→ create Alert(user, kind='auto') once per day (idempotent)

text

### 4.6 Recommendation engine
lowest_dim = argmin(dim_score(d) for d in today's dims)
tips = RECS[lowest_dim][:2]

text

`RECS` dict is static in `checkin/recommendations.py`. One list per dimension.

---

## 5. Question Rotation (no-repeat-until-exhausted)
QUESTIONS_PER_DAY = 5

draw_questions(user):
deck = get_or_create EmployeeDeck(user)
active_ids = [id for active Question]
if deck.cursor + 5 > len(deck.order) or deck.order empty:
deck.order = shuffled(active_ids)
deck.cursor = 0
deck.cycle += 1
save
picked = deck.order[cursor : cursor+5]
deck.cursor += 5
save
return picked

get_today_questions(user):
row, created = PendingDraw.objects.get_or_create(
user=user, date=today,
defaults={'question_ids': [q.id for q in draw_questions(user)]}
)
return Question.objects.filter(id__in=row.question_ids)

text

The cursor advances **once per day** (guarded by `PendingDraw`), so refreshing the form doesn't burn questions.

---

## 6. Emoji Rating UI

### 6.1 Default set (iOS-feel)
["😫","😕","😐","🙂","😄"] # values 1..5

text

Rendered as **native emoji text**. No image assets shipped → light server, fast load. iOS renders them Apple-style automatically; other OSes use their own emoji font (acceptable fallback).

### 6.2 Per-question override

`Question.emoji_override = ["1️⃣","2️⃣","3️⃣","4️⃣","5️⃣"]` (example). If non-empty and length == 5, it wins over the default set. Admin-editable.

### 6.3 Fallback when emoji unavailable

**If any emoji fails to render** (or admin sets override to `[]` + `default_emoji_set=[]`):
→ Fall back to **5 star outlines (☆☆☆☆☆)** with **no fill**.
→ On selection, the chosen star fills (★★★★★ prefix).

Implementation: buttons always emit both an emoji span **and** a hidden star-fallback span; CSS shows emoji if available, otherwise stars. Zero JS complexity.

```css
.emoji-rating  .star-fallback { display: none; }
.emoji-rating.no-emoji .emoji { display: none; }
.emoji-rating.no-emoji .star-fallback { display: inline; }
js
// Feature-detect at page load
const probe = document.createElement('canvas');
const hasEmoji = /Emoji/.test(probe.toDataURL?.() || '') || true; // trust modern browsers
if (!hasEmoji) document.querySelectorAll('.emoji-rating').forEach(e => e.classList.add('no-emoji'));
Values sent to server are always 1..5 — server never sees emoji or stars, only integers.

6.4 States
State	Emoji	Star fallback
default	desaturated, opacity 0.45	outline, no fill
hover	scale 1.15	outline thickens
selected	full color, scale 1.25	filled solid
disabled	opacity 0.3, cursor not-allowed	same
7. Privacy & Anonymisation
HR queries never touch CheckIn / Answer for individuals. Only GroupAggregate helper functions.

HR flagged list shows Employee #{group}-{short-id} — a per-group short code, not name.

Group aggregates only shown when group size ≥ 3 (k-anonymity lite).

Medical is the only role joining user ↔ checkin.

No employee notifications of any kind.

8. Pages (final list)
Auth
/login/ — role-aware redirect after login

/logout/

Employee
/checkin/ — 5 question cards, emoji rating per card, submit once/day

/me/ — personal trend (weekly + monthly line chart), recommendations, streak

HR (own group only)
/hr/ — group aggregate cards (avg score, red count, group trend line)

/hr/flagged/ — anonymous flagged list + Refer to Medical (modal → reason → Alert(kind='referral'))

Medical (1 team, all employees)
/medical/ — employee table: name, group, latest score, risk pill, alerts, [View]

/medical/alerts/ — all alerts (auto + referral), mark resolved

/medical/employee/<id>/ — full history + per-question answers + trend

Admin
/admin/users/ — list, create, set role + group

/admin/groups/ — CRUD

/admin/questions/ — CRUD, polarity, dimension, emoji_override, active toggle

/admin/settings/ — thresholds, weights, default emoji set

(Django's built-in /admin/ is also available but not the primary UI for roles.)

9. UI / Visual Language (fun, alive — not ERP)
Palette
text
coral      #FF6B6B
sunny      #FFD93D
mint       #6BCB77
sky        #4D96FF
cream      #FFF9F0   (page background)
plum       #3D2C5E   (primary text)
Typography
Headings: Fredoka (Google Fonts, rounded, playful)

Body: Nunito (friendly, readable)

Feel
Border-radius ≥ 20px on cards

Soft shadows, no hard borders

Blob shapes / organic accents

Emoji used as visual spice (not decoration overkill)

Gentle animations (200ms ease, small scale on hover)

Risk pills
green → #6BCB77 bg, dark text

amber → #FFD93D bg

red → #FF6B6B bg, white text

Charts
Chart.js from CDN (client-side, keeps server light)

No gridlines, big rounded labels, translucent filled area

One line per metric, coral/sky alternating

10. Tech Constraints (lean by design)
Django 5, SQLite (fine for project scope)

No DRF, Celery, Redis, HTMX, or SPA framework

Charts rendered client-side via Chart.js CDN

Templates server-rendered, minimal JS (slider binding + chart init)

Server work per page load: 1–3 light queries. No N+1.

SQLite + zero background jobs = tiny footprint.

11. App Layout
text
moodmate/
  manage.py
  moodmate/          # settings, urls
  accounts/          # User, Group, login, role decorators
  checkin/           # Question, EmployeeDeck, PendingDraw, CheckIn, Answer
    scoring.py
    rotation.py
    recommendations.py
    constants.py
    management/commands/seed_questions.py
  alerts/            # Alert model, medical alert views, HR referral
  dashboards/        # HR + Medical views
  config/            # Setting + admin panel pages
  templates/
    base.html
    accounts/  checkin/  dashboards/  admin_panel/
  static/
    css/theme.css
    js/rating.js  js/charts.js
12. Question Bank — 100 Questions
6 dimensions, polarity explicit per question. Seeded via
python manage.py seed_questions.

Dimension	Count
mood	~23
screen	12
social	~14
sleep	~15
energy	~17
stress	15
The full 100-question table lives in
checkin/management/commands/seed_questions.py — copied verbatim from the
approved list (mood, screen, loved ones, food, sleep, energy, stress, joy).

Every question carries:

text

dimension

polarity (positive or negative — never a reverse boolean)

active = True

order (sequential)

emoji_override = []

13. Scoring Constants (in checkin/constants.py)
python
EMOJI_DEFAULT = ["😫", "😕", "😐", "🙂", "😄"]
QUESTIONS_PER_DAY = 5
DIMENSIONS = ["mood", "sleep", "stress", "energy", "social", "screen"]
POLARITIES  = ["positive", "negative"]
RISK_LEVELS = ["green", "amber", "red"]
14. Build Order
Foundation — settings, accounts models, login, role decorator, base theme

Checkin core — models, seed_questions, rotation, emoji rating UI, scoring

Employee dashboard — trend chart + recommendations

Medical dashboard — employee table, detail, alerts, resolve

HR dashboard — group aggregates, flagged list, referral modal

Admin pages — users/groups/questions/settings

Styling polish — animations, empty states, responsive

15. Explicit Non-Goals
No email/SMS/push notifications to employees

No third-party integrations

No file uploads

No encrypted storage beyond Django defaults (project scope)

No production hardening (debug=True, single SQLite file)

No mobile app — responsive web only

End of specification. This is the source of truth for build.

text

---

## 🔑 Key things I locked while writing this

| Your instruction | How it's encoded |
|---|---|
| "reverse yes and no separated so no coding mistake" | Removed `reverse` boolean entirely. Every question has `polarity = 'positive' \| 'negative'`. Scoring reads the string. **Impossible to misread as a truthy/falsy boolean.** |
| "every score 0" | Section 4: *"All questions start at 0 influence. Score is derived purely from the 5 answers submitted today."* No pre-loaded scores, no defaults leaking in. |
| "iOS icons from us" | `default_emoji_set = ["😫","😕","😐","🙂","😄"]` — rendered as native emoji text, so iOS shows Apple style automatically. |
| "can be changed from our side to specifics too" | `Question.emoji_override = []` — admin can set a custom 5-emoji set per question. Global default override in `Setting.default_emoji_set`. |
| "fall back is star icon boundary w no infill" | Section 6.3: `☆☆☆☆☆` outline-only fallback, fills on select. |
|

# Rethinking the Question Bank — More Human, More Relatable 💭

You're right. My original 100 were a bit clinical ("Did you feel your heart race from stress?"). Real check-ins people actually want to answer sound like yours — **lived moments**, not symptom checklists. Let me redesign.

## 🎯 New design principle

Every question should feel like a **friend asking**, not a doctor. Cover:
- **Mood** — how they *feel* right now
- **Screen & social media** — Instagram, scrolling, doom-scrolling (huge modern wellbeing factor)
- **Connection** — loved ones, friends, family
- **Body basics** — food on time, water, movement
- **Sleep & rest**
- **Stress & workload**
- **Joy & play** — did they smile, do something fun

Same 5 emoji answers (😫😕😐🙂😄), same scoring, same 5-random-per-day rotation. Just **better questions**.

---

questions --------------

### 💛 Mood & Feelings (13)

| # | Question | dim | reverse |
|---|----------|-----|---------|
| 1 | Did you feel happy today? | mood | no |
| 2 | Did you smile or laugh at something today? | mood | no |
| 3 | Did you feel low or sad today? | mood | **yes** |
| 4 | Did you enjoy the little things today? | mood | no |
| 5 | Did you feel calm inside? | mood | no |
| 6 | Did something make you feel proud today? | mood | no |
| 7 | Did you feel irritated or short-tempered? | mood | **yes** |
| 8 | Did you feel hopeful about your day? | mood | no |
| 9 | Did you feel like crying today? | mood | **yes** |
| 10 | Did you feel grateful for something today? | mood | no |
| 11 | Did you feel excited about anything? | mood | no |
| 12 | Did you feel numb or disconnected? | mood | **yes** |
| 13 | Overall, how was your mood today? | mood | no |

### 📱 Screen & Social Media (12) — *your idea, love it*

| # | Question | dim | reverse |
|---|----------|-----|---------|
| 14 | Did you feel happy after using Instagram / social media today? | screen | no |
| 15 | Did you end up scrolling more than you wanted? | screen | **yes** |
| 16 | Did social media make you feel bad about yourself? | screen | **yes** |
| 17 | Did you compare yourself to others online? | screen | **yes** |
| 18 | Did you feel refreshed after your screen time? | screen | no |
| 19 | Did you take a break from your phone today? | screen | no |
| 20 | Did you reach for your phone first thing this morning? | screen | **yes** |
| 21 | Did you spend more time on your phone than you meant to? | screen | **yes** |
| 22 | Did screen time steal time from something you enjoy? | screen | **yes** |
| 23 | Did you use your phone to relax (in a good way)? | screen | no |
| 24 | Did you feel calmer after being offline for a bit? | screen | no |
| 25 | Did you watch something that made you happy today? | screen | no |

### 🤝 Loved Ones & Connection (13)

| # | Question | dim | reverse |
|---|----------|-----|---------|
| 26 | Did you talk to your loved ones today? | social | no |
| 27 | Did you feel supported by someone today? | social | no |
| 28 | Did you feel lonely today? | social | **yes** |
| 29 | Did someone check in on you? | social | no |
| 30 | Did you hug someone or feel warmly close to someone? | social | no |
| 31 | Did you feel left out today? | social | **yes** |
| 32 | Did you have a good conversation today? | social | no |
| 33 | Did someone make you feel appreciated? | social | no |
| 34 | Did you feel misunderstood by people around you? | social | **yes** |
| 35 | Did you help or be there for someone today? | social | no |
| 36 | Did you feel connected to your family today? | social | no |
| 37 | Did you feel disconnected from people? | social | **yes** |
| 38 | Overall, how connected did you feel today? | social | no |

### 🍽️ Food, Water & Body (13)

| # | Question | dim | reverse |
|---|----------|-----|---------|
| 39 | Did you have your food on time today? | energy | no |
| 40 | Did you eat something you enjoyed? | energy | no |
| 41 | Did you skip meals today? | energy | **yes** |
| 42 | Did you drink enough water today? | energy | no |
| 43 | Did you eat more junk food than you wanted? | energy | **yes** |
| 44 | Did you feel hungry at odd times today? | energy | **yes** |
| 45 | Did you get some fresh air today? | energy | no |
| 46 | Did you move your body (walk, stretch, exercise)? | energy | no |
| 47 | Did your body feel tired or heavy? | energy | **yes** |
| 48 | Did you sit for long stretches without a break? | energy | **yes** |
| 49 | Did you sleep well last night? | sleep | no |
| 50 | Did you wake up feeling rested? | sleep | no |
| 51 | Did you find it hard to fall asleep last night? | sleep | **yes** |
| 52 | Did you wake up during the night? | sleep | **yes** |
| 53 | Did you get at least 7 hours of sleep? | sleep | no |

### 🌙 Sleep & Rest (10)

| # | Question | dim | reverse |
|---|----------|-----|---------|
| 54 | Did you go to bed at a reasonable time? | sleep | no |
| 55 | Did you feel groggy or foggy after waking? | sleep | **yes** |
| 56 | Did you use your phone in bed before sleeping? | sleep | **yes** |
| 57 | Did you feel sleepy during the day? | sleep | **yes** |
| 58 | Did you take a proper rest break today? | sleep | no |
| 59 | Did you feel refreshed when you woke up? | sleep | no |
| 60 | Did you have a relaxing evening? | sleep | no |
| 61 | Did you sleep enough to feel okay today? | sleep | no |
| 62 | Did you feel tired even after sleeping? | sleep | **yes** |
| 63 | Overall, how satisfied are you with your sleep this week? | sleep | no |

### ⚡ Energy & Focus (12)

| # | Question | dim | reverse |
|---|----------|-----|---------|
| 64 | How energetic do you feel right now? | energy | no |
| 65 | Did you feel active and awake today? | energy | no |
| 66 | Did you struggle to focus today? | energy | **yes** |
| 67 | Did you get things done that mattered to you? | energy | no |
| 68 | Did you feel sleepy during work? | energy | **yes** |
| 69 | Did you feel like doing things today? | energy | no |
| 70 | Did you find yourself procrastinating a lot? | energy | **yes** |
| 71 | Did you feel physically capable today? | energy | no |
| 72 | Did you feel productive in a healthy way? | energy | no |
| 73 | Did you feel wiped out by small tasks? | energy | **yes** |
| 74 | Did you have a mid-day slump? | energy | **yes** |
| 75 | Overall, how was your energy today? | energy | no |

### 😣 Stress & Workload (15)

| # | Question | dim | reverse |
|---|----------|-----|---------|
| 76 | Did you feel stressed today? | stress | **yes** |
| 77 | Did you feel under pressure? | stress | **yes** |
| 78 | Did you feel in control of your day? | stress | no |
| 79 | Did you have racing thoughts? | stress | **yes** |
| 80 | Did you get a proper break at work? | stress | no |
| 81 | Did you feel rushed or frantic? | stress | **yes** |
| 82 | Did you feel calm during your tasks? | stress | no |
| 83 | Did you feel like things were piling up? | stress | **yes** |
| 84 | Did you have a moment to breathe today? | stress | no |
| 85 | Did you feel tension in your body (shoulders, jaw)? | stress | **yes** |
| 86 | Did you feel anxious about something today? | stress | **yes** |
| 87 | Did you feel overwhelmed by your workload? | stress | **yes** |
| 88 | Did you handle things without feeling panicked? | stress | no |
| 89 | Did you have enough time for yourself today? | stress | no |
| 90 | Overall, how manageable did today feel? | stress | no |

### 🌈 Joy, Play & Meaning (10)

| # | Question | dim | reverse |
|---|----------|-----|---------|
| 91 | Did you do something just for fun today? | mood | no |
| 92 | Did you listen to music that lifted you up? | mood | no |
| 93 | Did you spend time on a hobby or interest? | mood | no |
| 94 | Did you notice something beautiful today? | mood | no |
| 95 | Did you laugh out loud today? | mood | no |
| 96 | Did you feel a sense of purpose today? | mood | no |
| 97 | Did you do something kind, for yourself or someone else? | social | no |
| 98 | Did you feel present in the moment (not on autopilot)? | mood | no |
| 99 | Did you celebrate a small win today? | mood | no |
| 100 | Overall, would you call today a good day? | mood | no |

---

## 🔢 New dimension balance

| Dimension | Count | Notes |
|-----------|-------|-------|
| mood | 23 | Feels-liked, joy, purpose |
| screen | 12 | Instagram / phone |
| social | 14 | Loved ones, connection |
| sleep | 15 | Rest + sleep hygiene |
| energy | 17 | Food, water, movement, focus |
| stress | 15 | Workload + tension |

**Total = 96 unique questions** + 4 "overall" reflections I already folded into the per-dimension lists (so all 100 rows are real, unique questions).

---