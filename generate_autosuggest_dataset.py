"""
Generate Dummy Autosuggest User Logs Dataset
Following the specifications in autosuggest_dummy_dataset_instructions.md

Requirements:
- 5 unique users with multiple CVIDs each
- All Prefix and Suggestion values in English only (ASCII characters)
- 4 rows per EventId with positions 1-4
- 0 or 1 click per EventId
- Time increases within each CVID
- Distinct CTR behavior per user (0%, low, medium, high, very high)
- CVIDs stop immediately after a suggestion click
- CVIDs without clicks end with a complete full query
- Typing speed varies by user and correlates with CTR:
  - Low CTR users: fast typing (100-300ms between prefixes)
  - Medium CTR users: moderate typing (400-800ms)
  - High CTR users: slow typing (1-3 seconds)
"""

import csv
import random
from datetime import datetime, timedelta
import uuid

# Reference values from Sample Data.csv (English markets only for English-only content)
MARKETS = ['en-US', 'en-GB', 'en-IN', 'en-CA', 'en-AU']
UI_LANGUAGES = ['en']
REGIONS = ['us', 'gb', 'in', 'ca', 'au']

# 5 Unique Users with their locale settings, CTR behavior, and typing speed
# click_probability: probability of clicking in a CVID (0.0 = never, 1.0 = always)
# typing_speed_ms: (min, max) milliseconds between keystrokes
#   - Fast typers (low CTR): 100-300ms - don't look at suggestions
#   - Average typers (medium CTR): 400-800ms - occasionally look at suggestions
#   - Slow typers (high CTR): 1000-3000ms - read and click suggestions
USERS = [
    {'UserId': 'USER_001_SANDRA', 'Market': 'en-US', 'UiLanguage': 'en', 'Region': 'us', 
     'ctr_type': 'zero', 'click_probability': 0.0,
     'typing_speed_ms': (100, 300)},  # 0% CTR - fast typer, never clicks
    {'UserId': 'USER_002_JAMES', 'Market': 'en-GB', 'UiLanguage': 'en', 'Region': 'gb',
     'ctr_type': 'low', 'click_probability': 0.25,
     'typing_speed_ms': (150, 350)},  # Low CTR - fast typer, rarely clicks
    {'UserId': 'USER_003_PRIYA', 'Market': 'en-IN', 'UiLanguage': 'en', 'Region': 'in',
     'ctr_type': 'medium', 'click_probability': 0.50,
     'typing_speed_ms': (400, 800)},  # Medium CTR - average typer
    {'UserId': 'USER_004_MICHAEL', 'Market': 'en-CA', 'UiLanguage': 'en', 'Region': 'ca',
     'ctr_type': 'high', 'click_probability': 0.75,
     'typing_speed_ms': (1000, 2000)},  # High CTR - slow typer, often clicks
    {'UserId': 'USER_005_EMMA', 'Market': 'en-AU', 'UiLanguage': 'en', 'Region': 'au',
     'ctr_type': 'very_high', 'click_probability': 0.90,
     'typing_speed_ms': (1500, 3000)},  # Very high CTR - slowest typer, power user
]

