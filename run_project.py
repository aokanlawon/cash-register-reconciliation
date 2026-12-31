"""Loads the CSV files into SQLite, runs every SQL file and prints each result."""
import sqlite3, csv, os
H=os.path.dirname(os.path.abspath(__file__)); con=sqlite3.connect(f"{H}/data/ecr.db")
rd=lambda n: open(f"{H}/sql/{n}.sql").read()
con.executescript(rd("01_schema"))
for t in ["airports","retailers","z_reports","collections"]:
    rows=list(csv.reader(open(f"{H}/data/{t}.csv")))
    con.executemany(f"INSERT INTO {t} VALUES ({','.join('?'*len(rows[0]))})",rows[1:])
con.commit(); con.executescript(rd("03_reconciliation"))
for f in ["02_data_quality","04_analysis"]:
    print("\n==",f)
    for s in rd(f).split(";"):
        if "SELECT" not in s: continue
        q=[l for l in s.splitlines() if l.startswith("-- Q")]; cur=con.execute(s); rows=cur.fetchall()
        print("\n"+(q[0][3:] if q else "")); print([d[0] for d in cur.description]); [print(r) for r in rows[:10]]; print(len(rows),"rows")
os.makedirs(f"{H}/powerbi/data",exist_ok=True)
for v,t in [("v_reconciliation","fact_reconciliation"),("airports","dim_airport"),("retailers","dim_retailer")]:
    cur=con.execute(f"SELECT * FROM {v}")
    with open(f"{H}/powerbi/data/{t}.csv","w",newline="") as fh: w=csv.writer(fh); w.writerow([d[0] for d in cur.description]); w.writerows(cur)
con.close()
