# GFC Financial Analysis Chatbot

## Overview

This project is a rule-based financial chatbot built for the Forage BCGX GenAI program.  
It reads company financial data from a CSV file and answers predefined finance questions using keyword matching and simple routing logic.

The chatbot supports company-level and cross-company analysis for:
- Total revenue
- Net income change and trend
- Profit margin comparison
- Debt-to-asset ratio
- Operating cash flow trend
- Revenue growth
- Asset growth

## Tech Stack

- Python 3.8+
- `pandas` for CSV loading and aggregation

## File Used

- Main script: `chatbot_5.py`
- Default dataset path: `financial_data_summaryreport.csv`

You can also pass a custom CSV path as a command-line argument.

## How to Run

Default file:

```bash
python chatbot_5.py
```

Custom CSV file:

```bash
python chatbot_5.py your_file.csv
```

## Expected CSV Columns

The chatbot expects these columns in the input file:

- `Company`
- `Fiscal Year`
- `Total Revenue`
- `Net Income`
- `Total Assets`
- `Total Liabilities`
- `Cash Flow from Operating Activities`
- `Profit Margin (%)`
- `Debt to Asset Ratio (%)`
- `Revenue Growth (%)`
- `Assets Growth (%)`
- `Net Income Growth (%)`

## Supported Query Menu

You can type a number (`1` to `8`) or ask in natural language.

1. What is the total revenue for each company?  
2. How has net income changed over the last year?  
3. Which company has the highest profit margin?  
4. What is the debt-to-asset ratio for each company?  
5. How has operating cash flow trended over time?  
6. What is [company]'s revenue growth (optionally in [year])?  
7. What is [company]'s asset growth?  
8. What is [company]'s net income trend over the years?

For queries `6`, `7`, and `8`, include a company name.  
For query `6`, you may also include a fiscal year.

## How Query Routing Works

When a question is entered, the script:

1. Checks if the input is a direct menu number (`1`-`8`).
2. Detects a company name by matching text against loaded company names.
3. Extracts a year when a `20xx` pattern exists.
4. Routes to the relevant response function using keyword rules.
5. Returns a help/menu prompt when the input does not match supported intents.

## Example Prompts

- `What is Apple's total revenue in 2023?`
- `How has Tesla's net income changed?`
- `What is Microsoft's revenue growth in 2024?`
- `Tell me about Tesla's asset growth.`
- `What is Apple's net income trend?`

## Output Style

- Currency values are formatted in USD millions (example: `$245,122M`).
- Most comparative outputs are shown by fiscal year.
- Growth and ratio values are returned as percentages.