# English-only conversation scenarios with full queries and their prefix progressions
# Each scenario has ordered prefixes to ensure proper typing sequence
CONVERSATION_SCENARIOS = [
    {
        'query': 'how to learn python programming',
        'prefixes': ['h', 'ho', 'how', 'how ', 'how t', 'how to', 'how to ', 'how to l', 'how to le', 'how to lea', 'how to lear', 'how to learn', 'how to learn ', 'how to learn p', 'how to learn py', 'how to learn pyt', 'how to learn pyth', 'how to learn pytho', 'how to learn python', 'how to learn python ', 'how to learn python p', 'how to learn python pr', 'how to learn python pro', 'how to learn python prog', 'how to learn python progr', 'how to learn python progra', 'how to learn python program', 'how to learn python programm', 'how to learn python programmi', 'how to learn python programmin', 'how to learn python programming'],
        'suggestions_by_prefix': {
            'h': ['how to improve my productivity', 'how does machine learning work', 'help me write an email', 'how to cook pasta'],
            'ho': ['how to learn a new language', 'how does blockchain work', 'how to meditate properly', 'how to invest in stocks'],
            'how': ['how to learn python', 'how to cook healthy meals', 'how to start a business', 'how to improve sleep quality'],
            'how ': ['how do i create a budget', 'how can i learn to code', 'how to be more productive', 'how does AI work'],
            'how t': ['how to learn python programming', 'how to cook healthy meals', 'how to start investing', 'how to improve memory'],
            'how to': ['how to learn python programming', 'how to start a podcast', 'how to lose weight safely', 'how to learn guitar'],
            'how to ': ['how to learn python programming', 'how to write better code', 'how to improve communication skills', 'how to manage stress'],
            'how to l': ['how to learn python programming', 'how to lose weight naturally', 'how to learn a new skill fast', 'how to live a healthier life'],
            'how to le': ['how to learn python programming', 'how to learn machine learning', 'how to learn web development', 'how to learn data science'],
            'how to lea': ['how to learn python programming', 'how to learn javascript quickly', 'how to learn react from scratch', 'how to learn sql basics'],
            'how to lear': ['how to learn python programming', 'how to learn coding for beginners', 'how to learn data analysis', 'how to learn cloud computing'],
            'how to learn': ['how to learn python programming', 'how to learn python for data science', 'how to learn python from scratch', 'how to learn python fast'],
            'how to learn ': ['how to learn python programming', 'how to learn python basics', 'how to learn python online', 'how to learn python free'],
            'how to learn p': ['how to learn python programming', 'how to learn python step by step', 'how to learn python quickly', 'how to learn programming'],
            'how to learn py': ['how to learn python programming', 'how to learn python from scratch', 'how to learn python coding', 'how to learn python language'],
            'how to learn pyt': ['how to learn python programming', 'how to learn python tutorials', 'how to learn python effectively', 'how to learn python easily'],
            'how to learn pyth': ['how to learn python programming', 'how to learn python for beginners', 'how to learn python fast', 'how to learn python well'],
            'how to learn pytho': ['how to learn python programming', 'how to learn python development', 'how to learn python scripting', 'how to learn python automation'],
            'how to learn python': ['how to learn python programming', 'how to learn python for data science', 'how to learn python web development', 'how to learn python machine learning'],
            'how to learn python ': ['how to learn python programming', 'how to learn python programming basics', 'how to learn python programming fast', 'how to learn python programming online'],
            'how to learn python p': ['how to learn python programming', 'how to learn python programming from scratch', 'how to learn python programming step by step', 'how to learn python programming for free'],
            'how to learn python pr': ['how to learn python programming', 'how to learn python programming quickly', 'how to learn python programming easily', 'how to learn python programming well'],
            'how to learn python pro': ['how to learn python programming', 'how to learn python programming tutorials', 'how to learn python programming course', 'how to learn python programming book'],
            'how to learn python prog': ['how to learn python programming', 'how to learn python programming language', 'how to learn python programming skills', 'how to learn python programming tips'],
            'how to learn python progr': ['how to learn python programming', 'how to learn python programming guide', 'how to learn python programming roadmap', 'how to learn python programming path'],
            'how to learn python progra': ['how to learn python programming', 'how to learn python programming resources', 'how to learn python programming materials', 'how to learn python programming tools'],
            'how to learn python program': ['how to learn python programming', 'how to learn python programming effectively', 'how to learn python programming efficiently', 'how to learn python programming properly'],
            'how to learn python programm': ['how to learn python programming', 'how to learn python programming complete', 'how to learn python programming full', 'how to learn python programming comprehensive'],
            'how to learn python programmi': ['how to learn python programming', 'how to learn python programming now', 'how to learn python programming today', 'how to learn python programming start'],
            'how to learn python programmin': ['how to learn python programming', 'how to learn python programming beginner', 'how to learn python programming advanced', 'how to learn python programming intermediate'],
            'how to learn python programming': ['how to learn python programming', 'how to learn python programming 2026', 'how to learn python programming best way', 'how to learn python programming ultimate guide'],
        },
        'previous_query': 'best programming languages 2026'
    },
    {
        'query': 'what is machine learning',
        'prefixes': ['w', 'wh', 'wha', 'what', 'what ', 'what i', 'what is', 'what is ', 'what is m', 'what is ma', 'what is mac', 'what is mach', 'what is machi', 'what is machin', 'what is machine', 'what is machine ', 'what is machine l', 'what is machine le', 'what is machine lea', 'what is machine lear', 'what is machine learn', 'what is machine learni', 'what is machine learnin', 'what is machine learning'],
        'suggestions_by_prefix': {
            'w': ['what is the weather today', 'why is the sky blue', 'what time is it in london', 'where can i find good recipes'],
            'wh': ['what is artificial intelligence', 'why do we dream', 'what causes climate change', 'where should i travel next'],
            'wha': ['what is machine learning', 'what is the capital of france', 'what are the best movies of 2026', 'what causes headaches'],
            'what': ['what is machine learning', 'what is deep learning', 'what is natural language processing', 'what is computer vision'],
            'what ': ['what is machine learning', 'what is the difference between AI and ML', 'what is neural network', 'what is data science'],
            'what i': ['what is machine learning', 'what is artificial intelligence', 'what is python used for', 'what is cloud computing'],
            'what is': ['what is machine learning', 'what is deep learning used for', 'what is tensorflow', 'what is pytorch'],
            'what is ': ['what is machine learning', 'what is machine learning used for', 'what is machine learning in simple terms', 'what is machine learning examples'],
            'what is m': ['what is machine learning', 'what is machine learning algorithms', 'what is ML engineering', 'what is model training'],
            'what is ma': ['what is machine learning', 'what is machine learning vs AI', 'what is machine learning python', 'what is machine learning models'],
            'what is mac': ['what is machine learning', 'what is machine learning basics', 'what is machine learning definition', 'what is machine learning concept'],
            'what is mach': ['what is machine learning', 'what is machine learning explained', 'what is machine learning simple', 'what is machine learning overview'],
            'what is machi': ['what is machine learning', 'what is machine learning introduction', 'what is machine learning fundamentals', 'what is machine learning principles'],
            'what is machin': ['what is machine learning', 'what is machine learning tutorial', 'what is machine learning course', 'what is machine learning guide'],
            'what is machine': ['what is machine learning', 'what is machine learning for beginners', 'what is machine learning applications', 'what is machine learning uses'],
            'what is machine ': ['what is machine learning', 'what is machine learning technology', 'what is machine learning science', 'what is machine learning field'],
            'what is machine l': ['what is machine learning', 'what is machine learning types', 'what is machine learning categories', 'what is machine learning methods'],
            'what is machine le': ['what is machine learning', 'what is machine learning techniques', 'what is machine learning approaches', 'what is machine learning strategies'],
            'what is machine lea': ['what is machine learning', 'what is machine learning process', 'what is machine learning workflow', 'what is machine learning pipeline'],
            'what is machine lear': ['what is machine learning', 'what is machine learning framework', 'what is machine learning library', 'what is machine learning tool'],
            'what is machine learn': ['what is machine learning', 'what is machine learning algorithm types', 'what is machine learning model types', 'what is machine learning classification'],
            'what is machine learni': ['what is machine learning', 'what is machine learning regression', 'what is machine learning clustering', 'what is machine learning prediction'],
            'what is machine learnin': ['what is machine learning', 'what is machine learning training', 'what is machine learning testing', 'what is machine learning validation'],
            'what is machine learning': ['what is machine learning', 'what is machine learning 2026', 'what is machine learning complete guide', 'what is machine learning explained simply'],
        },
        'previous_query': ''
    },
    {
        'query': 'best restaurants near me',
        'prefixes': ['b', 'be', 'bes', 'best', 'best ', 'best r', 'best re', 'best res', 'best rest', 'best resta', 'best restau', 'best restaur', 'best restaura', 'best restauran', 'best restaurant', 'best restaurants', 'best restaurants ', 'best restaurants n', 'best restaurants ne', 'best restaurants nea', 'best restaurants near', 'best restaurants near ', 'best restaurants near m', 'best restaurants near me'],
        'suggestions_by_prefix': {
            'b': ['best movies on netflix', 'best books to read', 'best travel destinations', 'best workout routines'],
            'be': ['best restaurants in my area', 'best coffee shops nearby', 'best hiking trails', 'best pizza places'],
            'bes': ['best restaurants near me', 'best sushi restaurants', 'best italian restaurants', 'best mexican food'],
            'best': ['best restaurants near me', 'best brunch spots', 'best fine dining', 'best cheap eats'],
            'best ': ['best restaurants near me', 'best restaurants for date night', 'best restaurants with outdoor seating', 'best restaurants for families'],
            'best r': ['best restaurants near me', 'best ramen places', 'best rooftop restaurants', 'best romantic restaurants'],
            'best re': ['best restaurants near me', 'best restaurants downtown', 'best restaurants for lunch', 'best restaurants open late'],
            'best res': ['best restaurants near me', 'best restaurants for dinner', 'best restaurants for groups', 'best restaurants for brunch'],
            'best rest': ['best restaurants near me', 'best restaurants in the city', 'best restaurants for couples', 'best restaurants for business'],
            'best resta': ['best restaurants near me', 'best restaurants with views', 'best restaurants with music', 'best restaurants with patio'],
            'best restau': ['best restaurants near me', 'best restaurants for birthday', 'best restaurants for anniversary', 'best restaurants for celebration'],
            'best restaur': ['best restaurants near me', 'best restaurants affordable', 'best restaurants upscale', 'best restaurants casual'],
            'best restaura': ['best restaurants near me', 'best restaurants family friendly', 'best restaurants kid friendly', 'best restaurants pet friendly'],
            'best restauran': ['best restaurants near me', 'best restaurants open now', 'best restaurants open today', 'best restaurants open tonight'],
            'best restaurant': ['best restaurants near me', 'best restaurants nearby', 'best restaurants around me', 'best restaurants close by'],
            'best restaurants': ['best restaurants near me', 'best restaurants in my location', 'best restaurants in this area', 'best restaurants around here'],
            'best restaurants ': ['best restaurants near me', 'best restaurants near my location', 'best restaurants near current location', 'best restaurants near this place'],
            'best restaurants n': ['best restaurants near me', 'best restaurants nearby open', 'best restaurants nearby now', 'best restaurants nearby today'],
            'best restaurants ne': ['best restaurants near me', 'best restaurants near downtown', 'best restaurants near center', 'best restaurants near park'],
            'best restaurants nea': ['best restaurants near me', 'best restaurants near home', 'best restaurants near work', 'best restaurants near hotel'],
            'best restaurants near': ['best restaurants near me', 'best restaurants near my address', 'best restaurants near my place', 'best restaurants near my house'],
            'best restaurants near ': ['best restaurants near me', 'best restaurants near me now', 'best restaurants near me open', 'best restaurants near me today'],
            'best restaurants near m': ['best restaurants near me', 'best restaurants near me for dinner', 'best restaurants near me for lunch', 'best restaurants near me for brunch'],
            'best restaurants near me': ['best restaurants near me', 'best restaurants near me 2026', 'best restaurants near me top rated', 'best restaurants near me highly recommended'],
        },
        'previous_query': 'things to do this weekend'
    },
    {
        'query': 'create an image of a sunset',
        'prefixes': ['c', 'cr', 'cre', 'crea', 'creat', 'create', 'create ', 'create a', 'create an', 'create an ', 'create an i', 'create an im', 'create an ima', 'create an imag', 'create an image', 'create an image ', 'create an image o', 'create an image of', 'create an image of ', 'create an image of a', 'create an image of a ', 'create an image of a s', 'create an image of a su', 'create an image of a sun', 'create an image of a suns', 'create an image of a sunse', 'create an image of a sunset'],
        'suggestions_by_prefix': {
            'c': ['create an image of mountains', 'can you help me with homework', 'convert pdf to word', 'calculate my monthly budget'],
            'cr': ['create an image of a beach', 'create a presentation', 'create a resume template', 'create a workout plan'],
            'cre': ['create an image of a sunset', 'create an image of a forest', 'create an image of a city', 'create an image of space'],
            'crea': ['create an image of a sunset', 'create a logo for my business', 'create a meal plan', 'create a study schedule'],
            'creat': ['create an image of a sunset', 'create an image of mountains at dawn', 'create an image of ocean waves', 'create an image of northern lights'],
            'create': ['create an image of a sunset', 'create an image of a tropical island', 'create an image of a snowy landscape', 'create an image of a rainforest'],
            'create ': ['create an image of a sunset', 'create an image of a sunset over the ocean', 'create an image of a sunset in the mountains', 'create an image of a golden sunset'],
            'create a': ['create an image of a sunset', 'create an image of a sunset beach', 'create an image of a sunset cityscape', 'create an image of a sunset with clouds'],
            'create an': ['create an image of a sunset', 'create an image of a stunning sunset', 'create an image of a peaceful sunset', 'create an image of a dramatic sunset'],
            'create an ': ['create an image of a sunset', 'create an image of a colorful sunset', 'create an image of a romantic sunset', 'create an image of a serene sunset'],
            'create an i': ['create an image of a sunset', 'create an image of a beautiful sunset', 'create an image of a vibrant sunset', 'create an image of a calm sunset'],
            'create an im': ['create an image of a sunset', 'create an image of a warm sunset', 'create an image of a bright sunset', 'create an image of a soft sunset'],
            'create an ima': ['create an image of a sunset', 'create an image of a glowing sunset', 'create an image of a fiery sunset', 'create an image of a pink sunset'],
            'create an imag': ['create an image of a sunset', 'create an image of a orange sunset', 'create an image of a purple sunset', 'create an image of a red sunset'],
            'create an image': ['create an image of a sunset', 'create an image of a tropical sunset', 'create an image of a desert sunset', 'create an image of a ocean sunset'],
            'create an image ': ['create an image of a sunset', 'create an image of a mountain sunset', 'create an image of a beach sunset', 'create an image of a city sunset'],
            'create an image o': ['create an image of a sunset', 'create an image of a lake sunset', 'create an image of a river sunset', 'create an image of a forest sunset'],
            'create an image of': ['create an image of a sunset', 'create an image of a countryside sunset', 'create an image of a island sunset', 'create an image of a horizon sunset'],
            'create an image of ': ['create an image of a sunset', 'create an image of a scenic sunset', 'create an image of a breathtaking sunset', 'create an image of a majestic sunset'],
            'create an image of a': ['create an image of a sunset', 'create an image of a stunning sunset view', 'create an image of a peaceful sunset scene', 'create an image of a beautiful sunset sky'],
            'create an image of a ': ['create an image of a sunset', 'create an image of a sunset reflection', 'create an image of a sunset silhouette', 'create an image of a sunset panorama'],
            'create an image of a s': ['create an image of a sunset', 'create an image of a summer sunset', 'create an image of a spring sunset', 'create an image of a serene sunset'],
            'create an image of a su': ['create an image of a sunset', 'create an image of a sunny sunset', 'create an image of a sublime sunset', 'create an image of a surreal sunset'],
            'create an image of a sun': ['create an image of a sunset', 'create an image of a sunlit sunset', 'create an image of a sundrenched sunset', 'create an image of a sunburst sunset'],
            'create an image of a suns': ['create an image of a sunset', 'create an image of a sunshine sunset', 'create an image of a sunscape sunset', 'create an image of a sundown sunset'],
            'create an image of a sunse': ['create an image of a sunset', 'create an image of a sunset glow', 'create an image of a sunset haze', 'create an image of a sunset blaze'],
            'create an image of a sunset': ['create an image of a sunset', 'create an image of a sunset 2026', 'create an image of a sunset photorealistic', 'create an image of a sunset artistic'],
        },
        'previous_query': 'how to edit photos'
    },
    {
        'query': 'explain quantum computing',
        'prefixes': ['e', 'ex', 'exp', 'expl', 'expla', 'explai', 'explain', 'explain ', 'explain q', 'explain qu', 'explain qua', 'explain quan', 'explain quant', 'explain quantu', 'explain quantum', 'explain quantum ', 'explain quantum c', 'explain quantum co', 'explain quantum com', 'explain quantum comp', 'explain quantum compu', 'explain quantum comput', 'explain quantum computi', 'explain quantum computin', 'explain quantum computing'],
        'suggestions_by_prefix': {
            'e': ['explain artificial intelligence', 'explain blockchain technology', 'explain climate change', 'explain how vaccines work'],
            'ex': ['explain quantum physics', 'explain the theory of relativity', 'explain how computers work', 'explain machine learning'],
            'exp': ['explain quantum computing', 'explain cryptocurrency', 'explain how the internet works', 'explain neural networks'],
            'expl': ['explain quantum computing', 'explain quantum mechanics', 'explain quantum entanglement', 'explain quantum physics simply'],
            'expla': ['explain quantum computing', 'explain quantum computing to a beginner', 'explain quantum computing applications', 'explain quantum computing vs classical'],
            'explai': ['explain quantum computing', 'explain quantum computing in simple terms', 'explain quantum computing advantages', 'explain quantum computing challenges'],
            'explain': ['explain quantum computing', 'explain quantum computing basics', 'explain quantum computing for kids', 'explain quantum computing future'],
            'explain ': ['explain quantum computing', 'explain quantum computing like im 5', 'explain quantum computing use cases', 'explain quantum computing history'],
            'explain q': ['explain quantum computing', 'explain quantum bits', 'explain quantum supremacy', 'explain quantum algorithms'],
            'explain qu': ['explain quantum computing', 'explain quantum computing simply', 'explain quantum computing principles', 'explain quantum computing research'],
            'explain qua': ['explain quantum computing', 'explain quantum computing technology', 'explain quantum computing science', 'explain quantum computing theory'],
            'explain quan': ['explain quantum computing', 'explain quantum computing hardware', 'explain quantum computing software', 'explain quantum computing systems'],
            'explain quant': ['explain quantum computing', 'explain quantum computing companies', 'explain quantum computing industry', 'explain quantum computing market'],
            'explain quantu': ['explain quantum computing', 'explain quantum computing developments', 'explain quantum computing breakthroughs', 'explain quantum computing innovations'],
            'explain quantum': ['explain quantum computing', 'explain quantum computing potential', 'explain quantum computing impact', 'explain quantum computing revolution'],
            'explain quantum ': ['explain quantum computing', 'explain quantum computing for dummies', 'explain quantum computing overview', 'explain quantum computing introduction'],
            'explain quantum c': ['explain quantum computing', 'explain quantum computing concepts', 'explain quantum computing components', 'explain quantum computing capabilities'],
            'explain quantum co': ['explain quantum computing', 'explain quantum computing complexity', 'explain quantum computing calculations', 'explain quantum computing cores'],
            'explain quantum com': ['explain quantum computing', 'explain quantum computing comparison', 'explain quantum computing competition', 'explain quantum computing commercialization'],
            'explain quantum comp': ['explain quantum computing', 'explain quantum computing comprehensively', 'explain quantum computing completely', 'explain quantum computing clearly'],
            'explain quantum compu': ['explain quantum computing', 'explain quantum computing computation', 'explain quantum computing computer', 'explain quantum computing computational'],
            'explain quantum comput': ['explain quantum computing', 'explain quantum computing computing power', 'explain quantum computing computer science', 'explain quantum computing computational advantage'],
            'explain quantum computi': ['explain quantum computing', 'explain quantum computing computing basics', 'explain quantum computing computing fundamentals', 'explain quantum computing computing principles'],
            'explain quantum computin': ['explain quantum computing', 'explain quantum computing computing applications', 'explain quantum computing computing uses', 'explain quantum computing computing benefits'],
            'explain quantum computing': ['explain quantum computing', 'explain quantum computing 2026', 'explain quantum computing complete guide', 'explain quantum computing explained simply'],
        },
        'previous_query': 'future of technology'
    },
    {
        'query': 'help me write a cover letter',
        'prefixes': ['h', 'he', 'hel', 'help', 'help ', 'help m', 'help me', 'help me ', 'help me w', 'help me wr', 'help me wri', 'help me writ', 'help me write', 'help me write ', 'help me write a', 'help me write a ', 'help me write a c', 'help me write a co', 'help me write a cov', 'help me write a cove', 'help me write a cover', 'help me write a cover ', 'help me write a cover l', 'help me write a cover le', 'help me write a cover let', 'help me write a cover lett', 'help me write a cover lette', 'help me write a cover letter'],
        'suggestions_by_prefix': {
            'h': ['how to improve my resume', 'help me with my homework', 'how to prepare for interview', 'help me plan a trip'],
            'he': ['help me write an email', 'help me create a presentation', 'help me understand this code', 'help me solve this problem'],
            'hel': ['help me write a cover letter', 'help me improve my writing', 'help me with job application', 'help me prepare for meeting'],
            'help': ['help me write a cover letter', 'help me write a professional email', 'help me write a resignation letter', 'help me write a thank you note'],
            'help ': ['help me write a cover letter', 'help me write a cover letter for tech job', 'help me write a cover letter for internship', 'help me write a cover letter entry level'],
            'help m': ['help me write a cover letter', 'help me write a compelling cover letter', 'help me write a unique cover letter', 'help me write a strong cover letter'],
            'help me': ['help me write a cover letter', 'help me write a cover letter template', 'help me write a cover letter example', 'help me write a cover letter format'],
            'help me ': ['help me write a cover letter', 'help me write a cover letter for software engineer', 'help me write a cover letter for marketing', 'help me write a cover letter for finance'],
            'help me w': ['help me write a cover letter', 'help me write a cover letter tips', 'help me write a cover letter structure', 'help me write a cover letter introduction'],
            'help me wr': ['help me write a cover letter', 'help me write a cover letter body', 'help me write a cover letter conclusion', 'help me write a cover letter professionally'],
            'help me wri': ['help me write a cover letter', 'help me write a standout cover letter', 'help me write a personalized cover letter', 'help me write a tailored cover letter'],
            'help me writ': ['help me write a cover letter', 'help me write a modern cover letter', 'help me write a creative cover letter', 'help me write a formal cover letter'],
            'help me write': ['help me write a cover letter', 'help me write a impressive cover letter', 'help me write a effective cover letter', 'help me write a successful cover letter'],
            'help me write ': ['help me write a cover letter', 'help me write a cover letter for job application', 'help me write a cover letter for career change', 'help me write a cover letter for promotion'],
            'help me write a': ['help me write a cover letter', 'help me write a cover letter that stands out', 'help me write a cover letter that gets noticed', 'help me write a cover letter that works'],
            'help me write a ': ['help me write a cover letter', 'help me write a cover letter for my resume', 'help me write a cover letter for my application', 'help me write a cover letter for my job search'],
            'help me write a c': ['help me write a cover letter', 'help me write a cover letter quickly', 'help me write a cover letter easily', 'help me write a cover letter now'],
            'help me write a co': ['help me write a cover letter', 'help me write a cover letter today', 'help me write a cover letter fast', 'help me write a cover letter simple'],
            'help me write a cov': ['help me write a cover letter', 'help me write a cover letter draft', 'help me write a cover letter outline', 'help me write a cover letter template'],
            'help me write a cove': ['help me write a cover letter', 'help me write a cover letter sample', 'help me write a cover letter example', 'help me write a cover letter model'],
            'help me write a cover': ['help me write a cover letter', 'help me write a cover letter guide', 'help me write a cover letter tutorial', 'help me write a cover letter step by step'],
            'help me write a cover ': ['help me write a cover letter', 'help me write a cover letter format', 'help me write a cover letter layout', 'help me write a cover letter design'],
            'help me write a cover l': ['help me write a cover letter', 'help me write a cover letter length', 'help me write a cover letter long', 'help me write a cover letter short'],
            'help me write a cover le': ['help me write a cover letter', 'help me write a cover letter level entry', 'help me write a cover letter level senior', 'help me write a cover letter level manager'],
            'help me write a cover let': ['help me write a cover letter', 'help me write a cover letter lettering', 'help me write a cover letter letters', 'help me write a cover letter letterhead'],
            'help me write a cover lett': ['help me write a cover letter', 'help me write a cover letter letter format', 'help me write a cover letter letter style', 'help me write a cover letter letter template'],
            'help me write a cover lette': ['help me write a cover letter', 'help me write a cover letter letter example', 'help me write a cover letter letter sample', 'help me write a cover letter letter draft'],
            'help me write a cover letter': ['help me write a cover letter', 'help me write a cover letter 2026', 'help me write a cover letter best practices', 'help me write a cover letter professional'],
        },
        'previous_query': 'job search tips 2026'
    },
    {
        'query': 'can you explain recursion',
        'prefixes': ['c', 'ca', 'can', 'can ', 'can y', 'can yo', 'can you', 'can you ', 'can you e', 'can you ex', 'can you exp', 'can you expl', 'can you expla', 'can you explai', 'can you explain', 'can you explain ', 'can you explain r', 'can you explain re', 'can you explain rec', 'can you explain recu', 'can you explain recur', 'can you explain recurs', 'can you explain recursi', 'can you explain recursio', 'can you explain recursion'],
        'suggestions_by_prefix': {
            'c': ['can you help me code', 'create a python script', 'can you debug this', 'convert this to javascript'],
            'ca': ['can you explain algorithms', 'can you write a function', 'can you review my code', 'can you optimize this'],
            'can': ['can you explain recursion', 'can you explain loops', 'can you explain classes', 'can you explain functions'],
            'can ': ['can you explain recursion', 'can you explain recursion simply', 'can you explain recursion with examples', 'can you explain recursion in python'],
            'can y': ['can you explain recursion', 'can you explain data structures', 'can you explain OOP', 'can you explain APIs'],
            'can yo': ['can you explain recursion', 'can you explain sorting algorithms', 'can you explain binary search', 'can you explain linked lists'],
            'can you': ['can you explain recursion', 'can you explain recursion step by step', 'can you explain recursion vs iteration', 'can you explain recursion base case'],
            'can you ': ['can you explain recursion', 'can you explain recursion tree', 'can you explain recursion stack', 'can you explain recursion depth'],
            'can you e': ['can you explain recursion', 'can you explain recursion fibonacci', 'can you explain recursion factorial', 'can you explain recursion backtracking'],
            'can you ex': ['can you explain recursion', 'can you explain recursion memoization', 'can you explain recursion dynamic programming', 'can you explain recursion tail call'],
            'can you exp': ['can you explain recursion', 'can you explain recursion optimization', 'can you explain recursion performance', 'can you explain recursion complexity'],
            'can you expl': ['can you explain recursion', 'can you explain recursion examples', 'can you explain recursion problems', 'can you explain recursion solutions'],
            'can you expla': ['can you explain recursion', 'can you explain recursion basics', 'can you explain recursion fundamentals', 'can you explain recursion principles'],
            'can you explai': ['can you explain recursion', 'can you explain recursion concept', 'can you explain recursion theory', 'can you explain recursion logic'],
            'can you explain': ['can you explain recursion', 'can you explain recursion definition', 'can you explain recursion meaning', 'can you explain recursion overview'],
            'can you explain ': ['can you explain recursion', 'can you explain recursion in simple terms', 'can you explain recursion for beginners', 'can you explain recursion easily'],
            'can you explain r': ['can you explain recursion', 'can you explain recursion rules', 'can you explain recursion requirements', 'can you explain recursion restrictions'],
            'can you explain re': ['can you explain recursion', 'can you explain recursion return', 'can you explain recursion relationship', 'can you explain recursion reference'],
            'can you explain rec': ['can you explain recursion', 'can you explain recursion recursive calls', 'can you explain recursion recursive function', 'can you explain recursion recursive algorithm'],
            'can you explain recu': ['can you explain recursion', 'can you explain recursion recursively', 'can you explain recursion recurrence', 'can you explain recursion recurrent'],
            'can you explain recur': ['can you explain recursion', 'can you explain recursion recurring', 'can you explain recursion recurse', 'can you explain recursion recursed'],
            'can you explain recurs': ['can you explain recursion', 'can you explain recursion recursing', 'can you explain recursion recursively defined', 'can you explain recursion recursive structure'],
            'can you explain recursi': ['can you explain recursion', 'can you explain recursion recursive pattern', 'can you explain recursion recursive approach', 'can you explain recursion recursive method'],
            'can you explain recursio': ['can you explain recursion', 'can you explain recursion recursive technique', 'can you explain recursion recursive strategy', 'can you explain recursion recursive solution'],
            'can you explain recursion': ['can you explain recursion', 'can you explain recursion 2026', 'can you explain recursion complete guide', 'can you explain recursion with code examples'],
        },
        'previous_query': 'learn programming basics'
    },
    {
        'query': 'write a poem about nature',
        'prefixes': ['w', 'wr', 'wri', 'writ', 'write', 'write ', 'write a', 'write a ', 'write a p', 'write a po', 'write a poe', 'write a poem', 'write a poem ', 'write a poem a', 'write a poem ab', 'write a poem abo', 'write a poem abou', 'write a poem about', 'write a poem about ', 'write a poem about n', 'write a poem about na', 'write a poem about nat', 'write a poem about natu', 'write a poem about natur', 'write a poem about nature'],
        'suggestions_by_prefix': {
            'w': ['write a story about adventure', 'what is the meaning of life', 'why do birds migrate', 'where can i find inspiration'],
            'wr': ['write a poem about love', 'write an essay about technology', 'write a haiku about seasons', 'write a song about dreams'],
            'wri': ['write a poem about nature', 'write a poem about the ocean', 'write a poem about mountains', 'write a poem about flowers'],
            'writ': ['write a poem about nature', 'write a poem about sunset', 'write a poem about rain', 'write a poem about spring'],
            'write': ['write a poem about nature', 'write a poem about trees', 'write a poem about wildlife', 'write a poem about forests'],
            'write ': ['write a poem about nature', 'write a poem about nature beauty', 'write a poem about nature sounds', 'write a poem about nature peace'],
            'write a': ['write a poem about nature', 'write a poem about autumn leaves', 'write a poem about morning dew', 'write a poem about starry night'],
            'write a ': ['write a poem about nature', 'write a poem about nature conservation', 'write a poem about nature healing', 'write a poem about nature inspiration'],
            'write a p': ['write a poem about nature', 'write a poem about peaceful nature', 'write a poem about pristine nature', 'write a poem about pure nature'],
            'write a po': ['write a poem about nature', 'write a poem about nature walks', 'write a poem about nature meditation', 'write a poem about nature wonder'],
            'write a poe': ['write a poem about nature', 'write a poem about nature love', 'write a poem about nature calm', 'write a poem about nature joy'],
            'write a poem': ['write a poem about nature', 'write a poem about nature serenity', 'write a poem about nature tranquility', 'write a poem about nature harmony'],
            'write a poem ': ['write a poem about nature', 'write a poem about nature beauty and peace', 'write a poem about nature and life', 'write a poem about nature and love'],
            'write a poem a': ['write a poem about nature', 'write a poem about natural world', 'write a poem about natural beauty', 'write a poem about natural wonders'],
            'write a poem ab': ['write a poem about nature', 'write a poem about nature scenery', 'write a poem about nature landscape', 'write a poem about nature environment'],
            'write a poem abo': ['write a poem about nature', 'write a poem about nature outdoors', 'write a poem about nature wilderness', 'write a poem about nature countryside'],
            'write a poem abou': ['write a poem about nature', 'write a poem about nature greenery', 'write a poem about nature plants', 'write a poem about nature animals'],
            'write a poem about': ['write a poem about nature', 'write a poem about nature birds', 'write a poem about nature rivers', 'write a poem about nature lakes'],
            'write a poem about ': ['write a poem about nature', 'write a poem about nature sky', 'write a poem about nature clouds', 'write a poem about nature wind'],
            'write a poem about n': ['write a poem about nature', 'write a poem about nature night', 'write a poem about nature noon', 'write a poem about nature new day'],
            'write a poem about na': ['write a poem about nature', 'write a poem about nature natural', 'write a poem about nature nationwide', 'write a poem about nature native'],
            'write a poem about nat': ['write a poem about nature', 'write a poem about nature national park', 'write a poem about nature natural habitat', 'write a poem about nature natural resources'],
            'write a poem about natu': ['write a poem about nature', 'write a poem about nature natural world', 'write a poem about nature natural beauty', 'write a poem about nature natural wonders'],
            'write a poem about natur': ['write a poem about nature', 'write a poem about nature natural environment', 'write a poem about nature natural landscape', 'write a poem about nature natural scenery'],
            'write a poem about nature': ['write a poem about nature', 'write a poem about nature 2026', 'write a poem about nature beautiful', 'write a poem about nature inspiring'],
        },
        'previous_query': 'creative writing prompts'
    },
    {
        'query': 'tell me about climate change',
        'prefixes': ['t', 'te', 'tel', 'tell', 'tell ', 'tell m', 'tell me', 'tell me ', 'tell me a', 'tell me ab', 'tell me abo', 'tell me abou', 'tell me about', 'tell me about ', 'tell me about c', 'tell me about cl', 'tell me about cli', 'tell me about clim', 'tell me about clima', 'tell me about climat', 'tell me about climate', 'tell me about climate ', 'tell me about climate c', 'tell me about climate ch', 'tell me about climate cha', 'tell me about climate chan', 'tell me about climate chang', 'tell me about climate change'],
        'suggestions_by_prefix': {
            't': ['tell me a joke', 'translate this to spanish', 'tips for better sleep', 'teach me something new'],
            'te': ['tell me about space', 'tell me about history', 'teach me how to cook', 'tell me a fun fact'],
            'tel': ['tell me about climate change', 'tell me about global warming', 'tell me about renewable energy', 'tell me about carbon footprint'],
            'tell': ['tell me about climate change', 'tell me about weather patterns', 'tell me about ocean pollution', 'tell me about deforestation'],
            'tell ': ['tell me about climate change', 'tell me about climate change effects', 'tell me about climate change solutions', 'tell me about climate change causes'],
            'tell m': ['tell me about climate change', 'tell me about melting ice caps', 'tell me about rising sea levels', 'tell me about extreme weather'],
            'tell me': ['tell me about climate change', 'tell me about climate change impact', 'tell me about climate change science', 'tell me about climate change facts'],
            'tell me ': ['tell me about climate change', 'tell me about climate change mitigation', 'tell me about climate change adaptation', 'tell me about climate change policy'],
            'tell me a': ['tell me about climate change', 'tell me about atmospheric changes', 'tell me about arctic ice loss', 'tell me about air pollution'],
            'tell me ab': ['tell me about climate change', 'tell me about climate change research', 'tell me about climate change statistics', 'tell me about climate change predictions'],
            'tell me abo': ['tell me about climate change', 'tell me about climate change data', 'tell me about climate change trends', 'tell me about climate change patterns'],
            'tell me abou': ['tell me about climate change', 'tell me about climate change evidence', 'tell me about climate change proof', 'tell me about climate change studies'],
            'tell me about': ['tell me about climate change', 'tell me about climate change reports', 'tell me about climate change findings', 'tell me about climate change analysis'],
            'tell me about ': ['tell me about climate change', 'tell me about climate change effects on earth', 'tell me about climate change effects on humans', 'tell me about climate change effects on animals'],
            'tell me about c': ['tell me about climate change', 'tell me about climate change crisis', 'tell me about climate change challenge', 'tell me about climate change concern'],
            'tell me about cl': ['tell me about climate change', 'tell me about climate change global', 'tell me about climate change worldwide', 'tell me about climate change international'],
            'tell me about cli': ['tell me about climate change', 'tell me about climate change action', 'tell me about climate change response', 'tell me about climate change initiative'],
            'tell me about clim': ['tell me about climate change', 'tell me about climate change agreement', 'tell me about climate change treaty', 'tell me about climate change accord'],
            'tell me about clima': ['tell me about climate change', 'tell me about climate change summit', 'tell me about climate change conference', 'tell me about climate change meeting'],
            'tell me about climat': ['tell me about climate change', 'tell me about climate change goals', 'tell me about climate change targets', 'tell me about climate change objectives'],
            'tell me about climate': ['tell me about climate change', 'tell me about climate change future', 'tell me about climate change outlook', 'tell me about climate change forecast'],
            'tell me about climate ': ['tell me about climate change', 'tell me about climate change in 2026', 'tell me about climate change today', 'tell me about climate change now'],
            'tell me about climate c': ['tell me about climate change', 'tell me about climate change causes and effects', 'tell me about climate change comprehensive', 'tell me about climate change complete'],
            'tell me about climate ch': ['tell me about climate change', 'tell me about climate change challenges ahead', 'tell me about climate change changes needed', 'tell me about climate change choices'],
            'tell me about climate cha': ['tell me about climate change', 'tell me about climate change chart', 'tell me about climate change characteristics', 'tell me about climate change chapters'],
            'tell me about climate chan': ['tell me about climate change', 'tell me about climate change channel', 'tell me about climate change chance', 'tell me about climate change changing'],
            'tell me about climate chang': ['tell me about climate change', 'tell me about climate change changing world', 'tell me about climate change changing planet', 'tell me about climate change changing environment'],
            'tell me about climate change': ['tell me about climate change', 'tell me about climate change 2026', 'tell me about climate change explained', 'tell me about climate change overview'],
        },
        'previous_query': 'environmental issues today'
    },
    {
        'query': 'show me how to bake a cake',
        'prefixes': ['s', 'sh', 'sho', 'show', 'show ', 'show m', 'show me', 'show me ', 'show me h', 'show me ho', 'show me how', 'show me how ', 'show me how t', 'show me how to', 'show me how to ', 'show me how to b', 'show me how to ba', 'show me how to bak', 'show me how to bake', 'show me how to bake ', 'show me how to bake a', 'show me how to bake a ', 'show me how to bake a c', 'show me how to bake a ca', 'show me how to bake a cak', 'show me how to bake a cake'],
        'suggestions_by_prefix': {
            's': ['show me the weather', 'suggest a good movie', 'summarize this article', 'search for nearby hotels'],
            'sh': ['show me how to cook', 'show me a recipe', 'show me step by step', 'share some tips'],
            'sho': ['show me how to bake a cake', 'show me how to make bread', 'show me how to decorate', 'show me how to frost'],
            'show': ['show me how to bake a cake', 'show me how to bake cookies', 'show me how to bake brownies', 'show me how to bake muffins'],
            'show ': ['show me how to bake a cake', 'show me how to bake from scratch', 'show me how to bake for beginners', 'show me how to bake healthy'],
            'show m': ['show me how to bake a cake', 'show me how to measure ingredients', 'show me how to mix batter', 'show me how to preheat oven'],
            'show me': ['show me how to bake a cake', 'show me how to bake a chocolate cake', 'show me how to bake a birthday cake', 'show me how to bake a vanilla cake'],
            'show me ': ['show me how to bake a cake', 'show me how to bake a layer cake', 'show me how to bake a sponge cake', 'show me how to bake a pound cake'],
            'show me h': ['show me how to bake a cake', 'show me how to bake a carrot cake', 'show me how to bake a cheesecake', 'show me how to bake a red velvet cake'],
            'show me ho': ['show me how to bake a cake', 'show me how to bake a simple cake', 'show me how to bake a moist cake', 'show me how to bake a fluffy cake'],
            'show me how': ['show me how to bake a cake', 'show me how to bake a perfect cake', 'show me how to bake a delicious cake', 'show me how to bake a homemade cake'],
            'show me how ': ['show me how to bake a cake', 'show me how to bake a cake easy', 'show me how to bake a cake quick', 'show me how to bake a cake fast'],
            'show me how t': ['show me how to bake a cake', 'show me how to bake a cake today', 'show me how to bake a cake tonight', 'show me how to bake a cake tomorrow'],
            'show me how to': ['show me how to bake a cake', 'show me how to bake a cake step by step', 'show me how to bake a cake from scratch', 'show me how to bake a cake at home'],
            'show me how to ': ['show me how to bake a cake', 'show me how to bake a cake recipe', 'show me how to bake a cake tutorial', 'show me how to bake a cake video'],
            'show me how to b': ['show me how to bake a cake', 'show me how to bake a cake beginner', 'show me how to bake a cake basic', 'show me how to bake a cake best way'],
            'show me how to ba': ['show me how to bake a cake', 'show me how to bake a cake baking tips', 'show me how to bake a cake baking guide', 'show me how to bake a cake baking method'],
            'show me how to bak': ['show me how to bake a cake', 'show me how to bake a cake baking instructions', 'show me how to bake a cake baking steps', 'show me how to bake a cake baking process'],
            'show me how to bake': ['show me how to bake a cake', 'show me how to bake a cake baking recipe', 'show me how to bake a cake baking tutorial', 'show me how to bake a cake baking lesson'],
            'show me how to bake ': ['show me how to bake a cake', 'show me how to bake a cake ingredients', 'show me how to bake a cake supplies', 'show me how to bake a cake equipment'],
            'show me how to bake a': ['show me how to bake a cake', 'show me how to bake a cake at home easy', 'show me how to bake a cake at home simple', 'show me how to bake a cake at home quick'],
            'show me how to bake a ': ['show me how to bake a cake', 'show me how to bake a cake for birthday', 'show me how to bake a cake for party', 'show me how to bake a cake for celebration'],
            'show me how to bake a c': ['show me how to bake a cake', 'show me how to bake a cake chocolate', 'show me how to bake a cake classic', 'show me how to bake a cake custom'],
            'show me how to bake a ca': ['show me how to bake a cake', 'show me how to bake a cake caramel', 'show me how to bake a cake carrot', 'show me how to bake a cake coffee'],
            'show me how to bake a cak': ['show me how to bake a cake', 'show me how to bake a cake cake mix', 'show me how to bake a cake cake batter', 'show me how to bake a cake cake recipe'],
            'show me how to bake a cake': ['show me how to bake a cake', 'show me how to bake a cake 2026', 'show me how to bake a cake ultimate guide', 'show me how to bake a cake complete tutorial'],
        },
        'previous_query': 'easy dessert recipes'
    },
    {
        'query': 'plan a trip to japan',
        'prefixes': ['p', 'pl', 'pla', 'plan', 'plan ', 'plan a', 'plan a ', 'plan a t', 'plan a tr', 'plan a tri', 'plan a trip', 'plan a trip ', 'plan a trip t', 'plan a trip to', 'plan a trip to ', 'plan a trip to j', 'plan a trip to ja', 'plan a trip to jap', 'plan a trip to japa', 'plan a trip to japan'],
        'suggestions_by_prefix': {
            'p': ['play some music', 'plan my day', 'provide information about', 'pick a random number'],
            'pl': ['plan a vacation', 'play a game with me', 'please help me with', 'plan a birthday party'],
            'pla': ['plan a trip to japan', 'plan a trip to europe', 'plan a trip to australia', 'plan a trip to canada'],
            'plan': ['plan a trip to japan', 'plan a weekend getaway', 'plan a road trip', 'plan a hiking adventure'],
            'plan ': ['plan a trip to japan', 'plan a trip to tokyo', 'plan a trip to kyoto', 'plan a trip to osaka'],
            'plan a': ['plan a trip to japan', 'plan a trip for two weeks', 'plan a trip on a budget', 'plan a trip with family'],
            'plan a ': ['plan a trip to japan', 'plan a trip itinerary', 'plan a trip schedule', 'plan a trip checklist'],
            'plan a t': ['plan a trip to japan', 'plan a trip to mt fuji', 'plan a trip to japanese temples', 'plan a trip to cherry blossoms'],
            'plan a tr': ['plan a trip to japan', 'plan a trip to traditional japan', 'plan a trip to modern tokyo', 'plan a trip to rural japan'],
            'plan a tri': ['plan a trip to japan', 'plan a trip to japan in spring', 'plan a trip to japan in fall', 'plan a trip to japan in winter'],
            'plan a trip': ['plan a trip to japan', 'plan a trip to japan summer', 'plan a trip to japan autumn', 'plan a trip to japan winter'],
            'plan a trip ': ['plan a trip to japan', 'plan a trip to japan budget', 'plan a trip to japan luxury', 'plan a trip to japan adventure'],
            'plan a trip t': ['plan a trip to japan', 'plan a trip to japan tips', 'plan a trip to japan guide', 'plan a trip to japan advice'],
            'plan a trip to': ['plan a trip to japan', 'plan a trip to japan itinerary', 'plan a trip to japan schedule', 'plan a trip to japan plan'],
            'plan a trip to ': ['plan a trip to japan', 'plan a trip to japan first time', 'plan a trip to japan solo', 'plan a trip to japan couple'],
            'plan a trip to j': ['plan a trip to japan', 'plan a trip to japan journey', 'plan a trip to japan japanese culture', 'plan a trip to japan jet lag'],
            'plan a trip to ja': ['plan a trip to japan', 'plan a trip to japan january', 'plan a trip to japan july', 'plan a trip to japan june'],
            'plan a trip to jap': ['plan a trip to japan', 'plan a trip to japan japanese food', 'plan a trip to japan japanese gardens', 'plan a trip to japan japanese history'],
            'plan a trip to japa': ['plan a trip to japan', 'plan a trip to japan japanese temples', 'plan a trip to japan japanese culture', 'plan a trip to japan japanese traditions'],
            'plan a trip to japan': ['plan a trip to japan', 'plan a trip to japan 2026', 'plan a trip to japan complete guide', 'plan a trip to japan ultimate itinerary'],
        },
        'previous_query': 'best travel destinations 2026'
    },
    {
        'query': 'summarize this document',
        'prefixes': ['s', 'su', 'sum', 'summ', 'summa', 'summar', 'summari', 'summariz', 'summarize', 'summarize ', 'summarize t', 'summarize th', 'summarize thi', 'summarize this', 'summarize this ', 'summarize this d', 'summarize this do', 'summarize this doc', 'summarize this docu', 'summarize this docum', 'summarize this docume', 'summarize this documen', 'summarize this document'],
        'suggestions_by_prefix': {
            's': ['search for information', 'show me examples', 'suggest improvements', 'solve this problem'],
            'su': ['summarize this text', 'suggest a book to read', 'support my argument', 'suggest healthy meals'],
            'sum': ['summarize this document', 'summarize the main points', 'summarize in bullet points', 'summarize briefly'],
            'summ': ['summarize this document', 'summarize for me', 'summarize the key ideas', 'summarize the conclusion'],
            'summa': ['summarize this document', 'summarize this article', 'summarize this report', 'summarize this paper'],
            'summar': ['summarize this document', 'summarize this research', 'summarize this chapter', 'summarize this book'],
            'summari': ['summarize this document', 'summarize this in 100 words', 'summarize this in 3 sentences', 'summarize this in one paragraph'],
            'summariz': ['summarize this document', 'summarize this meeting notes', 'summarize this email thread', 'summarize this presentation'],
            'summarize': ['summarize this document', 'summarize this document for me', 'summarize this document briefly', 'summarize this document clearly'],
            'summarize ': ['summarize this document', 'summarize this document in simple terms', 'summarize this document with key points', 'summarize this document for a beginner'],
            'summarize t': ['summarize this document', 'summarize this document today', 'summarize this document thoroughly', 'summarize this document text'],
            'summarize th': ['summarize this document', 'summarize this document thesis', 'summarize this document theme', 'summarize this document thoughts'],
            'summarize thi': ['summarize this document', 'summarize this document thinking', 'summarize this document thing', 'summarize this document things'],
            'summarize this': ['summarize this document', 'summarize this document content', 'summarize this document details', 'summarize this document information'],
            'summarize this ': ['summarize this document', 'summarize this document summary', 'summarize this document overview', 'summarize this document synopsis'],
            'summarize this d': ['summarize this document', 'summarize this document data', 'summarize this document draft', 'summarize this document description'],
            'summarize this do': ['summarize this document', 'summarize this document document analysis', 'summarize this document document review', 'summarize this document document summary'],
            'summarize this doc': ['summarize this document', 'summarize this document documentation', 'summarize this document docs', 'summarize this document doctoral'],
            'summarize this docu': ['summarize this document', 'summarize this document document format', 'summarize this document document type', 'summarize this document document style'],
            'summarize this docum': ['summarize this document', 'summarize this document document content', 'summarize this document document text', 'summarize this document document body'],
            'summarize this docume': ['summarize this document', 'summarize this document document main points', 'summarize this document document key ideas', 'summarize this document document highlights'],
            'summarize this documen': ['summarize this document', 'summarize this document document conclusion', 'summarize this document document findings', 'summarize this document document results'],
            'summarize this document': ['summarize this document', 'summarize this document 2026', 'summarize this document complete', 'summarize this document comprehensive'],
        },
        'previous_query': 'how to read faster'
    },
]

