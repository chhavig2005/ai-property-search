"""Filter accuracy aur latency: regex baseline vs LLM. Apne aur queries add karo."""
import statistics, time
import search as s

# (query, city, bhk, max_price_lakh, near_metro)
TESTS = [
    ("Noida mein 50 lakh tak 2BHK metro ke paas", "Noida", 2, 50, True),
    ("3 bhk in Gurgaon under 1.5 crore", "Gurgaon", 3, 150, False),
    ("Delhi me do kamre ka flat, budget 80 lakh", "Delhi", 2, 80, False),
    ("Bengaluru 1BHK walking distance from metro", "Bangalore", 1, None, True),
    ("gurugram me teen bedroom ghar ek karod tak", "Gurgaon", 3, 100, False),
    ("family ke liye park wala ghar Noida mein", "Noida", None, None, False),
    ("2 bedroom apartment Bangalore below 90L", "Bangalore", 2, 90, False),
    ("metro ke paas sasta flat Delhi", "Delhi", None, None, True),
    ("Noida me 3BHK 1 crore ke andar", "Noida", 3, 100, False),
    ("Gurgaon mein 1 bhk 40 lakh tak", "Gurgaon", 1, 40, False),
    ("4BHK in Bangalore under 3 cr", "Bangalore", 4, 300, False),
    ("Delhi 2BHK near metro station", "Delhi", 2, None, True),
    ("NOIDA 2bhk 60lac", "Noida", 2, 60, False),
    ("mujhe Gurugram mein ghar chahiye", "Gurgaon", None, None, False),
    ("do crore tak ka 3 bedroom flat Delhi mein", "Delhi", 3, 200, False),
    ("flat under 45 lakhs", None, None, 45, False),
    ("metro se paidal doori par 3BHK", None, 3, None, True),
    ("dedh crore budget, Noida, 4 bhk", "Noida", 4, 150, False),
    ("sawa crore tak Bangalore me 2 bhk", "Bangalore", 2, 125, False),
    ("single bedroom flat in New Delhi", "Delhi", 1, None, False),
    ("pet friendly 2BHK Bangalore", "Bangalore", 2, None, False),
    ("swimming pool wali society Gurgaon, 1.2 cr max", "Gurgaon", None, 120, False),
    ("I need a 3BHK in Noida close to metro below 85 lakh", "Noida", 3, 85, True),
    ("bachchon ke school ke paas ghar", None, None, None, False),
    ("metro ke paas nahi chahiye, Noida 2bhk", "Noida", 2, None, False),
    ("50 se 70 lakh ke beech 2BHK Delhi", "Delhi", 2, 70, False),
    ("teen kamre ka ghar Bengaluru mein assi lakh tak", "Bangalore", 3, 80, False),
    ("2 baccho ke saath rehne ke liye 3bhk Gurgaon", "Gurgaon", 3, None, False),
    ("Delhi me 1BHK, 35 lakh se zyada nahi", "Delhi", 1, 35, False),
    ("sasta 2BHK", None, 2, None, False),
]
KEYS = ["city", "bhk", "max_price_lakh", "near_metro"]

def run(name, parser):
    good, times = 0, []
    for q, *expected in TESTS:
        t = time.time()
        got = parser(q)
        times.append(time.time() - t)
        ok = all(got.get(k) == v for k, v in zip(KEYS, expected))
        good += ok
        if not ok:
            print("  galat:", q, "->", got)
        if parser is s.parse_query:
            time.sleep(5)  # free tier rate limit
    print(f"{name}: {good}/{len(TESTS)} sahi, median {statistics.median(times):.2f} sec")

run("Regex", s.parse_rules)
if s.client:
    run("LLM", s.parse_query)
    print("Tokens:", s.usage, "(cost = tokens x current price per token)")
