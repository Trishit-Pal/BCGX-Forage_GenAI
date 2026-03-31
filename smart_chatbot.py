import os
import warnings
from typing import List

import httpx
import pandas as pd
from dotenv import load_dotenv

warnings.filterwarnings("ignore")
load_dotenv()

SYSTEM_PROMPT = """You are a concise financial analyst assistant. You answer questions ONLY using the provided data context about Apple, Microsoft, and Tesla (FY2022-2024).

Rules:
- Answer in 2-4 sentences max. Be direct and specific.
- Use exact numbers from the context. Format currency in $M (millions).
- If the data is not in the context, say "That information is not available in the dataset."
- Never invent or estimate figures. Only state what the data shows.
- When comparing companies, state the ranking clearly.
- For growth/trend questions, state direction and percentage."""

GEMINI_MODEL = "gemini-2.0-flash"
GEMINI_URL = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent"


class FinancialDataLoader:
    def __init__(self, csv_path: str = "financial_data_summaryreport.csv"):
        if not os.path.exists(csv_path):
            raise FileNotFoundError(f"Data file not found: {csv_path}")
        self.df = pd.read_csv(csv_path)
        self.df["Fiscal Year"] = self.df["Fiscal Year"].astype(int)
        self.companies = self.df["Company"].unique().tolist()
        self.years = sorted(self.df["Fiscal Year"].unique().tolist())


def build_context(df: pd.DataFrame) -> str:
    lines = []

    for company in df["Company"].unique():
        dc = df[df["Company"] == company].sort_values("Fiscal Year")
        lines.append(f"\n=== {company} ===")
        for _, r in dc.iterrows():
            yr = int(r["Fiscal Year"])
            lines.append(
                f"FY{yr}: Revenue ${r['Total Revenue']:,.0f}M | "
                f"Net Income ${r['Net Income']:,.0f}M | "
                f"Assets ${r['Total Assets']:,.0f}M | "
                f"Liabilities ${r['Total Liabilities']:,.0f}M | "
                f"Operating Cash Flow ${r['Cash Flow from Operating Activities']:,.0f}M | "
                f"Profit Margin {r['Profit Margin (%)']:.2f}% | "
                f"Debt-to-Asset {r['Debt to Asset Ratio (%)']:.2f}% | "
                f"Cash Flow Margin {r['Cash Flow Margin (%)']:.2f}%"
            )
            if pd.notna(r.get("Revenue Growth (%)")):
                lines.append(
                    f"  Growth YoY: Revenue {r['Revenue Growth (%)']:+.2f}% | "
                    f"Net Income {r['Net Income Growth (%)']:+.2f}% | "
                    f"Assets {r['Assets Growth (%)']:+.2f}% | "
                    f"Liabilities {r['Liabilities Growth (%)']:+.2f}% | "
                    f"Cash Flow {r['Cash Flow Growth (%)']:+.2f}%"
                )
        avg = dc.mean(numeric_only=True)
        lines.append(
            f"Averages (FY2022-2024): Profit Margin {avg['Profit Margin (%)']:.2f}% | "
            f"Debt-to-Asset {avg['Debt to Asset Ratio (%)']:.2f}% | "
            f"Cash Flow Margin {avg['Cash Flow Margin (%)']:.2f}%"
        )
        rev_g = dc["Revenue Growth (%)"].dropna()
        ni_g = dc["Net Income Growth (%)"].dropna()
        if not rev_g.empty:
            lines.append(f"Avg Revenue Growth: {rev_g.mean():.2f}% | Avg Net Income Growth: {ni_g.mean():.2f}%")

    lines.append("\n=== Cross-Company Rankings ===")
    avgs = df.groupby("Company").agg({
        "Profit Margin (%)": "mean",
        "Debt to Asset Ratio (%)": "mean",
        "Revenue Growth (%)": "mean",
        "Net Income Growth (%)": "mean",
        "Cash Flow Margin (%)": "mean",
    })
    pm = avgs["Profit Margin (%)"].sort_values(ascending=False)
    lines.append("Profit Margin Ranking: " + ", ".join(f"{c} {v:.2f}%" for c, v in pm.items()))

    da = avgs["Debt to Asset Ratio (%)"].sort_values()
    lines.append("Debt-to-Asset Ranking (lower=better): " + ", ".join(f"{c} {v:.2f}%" for c, v in da.items()))

    rg = avgs["Revenue Growth (%)"].sort_values(ascending=False)
    lines.append("Revenue Growth Ranking: " + ", ".join(f"{c} {v:.2f}%" for c, v in rg.items()))

    cf = avgs["Cash Flow Margin (%)"].sort_values(ascending=False)
    lines.append("Cash Flow Margin Ranking: " + ", ".join(f"{c} {v:.2f}%" for c, v in cf.items()))

    latest = df[df["Fiscal Year"] == df["Fiscal Year"].max()].sort_values("Total Revenue", ascending=False)
    yr = int(df["Fiscal Year"].max())
    lines.append(f"\nFY{yr} Revenue Leader: {latest.iloc[0]['Company']} at ${latest.iloc[0]['Total Revenue']:,.0f}M")

    lines.append(
        "\nKey Findings: Microsoft leads in profitability (35.60% margin) and revenue growth (11.28%). "
        "Apple has highest revenue but flat growth and high leverage (84.14% debt-to-asset). "
        "Tesla shows strong asset growth but volatile earnings (net income dropped 52% in FY2024)."
    )

    return "\n".join(lines)


class SmartChatbot:
    VALID_TOPICS = [
        "revenue", "income", "profit", "margin", "debt", "asset", "liabilit",
        "cash flow", "growth", "apple", "microsoft", "tesla", "compare",
        "highest", "lowest", "best", "worst", "performance", "trend", "ratio",
        "financial", "company", "earning", "loss", "risk", "leverage",
        "overall", "summary", "finding", "analysis", "which", "who", "how",
    ]

    def __init__(self, csv_path: str = "financial_data_summaryreport.csv"):
        self.data = FinancialDataLoader(csv_path)
        self.context = build_context(self.data.df)
        self.api_key = os.getenv("GEMINI_API_KEY", "")
        self.has_key = bool(self.api_key) and self.api_key != "your_gemini_api_key_here"

    def ask(self, question: str) -> str:
        question = question.strip()
        if not question:
            return "Please enter a question."

        if not any(kw in question.lower() for kw in self.VALID_TOPICS):
            return (
                "I can only answer questions about financial data for "
                "Apple, Microsoft, and Tesla (FY2022-2024)."
            )

        if not self.has_key:
            return "LLM not available. Set GEMINI_API_KEY in your .env file."

        full_prompt = (
            f"{SYSTEM_PROMPT}\n\n"
            f"--- FINANCIAL DATA ---\n{self.context}\n--- END DATA ---\n\n"
            f"Question: {question}"
        )

        payload = {
            "contents": [{"parts": [{"text": full_prompt}]}],
            "generationConfig": {
                "temperature": 0.1,
                "maxOutputTokens": 300,
            },
        }

        try:
            with httpx.Client(verify=False, timeout=30.0) as client:
                resp = client.post(
                    f"{GEMINI_URL}?key={self.api_key}",
                    headers={"Content-Type": "application/json"},
                    json=payload,
                )
                resp.raise_for_status()
                data = resp.json()
                answer = data["candidates"][0]["content"]["parts"][0]["text"].strip()
                return answer if answer else "Could not generate a response. Please rephrase."
        except httpx.HTTPStatusError as e:
            return f"API error ({e.response.status_code}): {e.response.text[:200]}"
        except Exception as e:
            return f"Error: {e}"
