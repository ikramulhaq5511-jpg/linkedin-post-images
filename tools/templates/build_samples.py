"""Build the two sample posts: Monday interview Q&A card (PNG) and Friday challenge carousel (PDF + cover PNG)."""
from icon import icon

NAVY = "#0B1F3A"; NAVY2 = "#132D55"; GOLD = "#F2B632"; GOLD_D = "#D99A12"; LIGHT = "#F4F7FB"; GREEN = "#1FA45B"

LOGO = lambda c: f"""<svg width="46" height="40" viewBox="0 0 46 40"><rect x="2" y="24" width="8" height="14" rx="2" fill="{c}"/><rect x="14" y="16" width="8" height="22" rx="2" fill="{c}"/><rect x="26" y="9" width="8" height="29" rx="2" fill="{c}"/><path d="M6 16 L20 6 L30 10 L42 2" stroke="{GOLD}" stroke-width="3.4" fill="none" stroke-linecap="round" stroke-linejoin="round"/><path d="M36 2 L42 2 L42 8" stroke="{GOLD}" stroke-width="3.4" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>"""

def brand(dark=True):
    c = "#fff" if dark else NAVY
    sub = "#C9D4E5" if dark else "#4A5B76"
    return f"""<div class="brand">{LOGO(c)}<div><div class="bn" style="color:{c}">Ikram Ul Haq</div><div class="bs" style="color:{sub}">Accounting &amp; Finance</div></div></div>"""

BASE_CSS = f"""
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:1080px;height:1350px}}
body{{font-family:Inter,sans-serif;-webkit-font-smoothing:antialiased}}
.page{{width:1080px;height:1350px;position:relative;overflow:hidden;page-break-after:always}}
.brand{{position:absolute;left:60px;top:52px;display:flex;gap:16px;align-items:center}}
.bn{{font-family:Montserrat;font-weight:800;font-size:31px;line-height:1}}
.bs{{font-weight:500;font-size:22px;margin-top:6px}}
.kicker{{display:inline-block;background:{GOLD};color:{NAVY};font-family:Montserrat;font-weight:800;font-size:21px;letter-spacing:.14em;padding:12px 22px;border-radius:12px}}
.h1{{font-family:Montserrat;font-weight:800;line-height:1.04;letter-spacing:-.01em}}
.gold{{color:{GOLD}}} .goldd{{color:{GOLD_D}}}
.nb{{white-space:nowrap}}
"""

def page_html(pages_html, extra_css=""):
    return f"<!doctype html><html><head><meta charset='utf-8'><style>{BASE_CSS}{extra_css}</style></head><body>{''.join(pages_html)}</body></html>"

# ---------------- MONDAY: interview Q&A card ----------------
qa = [
    ("How do the three statements connect?",
     "Net profit moves into retained earnings and, under the indirect method, starts operating cash flow. Closing cash ties to the balance sheet."),
    ("Depreciation +AED&nbsp;10,000, fully deductible, 9% marginal tax rate: what changes?",
     "Net profit &minus;9,100. Operating cash +900 (indirect method), the tax saved. Assets and equity both &minus;9,100."),
    ("Can a profitable company run out of cash?",
     "Yes. Slow collections, stock build-up, capex and loan repayments all use cash."),
    ("Where does an accrued expense appear?",
     "As an expense this period and a current liability until paid."),
    ("Stock of AED&nbsp;50,000 bought on credit: effect?",
     "Inventory and payables both +50,000. No P&amp;L effect until sold."),
]
mon_css = f"""
.mon{{background:linear-gradient(180deg,{NAVY} 0px,{NAVY} 445px,{LIGHT} 445px,#fff 100%)}}
.mon .top{{position:absolute;left:60px;right:60px;top:146px}}
.mon .h1{{color:#fff;font-size:72px;margin-top:22px}}
.mon .sub{{color:#C9D4E5;font-size:27px;margin-top:14px}}
.card{{position:absolute;left:60px;right:60px;top:478px;background:#fff;border-radius:26px;box-shadow:0 18px 40px rgba(5,15,35,.18);padding:8px 40px}}
.qa{{display:flex;gap:22px;padding:15px 0;border-bottom:1.5px solid #E6EBF2}}
.qa:last-child{{border-bottom:none}}
.num{{flex:0 0 52px;height:52px;border-radius:14px;background:{NAVY};color:{GOLD};font-family:Montserrat;font-weight:800;font-size:26px;display:flex;align-items:center;justify-content:center;margin-top:2px}}
.q{{font-weight:700;font-size:28px;color:{NAVY};line-height:1.25}}
.a{{font-size:25px;color:#46566F;line-height:1.34;margin-top:6px}}
.tip{{position:absolute;left:60px;right:60px;bottom:52px;background:{NAVY};border-radius:20px;padding:22px 32px;color:#fff;font-size:25px;line-height:1.35;display:flex;gap:18px;align-items:center}}
.tip b{{color:{GOLD};font-family:Montserrat;font-weight:800;white-space:nowrap}}
"""
rows = "".join(f"<div class='qa'><div class='num'>{i}</div><div><div class='q'>{q}</div><div class='a'>{a}</div></div></div>" for i, (q, a) in enumerate(qa, 1))
monday = page_html([f"""<div class="page mon">{brand(True)}
<div class="top"><span class="kicker">INTERVIEW Q&amp;A</span>
<div class="h1">5 questions on the <span class="gold">3&nbsp;financial statements</span></div>
<div class="sub">Asked in accountant interviews, with short model answers</div></div>
<div class="card">{rows}</div>
<div class="tip"><b>Answer tip</b><span>Finish by showing the balance sheet still balances.</span></div>
</div>"""], mon_css)
open("monday.html", "w").write(monday)

