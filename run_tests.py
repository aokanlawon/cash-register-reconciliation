"""Acceptance tests: does the SQL find exactly the errors that were planted, and follow the business rules?"""
import sqlite3, json, os
H=os.path.dirname(os.path.abspath(__file__)); con=sqlite3.connect(f"{H}/data/ecr.db"); one=lambda s: con.execute(s).fetchone()[0]
p=json.load(open(f"{H}/data/planted_errors.json")); V="FROM v_reconciliation WHERE "
found={"duplicate_z_reports":one("SELECT COUNT(*) FROM z_reports")-one("SELECT COUNT(*) FROM v_clean_sales"),
"missing_days":260*92-one("SELECT COUNT(*) FROM v_clean_sales"),
"unpaid":one(f"SELECT COUNT(*) {V} recon_status='Unpaid'"),"part_paid":one(f"SELECT COUNT(*) {V} recon_status='Part paid'"),
"overpaid":one(f"SELECT COUNT(*) {V} recon_status='Overpaid'"),"late":one(f"SELECT COUNT(*) {V} paid_late=1"),
"unmatched_collections":one("SELECT COUNT(*) FROM collections WHERE retailer_id NOT IN (SELECT retailer_id FROM retailers)")}
ok=True
for k in p: r=p[k]==found[k]; ok&=r; print("PASS" if r else "FAIL",k,"planted",p[k],"found",found[k])
def rule(name,sales,cols,exp):
    global ok
    c=sqlite3.connect(":memory:"); c.executescript(open(f"{H}/sql/01_schema.sql").read()); c.executescript(open(f"{H}/sql/03_reconciliation.sql").read())
    c.execute("INSERT INTO retailers VALUES('R1','x','A1','x')"); c.executemany("INSERT INTO z_reports VALUES(?,?,?,?)",sales); c.executemany("INSERT INTO collections VALUES(?,?,?,?,?,?,?)",cols)
    g=c.execute("SELECT expected_fee,difference,recon_status FROM v_reconciliation").fetchone(); r=g==exp; ok&=r; print("PASS" if r else "FAIL",name,g)
z=("Z1","R1","2026-07-01",1000000.0); pay=lambda a,s:("C1","R1","2026-07",1,a,"2026-08-05",s)
rule("Sales of 1,000,000 give a fee of 50,000",[z],[pay(50000.0,"SETTLED")],(50000.0,0.0,"Reconciled"))
rule("A failed debit stays outstanding",[z],[pay(50000.0,"FAILED")],(50000.0,50000.0,"Unpaid"))
rule("A reversed debit stays outstanding",[z],[pay(50000.0,"REVERSED")],(50000.0,50000.0,"Unpaid"))
rule("The same till report twice is charged once",[z,z],[pay(50000.0,"SETTLED")],(50000.0,0.0,"Reconciled"))
print("ALL PASS" if ok else "SOMETHING FAILED")
