import re
import sys
import os


def _load_from_csv(path):
    import pandas as pd
    df = pd.read_csv(path)
    df["Fiscal Year"] = df["Fiscal Year"].astype(int)
    fd, avg = {}, {}
    for company, grp in df.groupby("Company"):
        fd[company] = {}
        for _, row in grp.iterrows():
            yr = int(row["Fiscal Year"])
            fd[company][yr] = {
                "revenue":       row["Total Revenue"],
                "net_income":    row["Net Income"],
                "assets":        row["Total Assets"],
                "liabilities":   row["Total Liabilities"],
                "operating_cf":  row["Cash Flow from Operating Activities"],
                "profit_margin": row["Profit Margin (%)"],
                "debt_to_asset": row["Debt to Asset Ratio (%)"],
            }
        avg[company] = {
            "profit_margin":  grp["Profit Margin (%)"].mean(),
            "debt_to_asset":  grp["Debt to Asset Ratio (%)"].mean(),
            "revenue_growth": grp["Revenue Growth (%)"].mean(),
            "asset_growth":   grp["Assets Growth (%)"].mean(),
            "ni_growth":      grp["Net Income Growth (%)"].mean(),
        }
    return fd, avg


_csv_path = sys.argv[1] if len(sys.argv) > 1 else "financial_data_summaryreport.csv"
if not os.path.exists(_csv_path):
    raise FileNotFoundError(f"Data file not found: {_csv_path}")
_fd, _avg = _load_from_csv(_csv_path)

FINANCIAL_DATA = _fd
AVG_METRICS    = _avg
COMPANIES      = list(FINANCIAL_DATA.keys())
YEARS          = sorted({yr for c in FINANCIAL_DATA.values() for yr in c})

QUERIES = {
    "1": "What is the total revenue for each company?",
    "2": "How has net income changed over the last year?",
    "3": "Which company has the highest profit margin?",
    "4": "What is the debt-to-asset ratio for each company?",
    "5": "How has operating cash flow trended over time?",
    "6": "What is [company]'s revenue growth (optionally in [year])?",
    "7": "What is [company]'s asset growth?",
    "8": "What is [company]'s net income trend over the years?",
}


def fmt(n):
    return f"${n:,.0f}M"


def extract_year(query):
    m = re.search(r"\b(20\d{2})\b", query)
    return int(m.group(1)) if m else None


def extract_company(query):
    q = query.lower()
    for company in COMPANIES:
        if company.lower() in q:
            return company
    return None


def _years_for(company):
    return sorted(FINANCIAL_DATA[company].keys())


def _prev_year(company, year):
    years = _years_for(company)
    idx = years.index(year) if year in years else -1
    return years[idx - 1] if idx > 0 else None


def q1_total_revenue():
    lines = ["Total Revenue by Company:\n"]
    for c in COMPANIES:
        row = "  |  ".join(f"FY{yr}: {fmt(FINANCIAL_DATA[c][yr]['revenue'])}" for yr in _years_for(c))
        lines.append(f"  {c:<12}: {row}")
    latest = YEARS[-1]
    leader = max(COMPANIES, key=lambda c: FINANCIAL_DATA[c].get(latest, {}).get("revenue", 0))
    lines.append(f"\n  FY{latest} leader: {leader} at {fmt(FINANCIAL_DATA[leader][latest]['revenue'])}.")
    return "\n".join(lines)


def q2_net_income_change():
    lines = ["Net Income - Year-on-Year Change:\n"]
    for c in COMPANIES:
        yrs = _years_for(c)
        if len(yrs) < 2:
            lines.append(f"  {c:<12}: not enough data.")
            continue
        y_new, y_old = yrs[-1], yrs[-2]
        ni_old = FINANCIAL_DATA[c][y_old]["net_income"]
        ni_new = FINANCIAL_DATA[c][y_new]["net_income"]
        diff = ni_new - ni_old
        pct  = (diff / abs(ni_old)) * 100 if ni_old else 0
        direction = "increased" if diff > 0 else "decreased"
        lines.append(
            f"  {c:<12}: {fmt(ni_old)} -> {fmt(ni_new)} "
            f"({direction} by {fmt(abs(diff))}, {abs(pct):.1f}%)"
        )
    return "\n".join(lines)