# ---------------- FRIDAY: carousel challenge ----------------
fri_css = f"""
.dark{{background:radial-gradient(circle at 85% 15%,{NAVY2} 0%,{NAVY} 60%)}}
.lightp{{background:linear-gradient(180deg,{LIGHT},#fff)}}
.pg{{position:absolute;right:60px;top:62px;font-family:Montserrat;font-weight:800;font-size:22px}}
.body{{position:absolute;left:60px;right:60px;top:170px}}
.cover .h1{{color:#fff;font-size:104px;margin-top:34px}}
.cover .sub{{color:#C9D4E5;font-size:32px;margin-top:28px;line-height:1.4}}
.foot{{position:absolute;left:60px;right:60px;bottom:56px;display:flex;justify-content:space-between;align-items:center;color:{NAVY};font-family:Montserrat;font-weight:800;font-size:26px}}
.dots{{display:flex;gap:10px}} .dot{{width:14px;height:14px;border-radius:7px;background:#C9D4E5}} .dot.on{{background:{GOLD_D};width:38px}}
.swipe{{position:absolute;left:60px;bottom:70px;display:flex;align-items:center;gap:14px;color:{GOLD};font-family:Montserrat;font-weight:800;font-size:30px}}
.qbox{{margin-top:60px;border:2px solid {GOLD};border-radius:24px;padding:30px 34px;color:#fff;font-size:32px;line-height:1.4}}
.tx{{background:#fff;border-radius:24px;box-shadow:0 18px 40px rgba(5,15,35,.14);padding:10px 36px;margin-top:34px}}
.txr{{display:flex;gap:22px;padding:24px 0;border-bottom:1.5px solid #E6EBF2;align-items:flex-start}}
.txr:last-child{{border-bottom:none}}
.ic{{flex:0 0 60px;height:60px;border-radius:16px;background:{NAVY};display:flex;align-items:center;justify-content:center}}
.tt{{font-weight:700;font-size:29px;color:{NAVY}}} .td{{font-size:26px;color:#46566F;margin-top:6px;line-height:1.35}}
.lh{{color:{NAVY};font-size:76px;margin-top:24px}}
.lsub{{color:#46566F;font-size:28px;margin-top:14px;line-height:1.4}}
table.je{{width:100%;border-collapse:separate;border-spacing:0;margin-top:34px;background:#fff;border-radius:22px;overflow:hidden;box-shadow:0 18px 40px rgba(5,15,35,.14);font-size:32px}}
table.je th{{background:{NAVY};color:#fff;text-align:left;padding:20px 26px;font-weight:700;font-size:24px;letter-spacing:.06em}}
table.je td{{padding:28px 28px;border-bottom:1.5px solid #E6EBF2;color:{NAVY}}}
table.je td.n{{text-align:right;font-variant-numeric:tabular-nums;font-weight:600;white-space:nowrap}}
table.je td.cr{{padding-left:64px}}
.conds{{margin-top:34px;background:#fff;border-radius:24px;box-shadow:0 18px 40px rgba(5,15,35,.14);padding:12px 36px}}
.ch{{font-family:Montserrat;font-weight:800;color:{NAVY};font-size:25px;margin-bottom:8px}}
.vc{{display:flex;gap:18px;align-items:flex-start;font-size:29px;color:{NAVY};line-height:1.35;padding:16px 0;border-bottom:1.5px solid #E6EBF2}} .vc:last-of-type{{border-bottom:none}} .vc svg{{flex:0 0 34px;margin-top:3px}}
.cf{{margin-top:28px;font-size:28px;color:#fff;background:{NAVY};border-radius:20px;padding:24px 30px;line-height:1.4}} .cf b{{color:{GOLD}}}
.note{{margin-top:36px;background:{NAVY};color:#fff;border-radius:20px;padding:28px 32px;font-size:29px;line-height:1.4}}
.note b{{color:{GOLD}}}
.ans{{margin-top:36px;display:grid;grid-template-columns:1fr auto;row-gap:0;background:#fff;border-radius:22px;box-shadow:0 18px 40px rgba(5,15,35,.14);padding:14px 36px;font-size:32px;color:{NAVY}}}
.ans div{{padding:24px 0;border-bottom:1.5px solid #E6EBF2}}
.ans .v{{text-align:right;font-weight:700;font-variant-numeric:tabular-nums}}
.ans .tot{{border-bottom:none;font-family:Montserrat;font-weight:800;font-size:34px}}
.ans .tot.v{{color:{GOLD_D}}}
.mist{{margin-top:30px}}
.mi{{display:flex;gap:16px;align-items:flex-start;font-size:29px;color:{NAVY};padding:10px 0;line-height:1.35}}
"""
I = lambda n: icon(n, GOLD, 32)
tx = [
    ("laptop", "Laptop on credit, 1 Dec", "AED&nbsp;6,000 plus 5% VAT. Available for use from 1 Dec."),
    ("shield-check", "Insurance paid upfront, 1 Dec", "12-month policy, AED&nbsp;12,000. Ignore VAT for this item."),
    ("file-text", "Consultancy done in December", "Estimated AED&nbsp;8,000 before VAT. No invoice received yet."),
    ("calculator", "Depreciation on the laptop", "Straight-line over 3 years, no residual value."),
]
tx_rows = "".join(f"<div class='txr'><div class='ic'>{I(n)}</div><div><div class='tt'>{i}. {t}</div><div class='td'>{d}</div></div></div>" for i, (n, t, d) in enumerate(tx, 1))

