import json

# Set to True later if you add API credits
USE_AI = False
MODEL = "claude-sonnet-5-5"

PLAYBOOK = {
    "Champions": [
        "Launch a VIP or early-access program with exclusive offers.",
        "Ask for reviews and referrals, and reward them with points or gifts.",
        "Cross-sell premium or new products, but avoid heavy discounts.",
    ],
    "Loyal customers": [
        "Offer a points-based loyalty program to increase order value.",
        "Send personalised product recommendations based on past orders.",
        "Offer bundle deals to move them toward Champion spend levels.",
    ],
    "Potential loyalists": [
        "Offer a membership or loyalty card so their next purchases are rewarded.",
        "Recommend products that go well with what they bought.",
        "Ask for feedback and make it easy to buy again.",
    ],
    "New customers": [
        "Send a thank-you message and a short guide to your best sellers.",
        "Give a small offer that is valid for their second purchase.",
        "Ask how they found you, and make the first experience smooth.",
    ],
    "Need attention": [
        "Send a limited-time offer before they drift away.",
        "Recommend items based on their past purchases.",
        "Remind them of products they bought last time.",
    ],
    "About to sleep": [
        "Send a friendly reminder with a seasonal or best-seller offer.",
        "Share something useful or new, not only discounts.",
        "Reconnect on WhatsApp before they forget you.",
    ],
    "At-risk": [
        "Send a win-back email with a time-limited discount.",
        "Run a short survey asking why they stopped buying.",
        "Retarget them with ads showing products they bought before.",
    ],
    "Lost": [
        "Try one low-cost win-back message and stop if there is no reply.",
        "Ask for feedback to learn why they left.",
        "Do not spend much money on them. Focus on groups that still buy.",
    ],
}

# Who to target first, and why
TARGET = {
    "Champions": ("Reward", "Protect these first. They bring the most money."),
    "Loyal customers": ("Grow", "Best chance to raise order value with bundles and points."),
    "Potential loyalists": ("Grow", "Recent buyers with room to grow. A nudge now can make them regulars."),
    "New customers": ("Nurture", "They just started buying. The second purchase decides if they stay."),
    "Need attention": ("Nurture", "Average buyers who are slowing down. Reach out before they drift."),
    "About to sleep": ("Win back", "They buy less often now. A reminder costs little."),
    "At-risk": ("Win back", "Contact these soon, before they are lost for good."),
    "Lost": ("Win back", "Gone for a long time. Try one cheap message, then move on."),
}


def _kind(name):
    for key in PLAYBOOK:
        if name.startswith(key):
            return key
    return "Need attention"


def rule_based_insights(segments):
    out = []
    for s in segments:
        kind = _kind(s["Segment"])
        summary = (
            f"This segment has {int(s['Customers']):,} customers "
            f"({float(s['Share'])}% of the base). They last bought about "
            f"{float(s['Recency']):.0f} days ago, place around "
            f"{float(s['Frequency']):.1f} orders and spend about "
            f"{float(s['Monetary']):,.0f} on average."
        )
        out.append({
            "segment": s["Segment"],
            "tag": TARGET[kind][0],
            "why": TARGET[kind][1],
            "summary": summary,
            "actions": PLAYBOOK[kind],
        })
    return out


def ai_insights(segments):
    from anthropic import Anthropic
    client = Anthropic()
    summary = [
        {
            "segment": s["Segment"],
            "customers": int(s["Customers"]),
            "share_percent": float(s["Share"]),
            "avg_days_since_last_purchase": float(s["Recency"]),
            "avg_orders": float(s["Frequency"]),
            "avg_total_spend": float(s["Monetary"]),
        }
        for s in segments
    ]
    prompt = (
        "You are a marketing analyst. Below are customer segments from an RFM "
        "analysis of a retail business.\n\n"
        f"{json.dumps(summary, indent=2)}\n\n"
        "For each segment, write a short explanation (2 sentences) of what these "
        "customers are like, and exactly 3 specific marketing actions.\n"
        "Reply with ONLY a JSON list, no other text and no code fences, in this form:\n"
        '[{"segment": "<exact segment name>", "summary": "...", '
        '"actions": ["...", "...", "..."]}]'
    )
    message = client.messages.create(
        model=MODEL,
        max_tokens=1500,
        messages=[{"role": "user", "content": prompt}],
    )
    text = message.content[0].text.strip()
    text = text.replace("```json", "").replace("```", "").strip()
    data = json.loads(text)
    for item in data:
        kind = _kind(item["segment"])
        item.setdefault("tag", TARGET[kind][0])
        item.setdefault("why", TARGET[kind][1])
    return data


