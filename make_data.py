"""Sample (nakli) listings banata hai -> listings.db. Real data nahi hai."""
import random, sqlite3

AREAS = {
    "Noida": ["Sector 62", "Sector 75", "Sector 137", "Sector 150"],
    "Gurgaon": ["Sector 56", "Sector 82", "Sohna Road", "DLF Phase 3"],
    "Delhi": ["Dwarka", "Rohini", "Saket", "Mayur Vihar"],
    "Bangalore": ["Whitefield", "HSR Layout", "Electronic City", "Hebbal"],
}
EXTRAS = ["park facing", "gated society with security", "close to schools",
          "near a hospital", "swimming pool and gym", "covered parking",
          "newly renovated", "quiet neighbourhood", "near IT offices", "pet friendly"]

random.seed(42)
db = sqlite3.connect("listings.db")
db.execute("DROP TABLE IF EXISTS listings")
db.execute("""CREATE TABLE listings (id INTEGER PRIMARY KEY, city TEXT, area TEXT,
              bhk INTEGER, price_lakh REAL, sqft INTEGER, metro_km REAL, description TEXT)""")
for i in range(1, 1001):
    city = random.choice(list(AREAS))
    area = random.choice(AREAS[city])
    bhk = random.choice([1, 2, 2, 3, 3, 4])
    sqft = bhk * random.randint(420, 580)
    price = round(sqft * random.randint(3500, 10000) / 1e5, 1)
    metro = round(random.uniform(0.2, 6), 1)
    desc = f"{bhk}BHK flat in {area}, {city}. " + ", ".join(random.sample(EXTRAS, 3)) + "."
    db.execute("INSERT INTO listings VALUES (?,?,?,?,?,?,?,?)",
               (i, city, area, bhk, price, sqft, metro, desc))
db.commit()
print("1000 listings ban gayi: listings.db")
