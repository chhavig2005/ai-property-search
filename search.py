import json, math, os, re, sqlite3, time

LLM_MODEL = os.getenv("LLM_MODEL", "gemini-flash-latest")
EMBED_MODEL = os.getenv("EMBED_MODEL", "gemini-embedding-001")
CITIES = ["Noida", "Gurgaon", "Delhi", "Bangalore"]
usage = {"input_tokens": 0, "output_tokens": 0}

client = None
if os.getenv("GEMINI_API_KEY"):
    from google import genai
    client = genai.Client(http_options={"api_version": "v1beta"})

def llm(prompt, as_json=False):
    cfg = {"temperature": 0}
    if as_json:
        cfg["response_mime_type"] = "application/json"
    for attempt in range(5):
        try:
            r = client.models.generate_content(model=LLM_MODEL, contents=prompt, config=cfg)
            break
        except Exception as e:
            busy = getattr(e, "code", None) in (429, 503)
            if not busy or attempt == 4:
                raise
            wait = 10 * (attempt + 1)
            print(f"Model busy, {wait} sec ruk ke dobara...")
            time.sleep(wait)
    u = r.usage_metadata
    usage["input_tokens"] += u.prompt_token_count or 0
    usage["output_tokens"] += u.candidates_token_count or 0
    return r.text

def parse_rules(q):
    """Bina LLM wala baseline (regex)."""
    t = q.lower()
    city = next((c for c in CITIES if c.lower() in t), None)
    bhk = re.search(r"(\d)\s*bhk", t)
    cr = re.search(r"([\d.]+)\s*(?:cr|crore)", t)
    lakh = re.search(r"([\d.]+)\s*(?:lakh|lac)", t)
    price = float(cr[1]) * 100 if cr else float(lakh[1]) if lakh else None
    return {"city": city, "bhk": int(bhk[1]) if bhk else None,
            "max_price_lakh": price, "near_metro": "metro" in t}

def parse_query(q):
    """Prompt engineering: user ki baat -> structured filters."""
    if not client:
        return parse_rules(q)
    prompt = f"""Extract property search filters from the query (English or Hinglish).
Return only JSON with keys:
city (one of {CITIES} or null), bhk (int or null),
max_price_lakh (number or null; 1 crore = 100 lakh), near_metro (true/false).
Do not guess values that are not stated.
Query: {json.dumps(q)}"""
    return json.loads(llm(prompt, as_json=True))

def sql_search(f):
    where, args = [], []
    for cond, val in [("city = ?", f.get("city")), ("bhk = ?", f.get("bhk")),
                      ("price_lakh <= ?", f.get("max_price_lakh"))]:
        if val is not None:
            where.append(cond)
            args.append(val)
    if f.get("near_metro"):
        where.append("metro_km <= 1.5")
    sql = "SELECT * FROM listings" + (" WHERE " + " AND ".join(where) if where else "")
    db = sqlite3.connect("listings.db")
    db.row_factory = sqlite3.Row
    return [dict(r) for r in db.execute(sql + " ORDER BY price_lakh", args)]

_cache = {}
def embed(texts):
    new = [t for t in texts if t not in _cache]
    for i in range(0, len(new), 100):
        batch = new[i:i + 100]
        r = client.models.embed_content(model=EMBED_MODEL, contents=batch)
        for t, e in zip(batch, r.embeddings):
            _cache[t] = e.values
    return [_cache[t] for t in texts]

def cosine(a, b):
    return sum(x * y for x, y in zip(a, b)) / (math.hypot(*a) * math.hypot(*b))

def rank(q, rows, k=5):
    """Retrieval: query ke matlab se milti listings upar."""
    if not client or not rows:
        return rows[:k]
    rows = rows[:100]  # free tier limit ke liye
    vecs = embed([r["description"] for r in rows])
    qv = embed([q])[0]
    order = sorted(range(len(rows)), key=lambda i: cosine(qv, vecs[i]), reverse=True)
    return [rows[i] for i in order[:k]]

def answer(q, rows):
    """Generation: sirf retrieved listings ke basis par jawab."""
    if not rows:
        return "Koi listing match nahi hui. Budget ya filters badal ke dekho."
    if not client:
        return f"{len(rows)} listings mili (LLM key nahi hai, isliye summary nahi)."
    return llm(f"""You are a property assistant. Answer in the user's language in under 80 words.
Use only the listings below. Cite listing ids. If a wish is not covered, say so.
User: {q}
Listings: {json.dumps(rows)}""")

def search(q):
    filters = parse_query(q)
    rows = rank(q, sql_search(filters))
    return filters, rows, answer(q, rows)
