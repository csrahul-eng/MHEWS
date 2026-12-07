# 100 Hardcoded questions directly extracted from instruction.md
# Dimensions: mood, screen, social, energy, sleep, stress
# Polarity is strictly 'positive' or 'negative' (no boolean flags to avoid bugs)

QUESTIONS = [
    # Mood & Feelings (13)
    {"id": 1, "text": "Did you feel happy today?", "dimension": "mood", "polarity": "positive"},
    {"id": 2, "text": "Did you smile or laugh at something today?", "dimension": "mood", "polarity": "positive"},
    {"id": 3, "text": "Did you feel low or sad today?", "dimension": "mood", "polarity": "negative"},
    {"id": 4, "text": "Did you enjoy the little things today?", "dimension": "mood", "polarity": "positive"},
    {"id": 5, "text": "Did you feel calm inside?", "dimension": "mood", "polarity": "positive"},
    {"id": 6, "text": "Did something make you feel proud today?", "dimension": "mood", "polarity": "positive"},
    {"id": 7, "text": "Did you feel irritated or short-tempered?", "dimension": "mood", "polarity": "negative"},
    {"id": 8, "text": "Did you feel hopeful about your day?", "dimension": "mood", "polarity": "positive"},
    {"id": 9, "text": "Did you feel like crying today?", "dimension": "mood", "polarity": "negative"},
    {"id": 10, "text": "Did you feel grateful for something today?", "dimension": "mood", "polarity": "positive"},
    {"id": 11, "text": "Did you feel excited about anything?", "dimension": "mood", "polarity": "positive"},
    {"id": 12, "text": "Did you feel numb or disconnected?", "dimension": "mood", "polarity": "negative"},
    {"id": 13, "text": "Overall, how was your mood today?", "dimension": "mood", "polarity": "positive"},

    # Screen & Social Media (12)
    {"id": 14, "text": "Did you feel happy after using Instagram / social media today?", "dimension": "screen", "polarity": "positive"},
    {"id": 15, "text": "Did you end up scrolling more than you wanted?", "dimension": "screen", "polarity": "negative"},
    {"id": 16, "text": "Did social media make you feel bad about yourself?", "dimension": "screen", "polarity": "negative"},
    {"id": 17, "text": "Did you compare yourself to others online?", "dimension": "screen", "polarity": "negative"},
    {"id": 18, "text": "Did you feel refreshed after your screen time?", "dimension": "screen", "polarity": "positive"},
    {"id": 19, "text": "Did you take a break from your phone today?", "dimension": "screen", "polarity": "positive"},
    {"id": 20, "text": "Did you reach for your phone first thing this morning?", "dimension": "screen", "polarity": "negative"},
    {"id": 21, "text": "Did you spend more time on your phone than you meant to?", "dimension": "screen", "polarity": "negative"},
    {"id": 22, "text": "Did screen time steal time from something you enjoy?", "dimension": "screen", "polarity": "negative"},
    {"id": 23, "text": "Did you use your phone to relax (in a good way)?", "dimension": "screen", "polarity": "positive"},
    {"id": 24, "text": "Did you feel calmer after being offline for a bit?", "dimension": "screen", "polarity": "positive"},
    {"id": 25, "text": "Did you watch something that made you happy today?", "dimension": "screen", "polarity": "positive"},

    # Loved Ones & Connection (13)
    {"id": 26, "text": "Did you talk to your loved ones today?", "dimension": "social", "polarity": "positive"},
    {"id": 27, "text": "Did you feel supported by someone today?", "dimension": "social", "polarity": "positive"},
    {"id": 28, "text": "Did you feel lonely today?", "dimension": "social", "polarity": "negative"},
    {"id": 29, "text": "Did someone check in on you?", "dimension": "social", "polarity": "positive"},
    {"id": 30, "text": "Did you hug someone or feel warmly close to someone?", "dimension": "social", "polarity": "positive"},
    {"id": 31, "text": "Did you feel left out today?", "dimension": "social", "polarity": "negative"},
    {"id": 32, "text": "Did you have a good conversation today?", "dimension": "social", "polarity": "positive"},
    {"id": 33, "text": "Did someone make you feel appreciated?", "dimension": "social", "polarity": "positive"},
    {"id": 34, "text": "Did you feel misunderstood by people around you?", "dimension": "social", "polarity": "negative"},
    {"id": 35, "text": "Did you help or be there for someone today?", "dimension": "social", "polarity": "positive"},
    {"id": 36, "text": "Did you feel connected to your family today?", "dimension": "social", "polarity": "positive"},
    {"id": 37, "text": "Did you feel disconnected from people?", "dimension": "social", "polarity": "negative"},
    {"id": 38, "text": "Overall, how connected did you feel today?", "dimension": "social", "polarity": "positive"},

    # Food, Water & Body (13)
    {"id": 39, "text": "Did you have your food on time today?", "dimension": "energy", "polarity": "positive"},
    {"id": 40, "text": "Did you eat something you enjoyed?", "dimension": "energy", "polarity": "positive"},
    {"id": 41, "text": "Did you skip meals today?", "dimension": "energy", "polarity": "negative"},
    {"id": 42, "text": "Did you drink enough water today?", "dimension": "energy", "polarity": "positive"},
    {"id": 43, "text": "Did you eat more junk food than you wanted?", "dimension": "energy", "polarity": "negative"},
    {"id": 44, "text": "Did you feel hungry at odd times today?", "dimension": "energy", "polarity": "negative"},
    {"id": 45, "text": "Did you get some fresh air today?", "dimension": "energy", "polarity": "positive"},
    {"id": 46, "text": "Did you move your body (walk, stretch, exercise)?", "dimension": "energy", "polarity": "positive"},
    {"id": 47, "text": "Did your body feel tired or heavy?", "dimension": "energy", "polarity": "negative"},
    {"id": 48, "text": "Did you sit for long stretches without a break?", "dimension": "energy", "polarity": "negative"},
    {"id": 49, "text": "Did you sleep well last night?", "dimension": "sleep", "polarity": "positive"},
    {"id": 50, "text": "Did you wake up feeling rested?", "dimension": "sleep", "polarity": "positive"},
    {"id": 51, "text": "Did you find it hard to fall asleep last night?", "dimension": "sleep", "polarity": "negative"},

    # Sleep & Rest (12)
    {"id": 52, "text": "Did you wake up during the night?", "dimension": "sleep", "polarity": "negative"},
    {"id": 53, "text": "Did you get at least 7 hours of sleep?", "dimension": "sleep", "polarity": "positive"},
    {"id": 54, "text": "Did you go to bed at a reasonable time?", "dimension": "sleep", "polarity": "positive"},
    {"id": 55, "text": "Did you feel groggy or foggy after waking?", "dimension": "sleep", "polarity": "negative"},
    {"id": 56, "text": "Did you use your phone in bed before sleeping?", "dimension": "sleep", "polarity": "negative"},
    {"id": 57, "text": "Did you feel sleepy during the day?", "dimension": "sleep", "polarity": "negative"},
    {"id": 58, "text": "Did you take a proper rest break today?", "dimension": "sleep", "polarity": "positive"},
    {"id": 59, "text": "Did you feel refreshed when you woke up?", "dimension": "sleep", "polarity": "positive"},
    {"id": 60, "text": "Did you have a relaxing evening?", "dimension": "sleep", "polarity": "positive"},
    {"id": 61, "text": "Did you sleep enough to feel okay today?", "dimension": "sleep", "polarity": "positive"},
    {"id": 62, "text": "Did you feel tired even after sleeping?", "dimension": "sleep", "polarity": "negative"},
    {"id": 63, "text": "Overall, how satisfied are you with your sleep this week?", "dimension": "sleep", "polarity": "positive"},

    # Energy & Focus (12)
    {"id": 64, "text": "How energetic do you feel right now?", "dimension": "energy", "polarity": "positive"},
    {"id": 65, "text": "Did you feel active and awake today?", "dimension": "energy", "polarity": "positive"},
    {"id": 66, "text": "Did you struggle to focus today?", "dimension": "energy", "polarity": "negative"},
    {"id": 67, "text": "Did you get things done that mattered to you?", "dimension": "energy", "polarity": "positive"},
    {"id": 68, "text": "Did you feel sleepy during work?", "dimension": "energy", "polarity": "negative"},
    {"id": 69, "text": "Did you feel like doing things today?", "dimension": "energy", "polarity": "positive"},
    {"id": 70, "text": "Did you find yourself procrastinating a lot?", "dimension": "energy", "polarity": "negative"},
    {"id": 71, "text": "Did you feel physically capable today?", "dimension": "energy", "polarity": "positive"},
    {"id": 72, "text": "Did you feel productive in a healthy way?", "dimension": "energy", "polarity": "positive"},
    {"id": 73, "text": "Did you feel wiped out by small tasks?", "dimension": "energy", "polarity": "negative"},
    {"id": 74, "text": "Did you have a mid-day slump?", "dimension": "energy", "polarity": "negative"},
    {"id": 75, "text": "Overall, how was your energy today?", "dimension": "energy", "polarity": "positive"},

    # Stress & Workload (15)
    {"id": 76, "text": "Did you feel stressed today?", "dimension": "stress", "polarity": "negative"},
    {"id": 77, "text": "Did you feel under pressure?", "dimension": "stress", "polarity": "negative"},
    {"id": 78, "text": "Did you feel in control of your day?", "dimension": "stress", "polarity": "positive"},
    {"id": 79, "text": "Did you have racing thoughts?", "dimension": "stress", "polarity": "negative"},
    {"id": 80, "text": "Did you get a proper break at work?", "dimension": "stress", "polarity": "positive"},
    {"id": 81, "text": "Did you feel rushed or frantic?", "dimension": "stress", "polarity": "negative"},
    {"id": 82, "text": "Did you feel calm during your tasks?", "dimension": "stress", "polarity": "positive"},
    {"id": 83, "text": "Did you feel like things were piling up?", "dimension": "stress", "polarity": "negative"},
    {"id": 84, "text": "Did you have a moment to breathe today?", "dimension": "stress", "polarity": "positive"},
    {"id": 85, "text": "Did you feel tension in your body (shoulders, jaw)?", "dimension": "stress", "polarity": "negative"},
    {"id": 86, "text": "Did you feel anxious about something today?", "dimension": "stress", "polarity": "negative"},
    {"id": 87, "text": "Did you feel overwhelmed by your workload?", "dimension": "stress", "polarity": "negative"},
    {"id": 88, "text": "Did you handle things without feeling panicked?", "dimension": "stress", "polarity": "positive"},
    {"id": 89, "text": "Did you have enough time for yourself today?", "dimension": "stress", "polarity": "positive"},
    {"id": 90, "text": "Overall, how manageable did today feel?", "dimension": "stress", "polarity": "positive"},

    # Joy, Play & Meaning (10)
    {"id": 91, "text": "Did you do something just for fun today?", "dimension": "mood", "polarity": "positive"},
    {"id": 92, "text": "Did you listen to music that lifted you up?", "dimension": "mood", "polarity": "positive"},
    {"id": 93, "text": "Did you spend time on a hobby or interest?", "dimension": "mood", "polarity": "positive"},
    {"id": 94, "text": "Did you notice something beautiful today?", "dimension": "mood", "polarity": "positive"},
    {"id": 95, "text": "Did you laugh out loud today?", "dimension": "mood", "polarity": "positive"},
    {"id": 96, "text": "Did you feel a sense of purpose today?", "dimension": "mood", "polarity": "positive"},
    {"id": 97, "text": "Did you do something kind, for yourself or someone else?", "dimension": "social", "polarity": "positive"},
    {"id": 98, "text": "Did you feel present in the moment (not on autopilot)?", "dimension": "mood", "polarity": "positive"},
    {"id": 99, "text": "Did you celebrate a small win today?", "dimension": "mood", "polarity": "positive"},
    {"id": 100, "text": "Overall, would you call today a good day?", "dimension": "mood", "polarity": "positive"},
]

QUESTIONS_BY_ID = {q["id"]: q for q in QUESTIONS}
ALL_QUESTION_IDS = [q["id"] for q in QUESTIONS]