def je(rows):
    out = "<table class='je'><tr><th>ACCOUNT</th><th style='text-align:right'>DR (AED)</th><th style='text-align:right'>CR (AED)</th></tr>"
    for acc, dr, cr in rows:
        cls = "cr" if cr else ""
        out += f"<tr><td class='{cls}'>{acc}</td><td class='n'>{dr}</td><td class='n'>{cr}</td></tr>"
    return out + "</table>"

TOTAL = 8
def lp(n, kicker, title, sub, inner, nxt='Swipe for the next entry &rarr;'):
    return f"""<div class="page lightp">{brand(False)}<div class="pg" style="color:{NAVY}">{n}/{TOTAL}</div>
<div class="body"><span class="kicker">{kicker}</span><div class="h1 lh">{title}</div><div class="lsub">{sub}</div>{inner}</div>
<div class="foot"><div class="dots">{''.join("<div class='dot on'></div>" if k==n else "<div class='dot'></div>" for k in range(1,TOTAL+1))}</div><div>{nxt}</div></div></div>"""

pages = []
pages.append(f"""<div class="page dark cover">{brand(True)}<div class="pg" style="color:{GOLD}">1/{TOTAL}</div>
<div class="body" style="top:290px"><span class="kicker">TRY IT YOURSELF</span>
<div class="h1">Month-end <span class="gold">journal entry</span> challenge</div>
<div class="sub">Four December transactions for a UAE company.<br>Post the entries, then find December&rsquo;s total P&amp;L expense.</div>
<div class="qbox">Amounts in AED. The answer is on page 8.</div></div>
<div class="swipe">Swipe to start {icon('arrow-right', GOLD, 34, 2.8)}</div></div>""")
pages.append(lp(2, "THE TRANSACTIONS", "What happened in December", "Write your entries before you swipe.", f"<div class='tx'>{tx_rows}</div>", nxt='Swipe for the answers &rarr;'))
pages.append(lp(3, "ENTRY 1", "Laptop bought on credit", "VAT you can recover is not part of the asset&rsquo;s cost.",
    je([("Equipment (laptop)", "6,000", ""), ("VAT recoverable", "300", ""), ("Accounts payable", "", "6,300")]) +
    f"<div class='note'><b>Why:</b> recoverable input VAT is an asset until it is claimed in the VAT return. Next page: when it can be recovered.</div>"))
