# backend/quest_utils.py
import random
import requests
from datetime import datetime, timedelta


# Offline fallback quests
OFFLINE_QUESTS = {
    "daily": [
        # Physical (MMA, fitness, endurance)
        ("Shadowbox for 10 minutes", "physical"),
        ("Practice basic MMA kicks for 15 minutes", "physical"),
        ("Do 50 squats", "physical"),
        ("Run in place for 10 minutes", "physical"),
        ("Hold a wall-sit for 2 minutes", "physical"),
        ("Stretch your full body for 10 minutes", "physical"),
        ("Practice balance on one leg for 2 minutes", "physical"),
        ("Do 3 rounds of jump rope, 2 min each", "physical"),
        ("Pushup pyramid (1–10 reps, rest, back down)", "physical"),
        ("Shadow sparring with combos for 5 minutes", "physical"),

        # Mental (psychology, manipulation, mindset)
        ("Read 5 pages of a psychology book", "mental"),
        ("Write 3 persuasive arguments on any topic", "mental"),
        ("Analyze body language in a video", "mental"),
        ("Memorize a manipulation technique", "mental"),
        ("Practice speaking confidently for 2 min", "mental"),
        ("Write a counter-argument to your own opinion", "mental"),
        ("Reflect on 1 cognitive bias you noticed today", "mental"),
        ("Visualize a negotiation scenario", "mental"),
        ("Write 3 conversation openers", "mental"),
        ("Identify persuasion used in an ad", "mental"),

        # Financial (markets, content creation, side hustles)
        ("Check today’s stock market news", "financial"),
        ("Read one finance blog post", "financial"),
        ("Write one YouTube video idea", "financial"),
        ("Save ₹100 today", "financial"),
        ("Watch 1 video on digital marketing", "financial"),
        ("Research 1 freelancing site", "financial"),
        ("Plan one piece of content to post", "financial"),
        ("Check today’s crypto trends", "financial"),
        ("Find 1 internship opportunity online", "financial"),
        ("List 3 small side hustles to try", "financial"),

        # Growth / Learning
        ("Learn 3 new words", "growth"),
        ("Watch a tutorial on productivity", "growth"),
        ("Write down 3 life goals", "growth"),
        ("Practice typing for 10 minutes", "growth"),
        ("Read 5 pages of a self-improvement book", "growth"),
        ("Learn 1 keyboard shortcut", "growth"),
        ("Review your goals list", "growth"),
        ("Spend 10 min on a new language app", "growth"),
        ("Write a summary of something you learned", "growth"),
        ("Practice focus with 5 min no-phone time", "growth"),
    ],

    "weekly": [
        # Physical
        ("Spar with a friend for 15 minutes", "physical"),
        ("Go for a 5km jog", "physical"),
        ("Practice 3 MMA combos", "physical"),
        ("Attend 1 group fitness class", "physical"),
        ("Do 100 pushups across the day", "physical"),
        ("Learn 1 new grappling move", "physical"),
        ("Track your calories for a day", "physical"),
        ("Do a 1-hour sports activity", "physical"),
        ("Improve flexibility with 30 min yoga", "physical"),
        ("Test your stamina with 20 min nonstop cardio", "physical"),

        # Mental
        ("Read 20 pages of a psychology book", "mental"),
        ("Practice mirroring in conversation", "mental"),
        ("Memorize 5 manipulation techniques", "mental"),
        ("Record yourself giving a speech", "mental"),
        ("Do 3 roleplay scenarios (negotiation)", "mental"),
        ("Analyze 3 ads for persuasion tricks", "mental"),
        ("Write a journal on emotions felt this week", "mental"),
        ("Practice cold reading 3 people", "mental"),
        ("Learn 3 NLP techniques", "mental"),
        ("Watch 1 TED talk and summarize", "mental"),

        # Financial
        ("Track expenses for 7 days", "financial"),
        ("Save ₹1000 this week", "financial"),
        ("Research 1 stock deeply", "financial"),
        ("Write a 7-day YouTube content plan", "financial"),
        ("Try designing a thumbnail for YouTube", "financial"),
        ("Apply to 3 internships", "financial"),
        ("Read 2 blogs on content marketing", "financial"),
        ("List 5 affiliate programs to join", "financial"),
        ("Study 1 crypto whitepaper", "financial"),
        ("Set a weekly income goal", "financial"),

        # Growth
        ("Complete 1 online course lesson", "growth"),
        ("Read 1 non-fiction book chapter", "growth"),
        ("Try a productivity app for 1 week", "growth"),
        ("Create a 7-day habit tracker", "growth"),
        ("Write your weekly reflection", "growth"),
        ("Do 1 personal project for 1 hr", "growth"),
        ("Organize your study/work desk", "growth"),
        ("Learn 10 new vocabulary words", "growth"),
        ("Teach someone 1 thing you know", "growth"),
        ("Limit screen time to 1 hr less daily", "growth"),
    ],

    "monthly": [
        # Physical
        ("Complete 500 pushups in a month", "physical"),
        ("Train MMA for 8 sessions this month", "physical"),
        ("Run 30km across the month", "physical"),
        ("Track weight/body fat progress", "physical"),
        ("Do a monthly fitness challenge", "physical"),
        ("Record your shadowboxing video", "physical"),
        ("Master 1 new martial arts combo", "physical"),
        ("Join a sports event", "physical"),
        ("Stretch every day for a month", "physical"),
        ("Improve plank hold to 3 minutes", "physical"),

        # Mental
        ("Read 1 psychology book", "mental"),
        ("Master 1 persuasion method", "mental"),
        ("Write a 1000-word essay on manipulation", "mental"),
        ("Practice 5 NLP techniques weekly", "mental"),
        ("Create a vision board", "mental"),
        ("Analyze 10 conversations for persuasion", "mental"),
        ("Record and review your social skills", "mental"),
        ("Memorize 20 conversation openers", "mental"),
        ("Test 3 influence techniques on peers", "mental"),
        ("Do 4 deep journaling sessions", "mental"),

        # Financial
        ("Save ₹5000 this month", "financial"),
        ("Invest in 1 stock/crypto", "financial"),
        ("Launch a YouTube channel", "financial"),
        ("Post 8 pieces of content", "financial"),
        ("Apply to 5 internships", "financial"),
        ("Learn basics of marketing funnels", "financial"),
        ("Read 1 book on investing", "financial"),
        ("Research 3 companies’ strategies", "financial"),
        ("Build a side hustle income plan", "financial"),
        ("Write a monthly budget & stick to it", "financial"),

        # Growth
        ("Complete 1 full online course", "growth"),
        ("Read 2 books", "growth"),
        ("Build a personal website/portfolio", "growth"),
        ("Learn 30 new words", "growth"),
        ("Practice a new skill 30 min daily", "growth"),
        ("Create a 30-day reflection journal", "growth"),
        ("Network with 5 new people", "growth"),
        ("Try a 30-day challenge", "growth"),
        ("Reduce social media usage by 30%", "growth"),
        ("Document your monthly progress", "growth"),
    ]
}


