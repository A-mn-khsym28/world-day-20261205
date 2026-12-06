"""The stories of Saturday 5 December 2026, as reported, for the one-image world front page.

Every entry here happened, or was first reported, on 5 December 2026 (any time zone). Each was checked
against the outlets named in `src` while building this entry; figures are the ones those outlets gave.
`tag` says how sure the report is:
  CONFIRMED  two or more independent outlets
  OFFICIAL   a government, agency, league or company's own statement
  REPORTED   one outlet, or local officials only
  CLAIM      one side's word, not independently verified
"""

DAY = "Saturday"
DATE = "5 December"
YEAR = "2026"

KICKER = ("THE WORLD IN ONE DAY  ·  EVERY STORY HAPPENED OR WAS FIRST REPORTED ON "
          "SATURDAY 5 DECEMBER 2026  ·  TIMES IN UTC")
STRAP = ("Russian strikes kill 12 in Ukraine  ·  US executes Fort Hood gunman  ·  "
         "8 hostages die at Pakistan mine  ·  Gambia votes")

# Saturday in numbers: (figure, caption, story number it comes from)
NUMBERS = [
    ("12", "killed in Russian\nstrikes on Ukraine", 1),
    ("8", "hostages dead at\nReko Diq mine", 3),
    ("35", "civilians killed by\ndrones in Sudan", 5),
    ("1961", "last US military\nexecution before", 2),
    ("570", "meningitis cases\nin Gaza since Oct", 6),
    ("3rd", "nation to sample\nan asteroid: China", 10),
]

# The day in UTC: (hour as a decimal, label, above the axis?)
TIMELINE = [
    (3 + 59 / 60, "03:59 Tianwen-2 touches asteroid", True),
    (8.0, "08:00 Gambia polls open", False),
    (12.5, "12:30 Chelsea v Liverpool", True),
    (14.0, "14:00 Hadjar on pole", False),
    (17.0, "17:00 Gambia polls close", True),
    (19 + 17 / 60, "19:17 Hasan executed", False),
]

# The three lead stories, then ten more, each with a drawn scene (`art`) and a map pin.
LEADS = [
    dict(n=1, art="ukraine", region="UKRAINE · WAR", color="#1f5fbf",
         head="Russian strikes kill at least 12 across Ukraine",
         dek="123 drones and 25 cruise missiles overnight; ballistic missiles hit "
             "Kyiv and the Kaniv dam on the Dnipro.",
         why="Kyiv is short of interceptors.",
         badge="12 KILLED", src="5 Dec · Reuters · AP", tag="CONFIRMED",
         pin=(30.5, 50.4)),
    dict(n=2, art="forthood", region="UNITED STATES · JUSTICE", color="#b3261e",
         head="Fort Hood gunman executed by firing squad",
         dek="Ex-Army Maj. Nidal Hasan, who killed 13 at the Texas base in 2009, "
             "died at 19:17 UTC.",
         why="Army's first execution since 1961.",
         badge="FIRST SINCE 1961", src="5 Dec · AP · CBS · NBC", tag="CONFIRMED",
         pin=(-97.8, 31.1)),
    dict(n=3, art="rekodiq", region="PAKISTAN · SECURITY", color="#2e7d32",
         head="Reko Diq mine siege ends: 8 hostages dead",
         dek="All 7 gunmen killed after a day-long standoff at Barrick's mine in "
             "Balochistan; 3 foreigners died.",
         why="BLF separatists claimed the attack.",
         badge="8 HOSTAGES DEAD", src="5 Dec · Al Jazeera · BBC", tag="CONFIRMED",
         pin=(62.1, 29.1)),
]

