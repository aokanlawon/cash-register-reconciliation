"""Creates the SYNTHETIC data set for the cash register reconciliation case study.
No real retailer, airport or payment is represented. Same seed = same data."""
import csv, random, json, datetime as dt, os
random.seed(2026); H=os.path.dirname(os.path.abspath(__file__))
def w(n,h,r):
    with open(f"{H}/data/{n}.csv","w",newline="") as f: c=csv.writer(f); c.writerow(h); c.writerows(r)
airports=[(f"A{i:02}",f"Airport {i:02}",random.choice(["Large","Medium","Small"])) for i in range(1,27)]
cats={"Food and drink":620,"Duty free":1500,"Convenience":480,"Gifts":350,"Services":260}
size={"Large":1.5,"Medium":1.0,"Small":.6}
ret=[]; n=0
for a in airports:
    for _ in range(10):
        n+=1; c=random.choice(list(cats)); ret.append((f"R{n:04}",f"Retailer {n:04}",a[0],c))
sz={a[0]:size[a[2]] for a in airports}
planted=dict(duplicate_z_reports=0,missing_days=0,unpaid=0,part_paid=0,overpaid=0,late=0,unmatched_collections=0)
sales=[]; fee={}; z=0; d0=dt.date(2026,7,1)
for r in ret:
    base=cats[r[3]]*sz[r[2]]*random.uniform(.6,1.5)
    for k in range(92):
        d=d0+dt.timedelta(k)
        if random.random()<.006: planted["missing_days"]+=1; continue
        z+=1; amt=round(base*random.uniform(.7,1.3)*(1.15 if d.weekday()>=4 else 1),2)
        row=(f"Z{z:06}",r[0],d.isoformat(),f"{amt:.2f}"); sales.append(row)
        fee[(r[0],d.isoformat()[:7])]=fee.get((r[0],d.isoformat()[:7]),0)+amt
        if random.random()<.004: sales.append(row); planted["duplicate_z_reports"]+=1
col=[]; c=0
def add(rid,per,att,amt,date,st):
    global c; c+=1; col.append((f"C{c:05}",rid,per,att,f"{amt:.2f}",date.isoformat(),st))
for (rid,per),s in fee.items():
    f=round(s*.05,2); y,m=map(int,per.split("-")); due=dt.date(y,m+1,5); x=random.random()
    if x<.80: add(rid,per,1,f,due,"SETTLED")
    elif x<.88: add(rid,per,1,f,due,"FAILED"); add(rid,per,2,f,due+dt.timedelta(random.choice([5,7,14,18])),"SETTLED")
    elif x<.925: add(rid,per,1,f,due,"FAILED"); add(rid,per,2,f,due+dt.timedelta(7),"FAILED"); planted["unpaid"]+=1
    elif x<.945: add(rid,per,1,f,due,"REVERSED"); planted["unpaid"]+=1
    elif x<.98: add(rid,per,1,round(f*random.uniform(.4,.9),2),due,"SETTLED"); planted["part_paid"]+=1
    else: add(rid,per,1,f,due,"SETTLED"); add(rid,per,1,f,due,"SETTLED"); planted["overpaid"]+=1
for i in range(6): add(f"R9{i:03}",random.choice(["2026-07","2026-08","2026-09"]),1,random.uniform(200,900),dt.date(2026,10,5),"SETTLED"); planted["unmatched_collections"]+=1
planted["late"]=sum(1 for r in col if r[6]=="SETTLED" and r[1]<"R9" and int(r[5][8:])>15)
random.shuffle(sales)
w("airports",["airport_id","airport_name","size_band"],airports)
w("retailers",["retailer_id","retailer_name","airport_id","category"],ret)
w("z_reports",["z_report_no","retailer_id","sale_date","net_sales"],sales)
w("collections",["collection_id","retailer_id","fee_period","attempt_no","amount","collection_date","status"],col)
json.dump(planted,open(f"{H}/data/planted_errors.json","w"),indent=1); print(planted,len(sales),len(col))