# Example online resources
ONLINE_RESOURCES = {
    "daily": [
        {"title": "10-Minute Morning Workout", "category": "physical", "xp": 10},
        {"title": "Meditate for 10 Minutes", "category": "spiritual", "xp": 10},
        {"title": "Read 10 Pages of a Book", "category": "mental", "xp": 10},
        {"title": "Plan Your Budget for Today", "category": "financial", "xp": 10},
        {"title": "Stretch for 15 Minutes", "category": "physical", "xp": 10},
        {"title": "Practice Mindfulness", "category": "mental", "xp": 10},
        {"title": "Write 3 Things You're Grateful For", "category": "spiritual", "xp": 10},
        {"title": "Drink 2 Liters of Water", "category": "physical", "xp": 10},
        {"title": "Complete a Mini Brain Teaser", "category": "mental", "xp": 10},
        {"title": "Track Daily Expenses", "category": "financial", "xp": 10},
        {"title": "Take a 15-Minute Walk", "category": "physical", "xp": 10},
        {"title": "Declutter Your Workspace", "category": "mental", "xp": 10},
        {"title": "Evening Reflection Journal", "category": "spiritual", "xp": 10},
        {"title": "Try a Quick HIIT Session", "category": "physical", "xp": 10},
        {"title": "Learn a New Vocabulary Word", "category": "mental", "xp": 10},
        {"title": "Send a Thank You Message", "category": "spiritual", "xp": 10},
        {"title": "Save Money for Tomorrow", "category": "financial", "xp": 10},
        {"title": "Do 20 Pushups", "category": "physical", "xp": 10},
        {"title": "Practice Deep Breathing", "category": "spiritual", "xp": 10},
        {"title": "Plan Your Study Schedule", "category": "mental", "xp": 10},
       {"title": "10-Minute Morning Workout", "category": "physical", "xp": 10},
    {"title": "Stretch for 15 Minutes", "category": "physical", "xp": 10},
    {"title": "5-Minute HIIT Session", "category": "physical", "xp": 10},
    {"title": "20 Pushups", "category": "physical", "xp": 10},
    {"title": "15 Squats", "category": "physical", "xp": 10},
    {"title": "Take a 15-Minute Walk", "category": "physical", "xp": 10},
    {"title": "MMA Shadowboxing Drill", "category": "physical", "xp": 10},
    {"title": "Yoga for Beginners", "category": "physical", "xp": 10},
    {"title": "Jump Rope for 5 Minutes", "category": "physical", "xp": 10},
    {"title": "Core Strength Workout", "category": "physical", "xp": 10},

    # Mental
    {"title": "Meditate for 10 Minutes", "category": "mental", "xp": 10},
    {"title": "Read 10 Pages of a Book", "category": "mental", "xp": 10},
    {"title": "Brain Training Exercise", "category": "mental", "xp": 10},
    {"title": "Solve a Puzzle", "category": "mental", "xp": 10},
    {"title": "Practice Focused Breathing", "category": "mental", "xp": 10},
    {"title": "Learn One New Word", "category": "mental", "xp": 10},
    {"title": "Write Down Daily Goals", "category": "mental", "xp": 10},
    {"title": "Critical Thinking Exercise", "category": "mental", "xp": 10},
    {"title": "Mind Mapping Session", "category": "mental", "xp": 10},
    {"title": "Speed Reading Practice", "category": "mental", "xp": 10},

    # Financial
    {"title": "Track Daily Expenses", "category": "financial", "xp": 10},
    {"title": "Save ₹50 Today", "category": "financial", "xp": 10},
    {"title": "Check Stock Market Updates", "category": "financial", "xp": 10},
    {"title": "Plan a Daily Budget", "category": "financial", "xp": 10},
    {"title": "List Side Hustle Ideas", "category": "financial", "xp": 10},
    {"title": "Review Bank Account Transactions", "category": "financial", "xp": 10},
    {"title": "Watch a Finance Tutorial", "category": "financial", "xp": 10},
    {"title": "Analyze Spending Habits", "category": "financial", "xp": 10},
    {"title": "Check Credit Score", "category": "financial", "xp": 10},
    {"title": "Update Savings Tracker", "category": "financial", "xp": 10},

    # Spiritual
    {"title": "Daily Gratitude Journal", "category": "spiritual", "xp": 10},
    {"title": "Morning Prayer or Reflection", "category": "spiritual", "xp": 10},
    {"title": "Evening Meditation", "category": "spiritual", "xp": 10},
    {"title": "Read a Spiritual Text", "category": "spiritual", "xp": 10},
    {"title": "Affirm Positive Thoughts", "category": "spiritual", "xp": 10},
    {"title": "Practice Mindfulness", "category": "spiritual", "xp": 10},
    {"title": "Silent 10-Minute Reflection", "category": "spiritual", "xp": 10},
    {"title": "Say Thank You to Someone", "category": "spiritual", "xp": 10},
    {"title": "Visualize a Positive Day", "category": "spiritual", "xp": 10},
    {"title": "Practice Loving-Kindness Meditation", "category": "spiritual", "xp": 10},

    # More Physical
    {"title": "Leg Day Home Workout", "category": "physical", "xp": 10},
    {"title": "Pushup Variations", "category": "physical", "xp": 10},
    {"title": "Bodyweight Circuit", "category": "physical", "xp": 10},
    {"title": "Plyometric Workout", "category": "physical", "xp": 10},
    {"title": "Balance & Stability Training", "category": "physical", "xp": 10},

    # More Mental
    {"title": "Learn Microexpressions", "category": "mental", "xp": 10},
    {"title": "Problem Solving Challenge", "category": "mental", "xp": 10},
    {"title": "Cognitive Bias Awareness", "category": "mental", "xp": 10},
    {"title": "Memory Palace Practice", "category": "mental", "xp": 10},
    {"title": "Focus Enhancement Exercise", "category": "mental", "xp": 10},

    # More Financial
    {"title": "Research Investment Options", "category": "financial", "xp": 10},
    {"title": "Update Expense Spreadsheet", "category": "financial", "xp": 10},
    {"title": "Set Daily Financial Goal", "category": "financial", "xp": 10},
    {"title": "Watch Personal Finance Tips", "category": "financial", "xp": 10},
    {"title": "Plan a Savings Challenge", "category": "financial", "xp": 10},

    # More Spiritual
    {"title": "Practice Forgiveness", "category": "spiritual", "xp": 10},
    {"title": "Meditation for Stress Relief", "category": "spiritual", "xp": 10},
    {"title": "Deep Breathing Exercises", "category": "spiritual", "xp": 10},
    {"title": "Write a Positive Affirmation", "category": "spiritual", "xp": 10},
    {"title": "Reflect on Personal Growth", "category": "spiritual", "xp": 10},
    ],
    "weekly": [
        {"title": "Complete a 5km Run", "category": "physical", "xp": 50},
        {"title": "Read a Chapter of a Book", "category": "mental", "xp": 50},
        {"title": "Weekly Budget Review", "category": "financial", "xp": 50},
        {"title": "Attend a Meditation Session", "category": "spiritual", "xp": 50},
        {"title": "Try a New Workout Routine", "category": "physical", "xp": 50},
        {"title": "Solve 3 Brain Puzzles", "category": "mental", "xp": 50},
        {"title": "Reflect on Your Week", "category": "spiritual", "xp": 50},
        {"title": "Invest in a Stock or Crypto", "category": "financial", "xp": 50},
        {"title": "Do a Long Stretching Session", "category": "physical", "xp": 50},
        {"title": "Learn a New Skill", "category": "mental", "xp": 50},
        {"title": "Volunteer or Help Someone", "category": "spiritual", "xp": 50},
        {"title": "Save 5% of Weekly Income", "category": "financial", "xp": 50},
        # ... add up to 50 weekly quests
    ],
    "monthly": [
        {"title": "Complete a 30-Day Fitness Challenge", "category": "physical", "xp": 200},
        {"title": "Read a Full Book", "category": "mental", "xp": 200},
        {"title": "Monthly Savings Goal Achieved", "category": "financial", "xp": 200},
        {"title": "Attend a Spiritual Retreat or Workshop", "category": "spiritual", "xp": 200},
        {"title": "Increase Max Pushups or Pullups", "category": "physical", "xp": 200},
        {"title": "Master a Mental Skill (like Memory Palace)", "category": "mental", "xp": 200},
        {"title": "Complete a Month of Gratitude Journaling", "category": "spiritual", "xp": 200},
        {"title": "Invest in a New Asset", "category": "financial", "xp": 200},
        {"title": "Try Advanced Yoga or Mobility Workouts", "category": "physical", "xp": 200},
        {"title": "Achieve a Study or Learning Milestone", "category": "mental", "xp": 200},
        # ... add up to 50 monthly quests
    ]
}