CARDS = [
    dict(n=4, art="gambia", region="THE GAMBIA · ELECTION", color="#c0392b",
         head="Gambians vote as Barrow seeks third term",
         dek="Voters drop marbles into drums; rivals include Darboe and Bensouda. Results due Sunday.",
         badge="MARBLE VOTE", src="Reuters · AP", tag="CONFIRMED", pin=(-16.6, 13.4)),
    dict(n=5, art="sudan", region="SUDAN · WAR", color="#a1531b",
         head="Drone strikes kill 35 civilians in Kordofan",
         dek="21 died in a car returning from a wedding; 14 tea sellers killed in Al-Nuhud.",
         badge="35 KILLED", src="Radio Tamazuj · Darfur24", tag="REPORTED", pin=(28.4, 12.7)),
    dict(n=6, art="gaza", region="GAZA · HUMANITARIAN", color="#00796b",
         head="Storms flood 12 Gaza tent camps",
         dek="Over 4,000 displaced people swamped as rain hits; 570 suspected meningitis cases since Oct.",
         badge="12 CAMPS", src="Gaza media office · UN", tag="REPORTED", pin=(34.4, 31.4)),
    dict(n=7, art="riyadh", region="SAUDI ARABIA · YEMEN", color="#1b6e3a",
         head="Saudis down Houthi missile aimed at Riyadh",
         dek="Coalition says a ballistic missile was destroyed early Saturday, a drone hours later.",
         badge="INTERCEPTED", src="SPA · Reuters", tag="OFFICIAL", pin=(46.7, 24.7)),
    dict(n=8, art="tankers", region="IRAN · GULF", color="#6a3d9a",
         head="Iran says 5 tankers exploded near Hormuz",
         dek="Guards say blockade-runners caught fire; no ship named, nothing independently confirmed.",
         badge="IRAN'S CLAIM", src="IRGC Navy · AP", tag="CLAIM", pin=(56.6, 26.4)),
    dict(n=9, art="convoy", region="VENEZUELA · POLITICS", color="#d18b00",
         head="Stones and bottles hit Machado's convoy",
         dek="Opposition leader was heading to a shrine in Guanare; no one was hurt.",
         badge="NO INJURIES", src="Reuters · EFE", tag="CONFIRMED", pin=(-69.7, 9.0)),
    dict(n=10, art="tianwen", region="CHINA · SPACE", color="#c62828",
         head="Tianwen-2 collects asteroid samples",
         dek="Probe touched quasi-moon Kamo'oalewa at 03:59 UTC; China is the third to do it.",
         badge="FIRST SAMPLES", src="CNSA · SpaceNews", tag="OFFICIAL", pin=None),
    dict(n=11, art="crypto", region="TECH · AI", color="#00838f",
         head="AI labs move to shield web encryption",
         dek="Anthropic and OpenAI speed up safeguards after their models found flaws behind an NSA warning.",
         badge="NO IMMEDIATE THREAT", src="Reuters · CNBC", tag="OFFICIAL", pin=(-122.4, 37.8)),
    dict(n=12, art="football", region="ENGLAND · FOOTBALL", color="#1565c0",
         head="Chelsea beat 10-man Liverpool 3-0",
         dek="Caicedo, Emegha and Estevão score at Stamford Bridge; Barcola sent off.",
         badge="RED CARD", src="NBC Sports · Goal", tag="CONFIRMED", pin=(-0.2, 51.5)),
    dict(n=13, art="f1", region="UAE · FORMULA 1", color="#283593",
         head="Hadjar takes first F1 pole in Abu Dhabi",
         dek="Red Bull driver's 1:23.956 beats Antonelli and Russell for Sunday's finale.",
         badge="POLE", src="F1 · ESPN", tag="CONFIRMED", pin=(54.6, 24.4)),
]

# Also on Saturday: (number, place, line, source, lon, lat)
ALSO = [
    (14, "QATAR", "Doha Forum opens with Guterres", "Doha News", 51.5, 25.3),
    (15, "UAE", "Tanker set ablaze off Fujairah", "UKMTO", 56.4, 25.1),
    (16, "YEMEN", "Houthi missile hits Farasan port pier", "Coalition", 42.1, 16.7),
    (17, "SAUDI–IRAN", "Foreign ministers meet in Doha", "AA", 51.5, 25.3),
    (18, "LEBANON", "Hezbollah vows street protests", "Al Jazeera", 35.5, 33.9),
    (19, "UKRAINE", "Drone hits Zaporizhzhia square, 5 hurt", "Guardian", 35.1, 47.8),
    (20, "NIGERIA", "Plateau village raids kill 30+", "Al Jazeera", 9.0, 9.6),
    (21, "IRAN", "Guards claim seizure of US drone boat", "IRGC", 56.3, 27.2),
    (22, "EUROPE", "Paris talks target Russia's shadow fleet", "AP", 2.35, 48.9),
    (23, "ITALY", "Meloni rallies the right at Atreju", "Il Foglio", 12.5, 41.9),
    (24, "UK", "Two men die crossing the Channel", "Kent Police", 1.3, 51.1),
    (25, "INDIA", "SpiceJet halts flights until 10 Dec", "Business Today", 77.1, 28.6),
    (26, "USA", "Mangione asks for a 25-year cap", "Guardian", -74.0, 40.7),
    (27, "USA", "Nvidia CEO's 260 'I don't recall's", "Bloomberg", -77.0, 38.9),
    (28, "TECH", "YouTube stops pay for fully AI songs", "TechCrunch", -122.1, 37.4),
    (29, "OIL", "Aramco cuts January Asia price $1", "Bloomberg", 50.1, 26.3),
    (30, "ENGLAND", "Fans delay Man Utd–Coventry 95 min", "BBC", -2.3, 53.5),
    (31, "AUSTRALIA", "Niemann leads Australian Open", "Sky Sports", 151.2, -33.9),
]

DATE_CHECK = ("US F-16 down near Hormuz (4 Dec)  ·  US sheds 6,000 jobs (4 Dec)  ·  "
              "Fujian tunnel fire (4 Dec)  ·  Bolton sentenced (4 Dec)  ·  Sarov blast (3 Dec)")