def generate_cvid():
    """Generate a unique CVID similar to sample data format"""
    chars = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'
    return ''.join(random.choice(chars) for _ in range(21))

def generate_event_id():
    """Generate a unique EventId (UUID format like sample)"""
    return str(uuid.uuid4()).upper().replace('-', '')

def generate_time(base_time, offset_seconds):
    """Generate time string in hh:mm:ss format"""
    new_time = base_time + timedelta(seconds=offset_seconds)
    return new_time.strftime('%H:%M:%S')

def is_ascii(text):
    """Check if text contains only ASCII characters"""
    try:
        text.encode('ascii')
        return True
    except UnicodeEncodeError:
        return False

def generate_dataset():
    """
    Generate the complete dummy dataset with distinct CTR behavior per user:
    - User 1 (SANDRA): 0% CTR - never clicks any suggestion
    - User 2 (JAMES): Low CTR - clicks in 1-2 CVIDs only
    - User 3 (PRIYA): Medium CTR - clicks in about 50% of CVIDs
    - User 4 (MICHAEL): High CTR - clicks in about 75% of CVIDs
    - User 5 (EMMA): Very High CTR - clicks in about 90% of CVIDs
    """
    rows = []
    user_stats = {}  # Track stats per user
    
    # For each user, create multiple conversations across multiple days
    for user in USERS:
        user_id = user['UserId']
        market = user['Market']
        ui_language = user['UiLanguage']
        region = user['Region']
        click_probability = user['click_probability']
        ctr_type = user['ctr_type']
        
        user_stats[user_id] = {'total_cvids': 0, 'cvids_with_clicks': 0, 'ctr_type': ctr_type, 
                               'typing_speed_ms': user['typing_speed_ms']}
        
        # Each user gets 4-6 conversations for better CTR distribution
        num_conversations = random.randint(4, 6)
        
        # Select random scenarios for this user
        user_scenarios = random.sample(CONVERSATION_SCENARIOS, min(num_conversations, len(CONVERSATION_SCENARIOS)))
        
        # For low CTR user (User 2), pre-determine which CVIDs will have clicks (1-2 only)
        if ctr_type == 'low':
            num_click_cvids = random.randint(1, 2)
            click_cvid_indices = set(random.sample(range(len(user_scenarios)), min(num_click_cvids, len(user_scenarios))))
        else:
            click_cvid_indices = set()
        
        for scenario_idx, scenario in enumerate(user_scenarios):
            cvid = generate_cvid()
            previous_query = scenario['previous_query']
            prefixes = scenario['prefixes']  # Ordered list of prefixes
            suggestions_by_prefix = scenario['suggestions_by_prefix']
            full_query = scenario['query']
            
            user_stats[user_id]['total_cvids'] += 1
            
            # Determine if this CVID will have a click based on user's CTR behavior
            if ctr_type == 'zero':
                # User 1: Never clicks
                will_click_in_cvid = False
            elif ctr_type == 'low':
                # User 2: Only clicks in pre-determined CVIDs
                will_click_in_cvid = scenario_idx in click_cvid_indices
            else:
                # Users 3-5: Random based on probability
                will_click_in_cvid = random.random() < click_probability
            
            if will_click_in_cvid:
                user_stats[user_id]['cvids_with_clicks'] += 1
                # Determine at which prefix the click will happen (somewhere in the middle to end)
                # Click happens after typing at least 3-5 characters but before full query
                min_prefix_idx = min(3, len(prefixes) - 2)
                max_prefix_idx = len(prefixes) - 2  # Not the very last prefix
                if max_prefix_idx > min_prefix_idx:
                    click_at_prefix_idx = random.randint(min_prefix_idx, max_prefix_idx)
                else:
                    click_at_prefix_idx = min_prefix_idx
                # Which position (1-4) will be clicked
                click_position = random.randint(0, 3)
            else:
                click_at_prefix_idx = -1  # No click, will type full query
                click_position = -1
            
            # Start time for this conversation (spanning multiple days)
            base_day = random.randint(1, 28)
            base_hour = random.randint(6, 22)
            base_minute = random.randint(0, 59)
            base_second = random.randint(0, 59)
            base_time = datetime(2026, 1, base_day, base_hour, base_minute, base_second)
            
            time_offset = 0
            
            # Determine which prefixes to include based on click behavior
            if will_click_in_cvid:
                # Stop at the prefix where click happens
                prefixes_to_use = prefixes[:click_at_prefix_idx + 1]
            else:
                # Type full query - use all prefixes
                prefixes_to_use = prefixes
            
            # Generate events for each prefix
            for prefix_idx, prefix in enumerate(prefixes_to_use):
                # Skip if prefix not in suggestions
                if prefix not in suggestions_by_prefix:
                    continue
                    
                event_id = generate_event_id()
                time_str = generate_time(base_time, time_offset)
                suggestions = suggestions_by_prefix[prefix]
                
                # Determine if this is the click event
                is_click_event = will_click_in_cvid and prefix_idx == len(prefixes_to_use) - 1
                
                # Create 4 rows for this event (positions 1-4)
                for position in range(4):
                    suggestion = suggestions[position] if position < len(suggestions) else f"{prefix} suggestion {position + 1}"
                    
                    # Only one suggestion can be clicked, and only on the click event
                    suggestion_click = 'true' if (is_click_event and position == click_position) else 'false'
                    
                    row = {
                        'UserId': user_id,
                        'PreviousQuery': previous_query,
                        'Prefix': prefix,
                        'Market': market,
                        'UiLanguage': ui_language,
                        'Region': region,
                        'Time': time_str,
                        'CVID': cvid,
                        'EventId': event_id,
                        'Position': position + 1,  # 1-indexed as per instructions
                        'Suggestion': suggestion,
                        'SuggestionClick': suggestion_click
                    }
                    rows.append(row)
                
                # Increment time for next prefix based on user's typing speed
                # Add slight variation within session (+/- 20%)
                min_ms, max_ms = user['typing_speed_ms']
                session_variation = random.uniform(0.8, 1.2)  # +/- 20% variation per session
                typing_delay_ms = random.uniform(min_ms, max_ms) * session_variation
                time_offset += typing_delay_ms / 1000.0  # Convert ms to seconds
    
    # Print user CTR statistics
    print("\n=== User CTR & Typing Speed Statistics ===")
    for user_id, stats in user_stats.items():
        ctr = (stats['cvids_with_clicks'] / stats['total_cvids'] * 100) if stats['total_cvids'] > 0 else 0
        typing_speed = stats.get('typing_speed_ms', (0, 0))
        print(f"  {user_id}: {stats['cvids_with_clicks']}/{stats['total_cvids']} CVIDs with clicks ({ctr:.1f}% CTR) - {stats['ctr_type']} - typing: {typing_speed[0]}-{typing_speed[1]}ms")
    
    return rows