# backend/quest_utils.py
import random
import requests
from datetime import datetime, timedelta

# ----------------- OFFLINE QUESTS -----------------
OFFLINE_QUESTS = {
    "daily": [
        ("Shadowbox for 10 minutes", "physical", 10),
        ("Read 5 pages of a psychology book", "mental", 10),
        ("Check today’s stock market news", "financial", 10),
        ("Learn 3 new words", "growth", 10),
        # Add more as needed
    ],
    "weekly": [
        ("Go for a 5km jog", "physical", 50),
        ("Read 20 pages of a psychology book", "mental", 50),
        ("Track expenses for 7 days", "financial", 50),
        ("Complete 1 online course lesson", "growth", 50),
    ],
    "monthly": [
        ("Complete 500 pushups in a month", "physical", 200),
        ("Read 1 psychology book", "mental", 200),
        ("Save ₹5000 this month", "financial", 200),
        ("Complete 1 full online course", "growth", 200),
    ]
}

# ----------------- ONLINE QUESTS -----------------
ONLINE_RESOURCES = {
    "daily": [
        {"title": "10-Minute Morning Workout", "category": "physical", "xp": 10},
        {"title": "Meditate for 10 Minutes", "category": "mental", "xp": 10},
        {"title": "Plan Your Budget for Today", "category": "financial", "xp": 10},
        {"title": "Learn a New Vocabulary Word", "category": "growth", "xp": 10},
    ],
    "weekly": [
        {"title": "Complete a 5km Run", "category": "physical", "xp": 50},
        {"title": "Read a Chapter of a Book", "category": "mental", "xp": 50},
        {"title": "Weekly Budget Review", "category": "financial", "xp": 50},
        {"title": "Try a New Skill", "category": "growth", "xp": 50},
    ],
    "monthly": [
        {"title": "Complete a 30-Day Fitness Challenge", "category": "physical", "xp": 200},
        {"title": "Read a Full Book", "category": "mental", "xp": 200},
        {"title": "Monthly Savings Goal Achieved", "category": "financial", "xp": 200},
        {"title": "Complete a Full Online Course", "category": "growth", "xp": 200},
    ]
}