def q3_profit_margin():
    lines = ["Average Profit Margin by Company:\n"]
    ranked = sorted(AVG_METRICS.items(), key=lambda x: x[1]["profit_margin"], reverse=True)
    for rank, (c, m) in enumerate(ranked, 1):
        lines.append(f"  {rank}. {c:<12}: {m['profit_margin']:.2f}%")
    return "\n".join(lines)


def q4_debt_to_asset():
    lines = ["Debt-to-Asset Ratio by Company:\n"]
    for c in COMPANIES:
        row = "  |  ".join(
            f"FY{yr}: {FINANCIAL_DATA[c][yr]['debt_to_asset']:.1f}%"
            for yr in _years_for(c)
        )
        avg = AVG_METRICS[c]["debt_to_asset"]
        lines.append(f"  {c:<12}: {row}  (avg: {avg:.2f}%)")
    return "\n".join(lines)


def q5_cash_flow_trend():
    lines = ["Operating Cash Flow by Company:\n"]
    for c in COMPANIES:
        yrs = _years_for(c)
        row = "  |  ".join(f"FY{yr}: {fmt(FINANCIAL_DATA[c][yr]['operating_cf'])}" for yr in yrs)
        if len(yrs) >= 2:
            cf0   = FINANCIAL_DATA[c][yrs[0]]["operating_cf"]
            cf1   = FINANCIAL_DATA[c][yrs[-1]]["operating_cf"]
            delta = ((cf1 - cf0) / abs(cf0)) * 100 if cf0 else 0
            trend = f"overall change: {delta:+.1f}%"
        else:
            trend = "insufficient data"
        lines.append(f"  {c:<12}: {row}  ({trend})")
    return "\n".join(lines)


def q6_revenue_growth(company, year=None):
    yrs = _years_for(company)
    if year:
        if year not in FINANCIAL_DATA[company]:
            return f"No data available for {company} in {year}."
        prev = _prev_year(company, year)
        if prev is None:
            return f"Revenue growth for {company} in {year} cannot be calculated (no prior year data)."
        r0 = FINANCIAL_DATA[company][prev]["revenue"]
        r1 = FINANCIAL_DATA[company][year]["revenue"]
        g  = ((r1 - r0) / abs(r0)) * 100 if r0 else 0
        return (
            f"{company} revenue growth in FY{year}:\n"
            f"  FY{prev}: {fmt(r0)} -> FY{year}: {fmt(r1)}\n"
            f"  Growth: {g:+.2f}%"
        )
    lines = [f"{company} Revenue Growth - Year-on-Year:\n"]
    for i in range(1, len(yrs)):
        y0, y1 = yrs[i-1], yrs[i]
        r0 = FINANCIAL_DATA[company][y0]["revenue"]
        r1 = FINANCIAL_DATA[company][y1]["revenue"]
        g  = ((r1 - r0) / abs(r0)) * 100 if r0 else 0
        lines.append(f"  FY{y0} -> FY{y1}: {g:+.2f}%")
    avg = AVG_METRICS.get(company, {}).get("revenue_growth")
    if avg is not None:
        lines.append(f"\n  Average annual revenue growth: {avg:.2f}%")
    return "\n".join(lines)


