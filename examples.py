"""
Example messages for the SMS Spam Detector API.
Each entry: (id, category, label_hint, text)
label_hint is the expected label (SPAM/HAM) for documentation.
"""
EXAMPLES = [
    {
        "id": 1,
        "category": "Prize scam",
        "label_hint": "SPAM",
        "text": "CONGRATULATIONS! You have won a £5000 prize. Call 08001234567 now to claim your reward."
    },
    {
        "id": 2,
        "category": "Prize scam",
        "label_hint": "SPAM",
        "text": "WINNER!! You have been selected for a £2500 cash reward. Visit www.claim-prize.example.com to collect."
    },
    {
        "id": 3,
        "category": "Fake delivery or bank alert",
        "label_hint": "SPAM",
        "text": "URGENT: Your parcel delivery failed. Pay £2.99 redelivery fee at www.post-office.example.com or call 09098765432."
    },
    {
        "id": 4,
        "category": "Fake delivery or bank alert",
        "label_hint": "SPAM",
        "text": "BANK ALERT: Suspicious login detected. Verify your account at www.bank-security.example.com immediately."
    },
    {
        "id": 5,
        "category": "Premium-rate service",
        "label_hint": "SPAM",
        "text": "Free entry to win an iPhone! Text WIN to 80086 now. Costs £1.50 per text plus network charges."
    },
    {
        "id": 6,
        "category": "Premium-rate service",
        "label_hint": "SPAM",
        "text": "Call 09061234567 for your free horoscope reading. £1.50/min. 18+ only."
    },
    {
        "id": 7,
        "category": "Subscription or ringtone offer",
        "label_hint": "SPAM",
        "text": "Get the latest ringtones! Text RING to 88008. £4.50/week subscription. Stop by texting STOP."
    },
    {
        "id": 8,
        "category": "Subscription or ringtone offer",
        "label_hint": "SPAM",
        "text": "You are subscribed to Daily Jokes at £3/week. Text STOP to 88008 to cancel."
    },
    {
        "id": 9,
        "category": "Casual chat",
        "label_hint": "HAM",
        "text": "Hey, are we still on for coffee tomorrow? Let me know what time works."
    },
    {
        "id": 10,
        "category": "Work or school",
        "label_hint": "HAM",
        "text": "Can you send me the project notes from today? The deadline is Friday. Thanks!"
    },
    {
        "id": 11,
        "category": "Appointment reminder",
        "label_hint": "HAM",
        "text": "Reminder: Dentist appointment on Thursday at 3pm. Reply YES to confirm."
    },
    {
        "id": 12,
        "category": "Borderline",
        "label_hint": "HAM",
        "text": "Call me when you get this, it is urgent but not an emergency."
    },
]


def get_examples():
    """Return the list of examples."""
    return EXAMPLES


def get_examples_by_category():
    """Return examples grouped by category."""
    grouped = {}
    for ex in EXAMPLES:
        grouped.setdefault(ex["category"], []).append(ex)
    return grouped