# ----------------- HELPER FUNCTIONS -----------------
def has_internet():
    """Check if internet is available."""
    try:
        requests.get("https://www.google.com", timeout=3)
        return True
    except requests.RequestException:
        return False

def get_expiry(category):
    """Return expiry datetime and difficulty per category."""
    now = datetime.utcnow()
    if category == "daily":
        return now - timedelta(days=1), 3, "Easy"
    elif category == "weekly":
        return now - timedelta(weeks=1), 2, "Intermediate"
    else:  # monthly
        return now - timedelta(days=30), 1, "Hard"

# ----------------- CORE FUNCTIONS -----------------
def generate_quests(user_id, category, db, Quest):
    """
    Generate quests for a user in a specific category.
    Uses online resources if internet is available, else offline.
    """
    now = datetime.utcnow()
    expiry, limit, difficulty = get_expiry(category)

    # Get existing quests in this category
    existing = Quest.query.filter_by(user_id=user_id, category=category).all()

    # Remove expired quests individually
    for q in existing:
        if q.created_at < expiry:
            db.session.delete(q)
    db.session.commit()

    # Refresh the list after deletion
    existing = Quest.query.filter_by(user_id=user_id, category=category).all()
    if existing:
        return existing  # still active quests exist

    # Create new quests
    new_quests = []
    source = ONLINE_RESOURCES if has_internet() else OFFLINE_QUESTS
    options = source.get(category, [])
    random.shuffle(options)

    # Select quests up to limit
    selected = options[:limit]

    for item in selected:
        if isinstance(item, dict):  # online resource
            title, qtype, xp = item["title"], item["category"], item.get("xp", 10)
        else:  # offline tuple
            title, qtype, xp = item
        quest = Quest(
            user_id=user_id,
            title=title,
            category=category,
            type=qtype,
            difficulty=difficulty,
            xp=xp,
            created_at=now
        )
        db.session.add(quest)
        new_quests.append(quest)

    db.session.commit()
    return new_quests

def check_and_regenerate_quests(user_id, db, Quest):
    """
    Check all categories and regenerate quests if expired.
    Returns all active quests.
    """
    all_quests = []
    for category in ["daily", "weekly", "monthly"]:
        all_quests.extend(generate_quests(user_id, category, db, Quest))
    return all_quests