def q7_asset_growth(company):
    yrs = _years_for(company)
    if len(yrs) < 2:
        return f"Not enough data to calculate {company}'s asset growth."
    lines = [f"{company} Asset Growth - Year-on-Year:\n"]
    for i in range(1, len(yrs)):
        y0, y1 = yrs[i-1], yrs[i]
        a0 = FINANCIAL_DATA[company][y0]["assets"]
        a1 = FINANCIAL_DATA[company][y1]["assets"]
        g  = ((a1 - a0) / abs(a0)) * 100 if a0 else 0
        lines.append(f"  FY{y0} -> FY{y1}: {fmt(a0)} -> {fmt(a1)}  ({g:+.2f}%)")
    avg = AVG_METRICS.get(company, {}).get("asset_growth")
    if avg is not None:
        lines.append(f"\n  Average annual asset growth: {avg:.2f}%")
    return "\n".join(lines)


def q8_net_income_trend(company):
    yrs = _years_for(company)
    if len(yrs) < 2:
        return f"Not enough data to analyse {company}'s net income trend."
    lines = [f"{company} Net Income Trend:\n"]
    for i in range(1, len(yrs)):
        y0, y1 = yrs[i-1], yrs[i]
        n0 = FINANCIAL_DATA[company][y0]["net_income"]
        n1 = FINANCIAL_DATA[company][y1]["net_income"]
        direction = "increased" if n1 > n0 else "decreased" if n1 < n0 else "unchanged"
        pct = (abs(n1 - n0) / abs(n0)) * 100 if n0 else 0
        lines.append(f"  FY{y0} -> FY{y1}: {direction} from {fmt(n0)} to {fmt(n1)} ({pct:.1f}%)")
    avg_g = AVG_METRICS.get(company, {}).get("ni_growth")
    if avg_g is not None:
        label = "grew" if avg_g > 0 else "declined"
        lines.append(f"\n  On average, {company}'s net income {label} by {abs(avg_g):.2f}% per year.")
    return "\n".join(lines)