C = lambda t: f"<div class='vc'>{icon('check', GREEN, 34, 3)}<span>{t}</span></div>"
pages.append(lp(4, "UAE VAT", "When input VAT can be recovered", "All of these conditions must be met.",
    "<div class='conds'>" + C("The buyer is VAT-registered and uses the laptop to make taxable supplies") +
    C("The cost is not blocked under Article 53 of the VAT Executive Regulations") +
    C("A valid tax invoice is held (an e-invoice where e-invoicing applies)") +
    C("The supplier is paid, or will be within 6 months after the agreed payment date") +
    C("Supplier and supply checks under FTA Decision 13/2026 are done (they may be skipped below AED&nbsp;10,000)") +
    "</div><div class='cf'><b>Timing:</b> claim it in the first VAT return period in which all the conditions are met.</div>"))
pages.append(lp(5, "ENTRY 2", "Insurance paid for 12 months", "Pay once, expense one month at a time.",
    je([("Prepaid insurance", "12,000", ""), ("Bank", "", "12,000"), ("Insurance expense (Dec)", "1,000", ""), ("Prepaid insurance", "", "1,000")]) +
    f"<div class='note'><b>31 Dec:</b> AED&nbsp;11,000 stays as a prepayment, covering January to November.</div>"))
pages.append(lp(6, "ENTRY 3", "Work done, no invoice yet", "The expense belongs to the month the service was received.",
    je([("Consultancy expense", "8,000", ""), ("Accrued expenses", "", "8,000")]) +
    f"<div class='note'><b>VAT:</b> with no tax invoice yet, the recovery conditions are not met, so the accrual excludes VAT.</div>"))
pages.append(lp(7, "ENTRY 4", "One month of depreciation", "Available for use from 1 Dec: AED&nbsp;6,000 &divide; 36 = AED&nbsp;166.67",
    je([("Depreciation expense", "166.67", ""), ("Accumulated depreciation", "", "166.67")]) +
    f"<div class='note'><b>31 Dec:</b> the laptop&rsquo;s carrying amount is AED&nbsp;5,833.33.</div>"))
pages.append(lp(8, "THE ANSWER", "December P&amp;L expense", "Only the parts that belong to December.",
    f"""<div class='ans'><div>Insurance (1 of 12 months)</div><div class='v'>1,000.00</div><div>Consultancy accrual</div><div class='v'>8,000.00</div>
<div>Depreciation</div><div class='v'>166.67</div><div class='tot'>Total</div><div class='tot v'>AED&nbsp;9,166.67</div></div>
<div class='mist'><div class='mi'>{icon('triangle-alert', GOLD_D, 30)}<span>Expensing the full AED&nbsp;12,000 premium in December</span></div>
<div class='mi'>{icon('triangle-alert', GOLD_D, 30)}<span>Adding the AED&nbsp;300 recoverable VAT to the laptop&rsquo;s cost</span></div>
<div class='mi'>{icon('triangle-alert', GOLD_D, 30)}<span>Waiting for the invoice before booking the consultancy</span></div></div>""", nxt='Did you get AED&nbsp;9,166.67?'))
open("friday.html", "w").write(page_html(pages, fri_css))
print("ok")
