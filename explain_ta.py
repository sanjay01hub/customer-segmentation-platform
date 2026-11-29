"""Tamil text for the 'Why did sales change?' and 'What to do first' sections.
Please have a Tamil speaker check these."""
from translate import TA

TA.update({
    # page headings
    "Why did my sales change?": "என் விற்பனை ஏன் மாறியது?",
    "Main reasons": "முக்கிய காரணங்கள்",
    "Month against month": "மாதத்துடன் மாதம் ஒப்பீடு",
    "Products that changed most": "அதிகம் மாறிய பொருட்கள்",
    "Biggest drops": "அதிக வீழ்ச்சி", "Biggest gains": "அதிக வளர்ச்சி",
    "Change": "மாற்றம்",
    "What to do first": "முதலில் செய்ய வேண்டியவை",
    "Why this matters": "ஏன் முக்கியம்",
    "Impact": "தாக்கம்",
    "See why sales changed": "விற்பனை ஏன் மாறியது எனப் பார்",
    "Compare the latest full month with the month before, and see what to do first.": "சமீபத்திய முழு மாதத்தை அதற்கு முந்தைய மாதத்துடன் ஒப்பிட்டு, முதலில் என்ன செய்வது எனப் பாருங்கள்.",
    # table labels
    "Orders": "ஆர்டர்கள்", "Average order": "சராசரி ஆர்டர்",
    "Customers who bought": "வாங்கிய வாடிக்கையாளர்கள்", "Selling days": "விற்பனை நாட்கள்",
    # headline
    "Sales fell {pct}% from {prev} to {cur}: {a} down to {b}.": "{prev} முதல் {cur} வரை விற்பனை {pct}% குறைந்தது: {a} இலிருந்து {b} ஆனது.",
    "Sales rose {pct}% from {prev} to {cur}: {a} up to {b}.": "{prev} முதல் {cur} வரை விற்பனை {pct}% அதிகரித்தது: {a} இலிருந்து {b} ஆனது.",
    "Sales stayed about the same from {prev} to {cur}: {a} and {b}.": "{prev} முதல் {cur} வரை விற்பனை கிட்டத்தட்ட அதே அளவில் இருந்தது: {a} மற்றும் {b}.",
    # reasons
    "{n} customers who bought in {prev} did not buy in {cur}. Together they spent {amt} in {prev}.": "{prev} மாதத்தில் வாங்கிய {n} வாடிக்கையாளர்கள் {cur} மாதத்தில் வாங்கவில்லை. அவர்கள் {prev} மாதத்தில் மொத்தம் {amt} செலவிட்டிருந்தனர்.",
    "{k} of them had bought in 2 or more earlier months, so they were regular customers.": "அவர்களில் {k} பேர் முன்பு 2 அல்லது அதற்கு மேற்பட்ட மாதங்களில் வாங்கியவர்கள், அதாவது நிரந்தர வாடிக்கையாளர்கள்.",
    "Customers who came back spent {amt} less than in {prev}.": "மீண்டும் வந்த வாடிக்கையாளர்கள் {prev} மாதத்தை விட {amt} குறைவாகச் செலவிட்டனர்.",
    "Customers who came back spent {amt} more than in {prev}.": "மீண்டும் வந்த வாடிக்கையாளர்கள் {prev} மாதத்தை விட {amt} அதிகமாகச் செலவிட்டனர்.",
    "{n} new customers bought in {cur} and spent {amt}.": "{cur} மாதத்தில் {n} புதிய வாடிக்கையாளர்கள் வாங்கி {amt} செலவிட்டனர்.",
    "Sales with no customer ID were {amt} lower.": "வாடிக்கையாளர் எண் இல்லாத விற்பனை {amt} குறைவாக இருந்தது.",
    "Sales with no customer ID were {amt} higher.": "வாடிக்கையாளர் எண் இல்லாத விற்பனை {amt} அதிகமாக இருந்தது.",
    "{n} fewer orders ({a} in {prev}, {b} in {cur}), which is {amt} of sales.": "ஆர்டர்கள் {n} குறைந்தன ({prev} மாதத்தில் {a}, {cur} மாதத்தில் {b}); இது {amt} விற்பனைக்குச் சமம்.",
    "{n} more orders ({a} in {prev}, {b} in {cur}), which is {amt} of sales.": "ஆர்டர்கள் {n} அதிகரித்தன ({prev} மாதத்தில் {a}, {cur} மாதத்தில் {b}); இது {amt} விற்பனைக்குச் சமம்.",
    "Each order was smaller: {a} on average in {prev}, {b} in {cur}.": "ஒவ்வொரு ஆர்டரும் சிறியதாக இருந்தது: சராசரி {prev} மாதத்தில் {a}, {cur} மாதத்தில் {b}.",
    "Each order was bigger: {a} on average in {prev}, {b} in {cur}.": "ஒவ்வொரு ஆர்டரும் பெரியதாக இருந்தது: சராசரி {prev} மாதத்தில் {a}, {cur} மாதத்தில் {b}.",
    "The {k} products with the biggest drops ({names}) lost {amt} together.": "அதிகம் வீழ்ந்த {k} பொருட்கள் ({names}) சேர்ந்து {amt} இழந்தன.",
    "The {k} products with the biggest gains ({names}) added {amt} together.": "அதிகம் வளர்ந்த {k} பொருட்கள் ({names}) சேர்ந்து {amt} கூட்டின.",
    "{n} of the falling products had no stock left in your file: {names}.": "வீழ்ந்த பொருட்களில் {n} பொருட்கள் உங்கள் கோப்பில் இருப்பு இல்லாமல் இருந்தன: {names}.",
    "{cur} had {a} selling days against {b} in {prev}.": "{cur} மாதத்தில் {a} விற்பனை நாட்கள் இருந்தன; {prev} மாதத்தில் {b}.",
    "No single cause stands out. The change is spread across many customers and products.": "எந்த ஒரு காரணமும் தனித்து நிற்கவில்லை. மாற்றம் பல வாடிக்கையாளர்கள் மற்றும் பொருட்களில் பரவியுள்ளது.",
    "Sales were steady, so there is nothing big to explain.": "விற்பனை நிலையாக இருந்தது, எனவே விளக்க பெரிய மாற்றம் இல்லை.",
    # notes
    "Compared with {ly} a year earlier, {cur} sales are {pct}% higher.": "ஒரு வருடத்துக்கு முந்தைய {ly} உடன் ஒப்பிட்டால், {cur} விற்பனை {pct}% அதிகம்.",
    "Compared with {ly} a year earlier, {cur} sales are {pct}% lower.": "ஒரு வருடத்துக்கு முந்தைய {ly} உடன் ஒப்பிட்டால், {cur} விற்பனை {pct}% குறைவு.",
    "{m} is not finished, so it was left out.": "{m} மாதம் இன்னும் முடியவில்லை, எனவே சேர்க்கப்படவில்லை.",
    "Your file has no stock column, so stock-outs could not be checked.": "உங்கள் கோப்பில் இருப்பு நெடுவரிசை இல்லை, எனவே இருப்பு தீர்ந்ததைச் சரிபார்க்க முடியவில்லை.",
    "Your file has no customer column, so customers could not be checked.": "உங்கள் கோப்பில் வாடிக்கையாளர் நெடுவரிசை இல்லை, எனவே வாடிக்கையாளர்களைச் சரிபார்க்க முடியவில்லை.",
    # cannot explain
    "We need at least two full months of sales to explain a change. This file has {n}.": "மாற்றத்தை விளக்க குறைந்தது இரண்டு முழு மாத விற்பனை தேவை. இந்தக் கோப்பில் {n} உள்ளது.",
    "There are no sales in the month before {cur}, so there is nothing to compare with.": "{cur} மாதத்துக்கு முந்தைய மாதத்தில் விற்பனை இல்லை, எனவே ஒப்பிட எதுவும் இல்லை.",
    "This file does not have the columns needed to compare months.": "மாதங்களை ஒப்பிடத் தேவையான நெடுவரிசைகள் இந்தக் கோப்பில் இல்லை.",
    "We compare the latest full month with the month before it, using only the numbers in your file. Customers are split into those who stopped buying, new ones and those who kept buying. Orders and average order size show whether the change came from more orders or bigger orders. Products are compared month to month, and stock is checked if your file has a stock column. These are reasons found in your data. They show what moved, not proof of why customers acted as they did.": "உங்கள் கோப்பில் உள்ள எண்களை மட்டும் பயன்படுத்தி, சமீபத்திய முழு மாதத்தை அதற்கு முந்தைய மாதத்துடன் ஒப்பிடுகிறோம். வாடிக்கையாளர்கள் வாங்குவதை நிறுத்தியவர்கள், புதியவர்கள், தொடர்ந்து வாங்கியவர்கள் என பிரிக்கப்படுகிறார்கள். ஆர்டர்கள் மற்றும் சராசரி ஆர்டர் அளவு, மாற்றம் அதிக ஆர்டர்களால் வந்ததா அல்லது பெரிய ஆர்டர்களால் வந்ததா என்பதைக் காட்டும். பொருட்கள் மாதத்துக்கு மாதம் ஒப்பிடப்படும்; உங்கள் கோப்பில் இருப்பு நெடுவரிசை இருந்தால் இருப்பும் சரிபார்க்கப்படும். இவை உங்கள் தரவில் கண்ட காரணங்கள்; என்ன மாறியது என்பதைக் காட்டுகின்றன, வாடிக்கையாளர்கள் ஏன் அப்படிச் செய்தனர் என்பதற்கான நிரூபணம் அல்ல.",
    # actions
    "High priority": "அதிக முன்னுரிமை", "Medium priority": "நடுத்தர முன்னுரிமை", "Low priority": "குறைந்த முன்னுரிமை",
    "Win back your {segment} customers": "மீண்டும் கொண்டுவர: {segment}",
    "{n} customers (about {share}% of your sales) last bought around {days} days ago.": "{n} வாடிக்கையாளர்கள் (உங்கள் விற்பனையில் சுமார் {share}%) சுமார் {days} நாட்களுக்கு முன் கடைசியாக வாங்கினர்.",
    "They used to bring about {monthly} a month. If {rate}% of them come back, that is about {gain} more a month (estimate).": "அவர்கள் மாதம் சுமார் {monthly} கொண்டுவந்தனர். அவர்களில் {rate}% பேர் திரும்பினால், மாதம் சுமார் {gain} கூடுதலாகும் (மதிப்பீடு).",
    "Look after your {segment}": "கவனித்துக்கொள்ள: {segment}",
    "{n} customers bring {share}% of your sales.": "{n} வாடிக்கையாளர்கள் உங்கள் விற்பனையில் {share}% கொண்டுவருகின்றனர்.",
    "They bring about {monthly} a month. Losing them would hurt most, so thank them and give them early access to new items.": "அவர்கள் மாதம் சுமார் {monthly} கொண்டுவருகின்றனர். அவர்களை இழந்தால் பாதிப்பு அதிகம்; எனவே நன்றி சொல்லி புதிய பொருட்களை முதலில் வாங்கும் வாய்ப்பு கொடுங்கள்.",
    "Reorder now: {names}": "இப்போதே ஆர்டர் செய்யுங்கள்: {names}",
    "These products bring about {monthly} a month in sales that you could lose if they run out.": "இந்தப் பொருட்கள் மாதம் சுமார் {monthly} விற்பனை கொண்டுவருகின்றன; இருப்பு தீர்ந்தால் அதை இழக்க நேரிடும்.",
    "Move slow stock: start with {name}": "மெதுவாக விற்கும் பொருட்களை நகர்த்துங்கள்: {name} இல் தொடங்குங்கள்",
    "Not estimated in money. Selling it frees shelf space and cash. Idea: {idea}.": "பணத்தில் மதிப்பிடப்படவில்லை. இதை விற்றால் இடமும் பணமும் விடுபடும். யோசனை: {idea}.",
    "Actions.": "செயல்கள்.",
    "The money at stake is the group's average sales per month in this file. Estimates assume the share of customers shown comes back and spends as before. Priority is High when the money is 10% or more of monthly sales, Medium from 3%, otherwise Low.": "ஆபத்தில் உள்ள தொகை என்பது இந்தக் கோப்பில் அந்தக் குழுவின் மாதாந்திர சராசரி விற்பனை. காட்டப்பட்ட சதவீத வாடிக்கையாளர்கள் திரும்பி வந்து முன்பு போலவே செலவிடுவார்கள் என்று மதிப்பீடுகள் கருதுகின்றன. தொகை மாத விற்பனையில் 10% அல்லது அதற்கு மேல் இருந்தால் முன்னுரிமை அதிகம்; 3% முதல் நடுத்தரம்; இல்லையெனில் குறைவு.",
})
