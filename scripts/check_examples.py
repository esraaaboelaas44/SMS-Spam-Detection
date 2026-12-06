from classifier import SpamClassifier

c = SpamClassifier('models')

examples = [
    ('Prize scam', 'SPAM', 'CONGRATULATIONS! You have won a £5000 prize. Call 08001234567 now to claim your reward.'),
    ('Prize scam', 'SPAM', 'WINNER!! You have been selected for a £2500 cash reward. Visit www.claim-prize.example.com to collect.'),
    ('Fake delivery or bank alert', 'SPAM', 'URGENT: Your parcel delivery failed. Pay £2.99 redelivery fee at www.post-office.example.com or call 09098765432.'),
    ('Fake delivery or bank alert', 'SPAM', 'BANK ALERT: Suspicious login detected. Verify your account at www.bank-security.example.com immediately.'),
    ('Premium-rate service', 'SPAM', 'Free entry to win an iPhone! Text WIN to 80086 now. Costs £1.50 per text plus network charges.'),
    ('Premium-rate service', 'SPAM', 'Call 09061234567 for your free horoscope reading. £1.50/min. 18+ only.'),
    ('Subscription or ringtone offer', 'SPAM', 'Get the latest ringtones! Text RING to 88008. £4.50/week subscription. Stop by texting STOP.'),
    ('Subscription or ringtone offer', 'SPAM', 'You are subscribed to Daily Jokes at £3/week. Text STOP to 88008 to cancel.'),
    ('Casual chat', 'HAM', 'Hey, are we still on for coffee tomorrow? Let me know what time works.'),
    ('Work or school', 'HAM', 'Can you send me the project notes from today? The deadline is Friday. Thanks!'),
    ('Appointment reminder', 'HAM', 'Reminder: Dentist appointment on Thursday at 3pm. Reply YES to confirm.'),
    ('Borderline', 'HAM', 'Call me when you get this, it is urgent but not an emergency.'),
]

for cat, expected, text in examples:
    res = c.predict(text)
    match = 'OK' if res['label'] == expected else 'MISMATCH'
    print(f'{match} [{res["label"]:4s} {res["spam_probability"]:.4f}] {cat}: {text[:80]}...')