def simple_chatbot(user_query):
    raw = user_query.strip()
    q   = raw.lower()

    if raw == "1": return q1_total_revenue()
    if raw == "2": return q2_net_income_change()
    if raw == "3": return q3_profit_margin()
    if raw == "4": return q4_debt_to_asset()
    if raw == "5": return q5_cash_flow_trend()
    if raw in ("6", "7", "8"):
        return f"For query {raw}, please include a company name. Example: What is Apple's revenue growth in 2023?"

    company = extract_company(q)
    year    = extract_year(q)

    if company:
        if any(kw in q for kw in ("revenue growth", "revenue grew", "revenue increased")):
            return q6_revenue_growth(company, year)

        if any(kw in q for kw in ("asset growth", "assets growth", "asset grew")):
            return q7_asset_growth(company)

        if any(kw in q for kw in ("net income trend", "income trend")):
            return q8_net_income_trend(company)

        if any(kw in q for kw in ("net income changed", "net income change",
                                   "income changed", "income change")):
            yrs = _years_for(company)
            if len(yrs) < 2:
                return f"Not enough data to determine {company}'s net income change."
            y_new, y_old = yrs[-1], yrs[-2]
            if year and year in FINANCIAL_DATA[company]:
                y_new = year
                prev  = _prev_year(company, year)
                if prev is None:
                    return f"No prior year available to compare {company}'s net income in {year}."
                y_old = prev
            n0  = FINANCIAL_DATA[company][y_old]["net_income"]
            n1  = FINANCIAL_DATA[company][y_new]["net_income"]
            diff = n1 - n0
            pct  = (diff / abs(n0)) * 100 if n0 else 0
            direction = "increased" if diff > 0 else "decreased"
            return f"{company}'s net income {direction} by {fmt(abs(diff))} ({abs(pct):.2f}%) from FY{y_old} to FY{y_new}."

        if any(kw in q for kw in ("net income", "earnings")):
            return q8_net_income_trend(company)

        if any(kw in q for kw in ("total revenue", "revenue")):
            if year:
                if year not in FINANCIAL_DATA[company]:
                    return f"No data available for {company} in {year}."
                return f"{company} total revenue in FY{year}: {fmt(FINANCIAL_DATA[company][year]['revenue'])}."
            yrs = _years_for(company)
            row = "  |  ".join(f"FY{yr}: {fmt(FINANCIAL_DATA[company][yr]['revenue'])}" for yr in yrs)
            return f"{company} total revenue:\n  {row}"

        if any(kw in q for kw in ("profit margin", "margin")):
            avg = AVG_METRICS.get(company, {}).get("profit_margin", 0)
            return f"{company} average profit margin (FY{YEARS[0]}-FY{YEARS[-1]}): {avg:.2f}%"

        if any(kw in q for kw in ("debt", "leverage", "liabilit")):
            avg = AVG_METRICS.get(company, {}).get("debt_to_asset", 0)
            yrs = _years_for(company)
            row = "  |  ".join(
                f"FY{yr}: {FINANCIAL_DATA[company][yr]['debt_to_asset']:.1f}%"
                for yr in yrs
            )
            return f"{company} debt-to-asset ratio:\n  {row}\n  Average: {avg:.2f}%"

        if any(kw in q for kw in ("cash flow", "operating cash")):
            yrs = _years_for(company)
            row = "  |  ".join(
                f"FY{yr}: {fmt(FINANCIAL_DATA[company][yr]['operating_cf'])}" for yr in yrs
            )
            return f"{company} operating cash flow:\n  {row}"

    if any(kw in q for kw in ("total revenue", "all revenue")):
        return q1_total_revenue()
    if any(kw in q for kw in ("net income changed", "net income change",
                               "income changed", "how has net income")):
        return q2_net_income_change()
    if any(kw in q for kw in ("profit margin", "highest margin", "most profitable")):
        return q3_profit_margin()
    if any(kw in q for kw in ("debt", "leverage", "debt-to-asset")):
        return q4_debt_to_asset()
    if any(kw in q for kw in ("cash flow", "operating cash")):
        return q5_cash_flow_trend()
    if "revenue growth" in q:
        summary = "\n".join(
            f"  {c}: avg revenue growth {AVG_METRICS[c]['revenue_growth']:.2f}%"
            for c in COMPANIES
        )
        return "Please mention a company for detailed revenue growth. Example: What is Microsoft's revenue growth in 2024?\n\n" + summary
    if any(kw in q for kw in ("asset growth", "assets growth")):
        summary = "\n".join(
            f"  {c}: avg asset growth {AVG_METRICS[c]['asset_growth']:.2f}%"
            for c in COMPANIES
        )
        return "Please mention a company for detailed asset growth. Example: Tell me about Tesla's asset growth.\n\n" + summary
    if "net income trend" in q:
        return "Please mention a company to see its net income trend. Example: What is Apple's net income trend?"
    if "revenue" in q:
        return q1_total_revenue()

    if q in ("help", "menu", "queries", "options", "?"):
        return show_menu()
    if q in ("exit", "quit", "bye", "q"):
        return "EXIT"

    return "I can only answer predefined queries. Type 'menu' to see available questions."


def show_menu():
    lines = ["Available queries:\n"]
    for key, text in QUERIES.items():
        lines.append(f"  {key}. {text}")
    lines.append("\nType a number (1-8), ask a question, or type 'exit' to quit.")
    lines.append("Tip: include a company name for company-specific answers.")
    return "\n".join(lines)


def main():
    print(f"\nGFC Financial Chatbot | Source: {_csv_path}")
    print(show_menu())
    print("\nExamples:")
    print("  What is Apple's total revenue in 2023?")
    print("  How has Tesla's net income changed?")
    print("  What is Microsoft's revenue growth in 2024?")
    print("  Tell me about Tesla's asset growth.")
    print("  What is Apple's net income trend?")

    while True:
        try:
            user_input = input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye.")
            break
        if not user_input:
            continue
        response = simple_chatbot(user_input)
        if response == "EXIT":
            print("Bot: Goodbye.")
            break
        print(f"\nBot: {response}\n")


if __name__ == "__main__":
    main()