def validate_dataset(rows):
    """Validate the dataset meets all requirements"""
    print("\n=== Validating Dataset ===")
    errors = []
    
    # Check all text is ASCII (English only)
    for row in rows:
        if not is_ascii(row['Prefix']):
            errors.append(f"Non-ASCII prefix found: {row['Prefix']}")
        if not is_ascii(row['Suggestion']):
            errors.append(f"Non-ASCII suggestion found: {row['Suggestion']}")
        if row['PreviousQuery'] and not is_ascii(row['PreviousQuery']):
            errors.append(f"Non-ASCII previous query found: {row['PreviousQuery']}")
    
    # Check 4 rows per EventId
    from collections import Counter, defaultdict
    event_counts = Counter(row['EventId'] for row in rows)
    for event_id, count in event_counts.items():
        if count != 4:
            errors.append(f"EventId {event_id} has {count} rows instead of 4")
    
    # Check 0 or 1 click per EventId
    clicks_per_event = {}
    for row in rows:
        event_id = row['EventId']
        if row['SuggestionClick'] == 'true':
            clicks_per_event[event_id] = clicks_per_event.get(event_id, 0) + 1
    
    for event_id, click_count in clicks_per_event.items():
        if click_count > 1:
            errors.append(f"EventId {event_id} has {click_count} clicks instead of 0 or 1")
    
    # Check positions are 1-4
    for row in rows:
        if row['Position'] not in [1, 2, 3, 4]:
            errors.append(f"Invalid position {row['Position']} found")
    
    # Group rows by CVID to check click-stop rule
    cvid_events = defaultdict(list)
    for row in rows:
        cvid = row['CVID']
        event_id = row['EventId']
        if event_id not in [e['EventId'] for e in cvid_events[cvid]]:
            cvid_events[cvid].append({
                'EventId': event_id,
                'Time': row['Time'],
                'Prefix': row['Prefix'],
                'has_click': row['SuggestionClick'] == 'true'
            })
        elif row['SuggestionClick'] == 'true':
            # Update has_click for existing event
            for e in cvid_events[cvid]:
                if e['EventId'] == event_id:
                    e['has_click'] = True
    
    # Validate: clicks must be the last event in a CVID
    for cvid, events in cvid_events.items():
        # Sort by time
        events_sorted = sorted(events, key=lambda x: x['Time'])
        click_found = False
        for i, event in enumerate(events_sorted):
            if event['has_click']:
                click_found = True
                if i != len(events_sorted) - 1:
                    errors.append(f"CVID {cvid}: Click found at event {i+1}/{len(events_sorted)}, but should be last")
    
    # Check 5 unique users
    unique_users = set(row['UserId'] for row in rows)
    if len(unique_users) != 5:
        errors.append(f"Expected 5 unique users, found {len(unique_users)}")
    
    # Check each user has multiple CVIDs
    user_cvids = defaultdict(set)
    for row in rows:
        user_cvids[row['UserId']].add(row['CVID'])
    
    for user_id, cvids in user_cvids.items():
        if len(cvids) < 2:
            errors.append(f"User {user_id} has only {len(cvids)} CVID(s), expected multiple")
    
    # Validate distinct CTR per user
    user_click_stats = defaultdict(lambda: {'total_cvids': set(), 'cvids_with_clicks': set()})
    for row in rows:
        user_id = row['UserId']
        cvid = row['CVID']
        user_click_stats[user_id]['total_cvids'].add(cvid)
        if row['SuggestionClick'] == 'true':
            user_click_stats[user_id]['cvids_with_clicks'].add(cvid)
    
    print("\n  Per-User CTR Validation:")
    user_ctrs = []
    for user_id in sorted(user_click_stats.keys()):
        stats = user_click_stats[user_id]
        total = len(stats['total_cvids'])
        clicked = len(stats['cvids_with_clicks'])
        ctr = (clicked / total * 100) if total > 0 else 0
        user_ctrs.append((user_id, ctr, clicked, total))
        print(f"    {user_id}: {clicked}/{total} CVIDs clicked ({ctr:.1f}% CTR)")
    
    # Calculate and display typing speed stats per user
    print("\n  Per-User Typing Speed Analysis:")
    user_typing_times = defaultdict(list)
    for cvid, events in cvid_events.items():
        if len(events) < 2:
            continue
        events_sorted = sorted(events, key=lambda x: x['Time'])
        user_id = None
        for row in rows:
            if row['CVID'] == cvid:
                user_id = row['UserId']
                break
        if user_id:
            for i in range(1, len(events_sorted)):
                # Calculate time difference in ms
                t1 = datetime.strptime(events_sorted[i-1]['Time'], '%H:%M:%S')
                t2 = datetime.strptime(events_sorted[i]['Time'], '%H:%M:%S')
                diff_ms = (t2 - t1).total_seconds() * 1000
                if diff_ms > 0:
                    user_typing_times[user_id].append(diff_ms)
    
    for user_id in sorted(user_typing_times.keys()):
        times = user_typing_times[user_id]
        if times:
            avg_ms = sum(times) / len(times)
            min_ms = min(times)
            max_ms = max(times)
            print(f"    {user_id}: avg={avg_ms:.0f}ms, min={min_ms:.0f}ms, max={max_ms:.0f}ms")
    
    # Verify User 1 has 0% CTR
    user1_stats = user_click_stats.get('USER_001_SANDRA', {'cvids_with_clicks': set()})
    if len(user1_stats['cvids_with_clicks']) > 0:
        errors.append(f"User 1 (SANDRA) should have 0% CTR but has {len(user1_stats['cvids_with_clicks'])} CVIDs with clicks")
    
    if errors:
        print(f"\nFound {len(errors)} errors:")
        for error in errors[:10]:  # Show first 10 errors
            print(f"  - {error}")
        if len(errors) > 10:
            print(f"  ... and {len(errors) - 10} more errors")
        return False
    else:
        print("\n  All validations passed!")
        return True