def generate_insights(segments):
    if USE_AI:
        return ai_insights(segments)
    return rule_based_insights(segments)


# ---------------------------------------------------------------- message writer
MESSAGES = {
    "en": {
        "Champions": "Hi! Thank you for being one of our best customers at {shop}. As a thank you, you get early access to our new arrivals this week. Reply YES and we will keep your favourites ready.",
        "Loyal customers": "Hi! Thanks for shopping with {shop} again and again. Buy 2 items this week and get a special loyalty discount. See you soon!",
        "Potential loyalists": "Hi! Thanks for shopping at {shop}. Join our loyalty card and get a reward on your next purchase. See you soon!",
        "New customers": "Hi! Welcome to {shop}. Here is a small gift: 5% off your next order. Our best sellers are waiting for you!",
        "Need attention": "Hi! It has been a little while since your last visit to {shop}. Here is a special offer for you this week. Come and see what is new!",
        "About to sleep": "Hi! We have some new things at {shop} that you may like. Visit us this week and get a small offer on your next order.",
        "At-risk": "Hi! We miss you at {shop}. Here is 10% off your next order, valid this week only. Come back and see what is new!",
        "Lost": "Hi! It has been a long time since we saw you at {shop}. Could you tell us what we can do better? Reply and get a small thank-you offer.",
    },
    "ta": {
        "Champions": "வணக்கம்! {shop} கடையின் சிறந்த வாடிக்கையாளர்களில் ஒருவராக இருப்பதற்கு நன்றி. இந்த வாரம் எங்கள் புதிய பொருட்களை முதலில் பார்க்கும் வாய்ப்பு உங்களுக்கு. 'ஆம்' என்று பதிலளியுங்கள், உங்களுக்குப் பிடித்தவற்றை ஒதுக்கி வைக்கிறோம்.",
        "Loyal customers": "வணக்கம்! {shop} கடையில் தொடர்ந்து வாங்குவதற்கு நன்றி. இந்த வாரம் 2 பொருட்கள் வாங்கினால் சிறப்பு தள்ளுபடி கிடைக்கும். விரைவில் சந்திப்போம்!",
        "Potential loyalists": "வணக்கம்! {shop} கடையில் வாங்கியதற்கு நன்றி. எங்கள் விசுவாச அட்டையில் சேருங்கள், அடுத்த வாங்கலில் வெகுமதி பெறுங்கள். விரைவில் சந்திப்போம்!",
        "New customers": "வணக்கம்! {shop} கடைக்கு வரவேற்கிறோம். சிறிய பரிசாக அடுத்த ஆர்டருக்கு 5% தள்ளுபடி. எங்கள் அதிகம் விற்கும் பொருட்கள் உங்களுக்காகக் காத்திருக்கின்றன!",
        "Need attention": "வணக்கம்! {shop} கடைக்கு நீங்கள் வந்து சிறிது காலமாகிறது. இந்த வாரம் உங்களுக்கு ஒரு சிறப்புச் சலுகை. வந்து புதியவற்றைப் பாருங்கள்!",
        "About to sleep": "வணக்கம்! {shop} கடையில் உங்களுக்குப் பிடிக்கக்கூடிய புதியவை வந்துள்ளன. இந்த வாரம் வாருங்கள், அடுத்த ஆர்டருக்கு சிறிய சலுகை உண்டு.",
        "At-risk": "வணக்கம்! {shop} கடையில் உங்களைத் தவறவிடுகிறோம். அடுத்த ஆர்டருக்கு 10% தள்ளுபடி, இந்த வாரம் மட்டும். வந்து புதியவற்றைப் பாருங்கள்!",
        "Lost": "வணக்கம்! {shop} கடையில் உங்களைப் பார்த்து நீண்ட காலமாகிறது. நாங்கள் எதை மேம்படுத்தலாம் என்று சொல்ல முடியுமா? பதிலளித்தால் சிறிய நன்றிச் சலுகை கிடைக்கும்.",
    },
}


def messages_for(segments, lang="en"):
    """One ready-to-send message per customer group. {shop} is filled in by the page."""
    book = MESSAGES["ta" if lang == "ta" else "en"]
    return [{"segment": s["Segment"], "text": book[_kind(s["Segment"])]} for s in segments]