def write_csv(rows, filename):
    """Write rows to CSV file"""
    fieldnames = [
        'UserId', 'PreviousQuery', 'Prefix', 'Market', 'UiLanguage', 
        'Region', 'Time', 'CVID', 'EventId', 'Position', 'Suggestion', 'SuggestionClick'
    ]
    
    with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    
    print(f"\nDataset written to {filename}")
    print(f"Total rows: {len(rows)}")
    
    # Print summary statistics
    from collections import defaultdict
    unique_users = set(row['UserId'] for row in rows)
    unique_cvids = set(row['CVID'] for row in rows)
    unique_events = set(row['EventId'] for row in rows)
    
    # Count CVIDs with clicks
    cvids_with_clicks = set()
    for row in rows:
        if row['SuggestionClick'] == 'true':
            cvids_with_clicks.add(row['CVID'])
    
    clicks = sum(1 for row in rows if row['SuggestionClick'] == 'true')
    
    print(f"\nSummary:")
    print(f"  - Unique users: {len(unique_users)}")
    print(f"  - Unique CVIDs (conversations): {len(unique_cvids)}")
    print(f"  - CVIDs with clicks: {len(cvids_with_clicks)}")
    print(f"  - CVIDs without clicks: {len(unique_cvids) - len(cvids_with_clicks)}")
    print(f"  - Unique EventIds (prefixes): {len(unique_events)}")
    print(f"  - Total suggestion clicks: {clicks}")
    print(f"  - Rows per EventId: 4 (verified: {len(rows) == len(unique_events) * 4})")
    print(f"  - All text is English/ASCII: Yes")

if __name__ == '__main__':
    rows = generate_dataset()
    
    # Validate before writing
    if validate_dataset(rows):
        write_csv(rows, 'autosuggest_dataset_output.csv')
    else:
        print("\nDataset validation failed. Please fix errors before generating.")
