# Financial Chatbot Documentation

## Overview

This project contains **three chatbot implementations** for analyzing financial data of Apple, Microsoft, and Tesla (FY2022-2024):

1. **Rule-Based Chatbot** (`chatbot_5.py`) - Simple keyword-based Q&A
2. **Smart LLM Chatbot** (`smart_chatbot.py`) - AI-powered natural language understanding
3. **Web UI** (`chatbot_ui.py`) - Dark mode Streamlit interface

---

## Data Source

- **Input:** `financial_data_summaryreport.csv`
- **Contains:** Revenue, net income, assets, liabilities, cash flow, profit margins, debt ratios, growth metrics
- **Companies:** Apple, Microsoft, Tesla
- **Period:** Fiscal years 2022-2024

---

## Chatbot 1: Rule-Based (`chatbot_5.py`)

### What It Does
Answers predefined questions using keyword matching and simple logic.

### How to Run
```bash
python chatbot_5.py
```

### Supported Questions
1. Total revenue for each company
2. Net income year-over-year change
3. Which company has highest profit margin
4. Debt-to-asset ratio by company
5. Operating cash flow trends
6. Revenue growth (by company/year)
7. Asset growth (by company)
8. Net income trend (by company)

### Example Queries
```
What is Apple's total revenue in 2023?
How has Tesla's net income changed?
What is Microsoft's revenue growth in 2024?
3
```

Type `menu` for help or `exit` to quit.

---

## Chatbot 2: Smart LLM (`smart_chatbot.py`)

### What It Does
Uses Google Gemini AI to understand questions and provide concise answers based on the financial data.

### Features
- Natural language understanding (ask in your own words)
- Answers grounded in dataset only (no made-up information)
- Concise 2-4 sentence responses with exact numbers

### Setup Requirements

1. **Get API Key** (free):
   - Go to https://aistudio.google.com/apikey
   - Click "Create API Key"
   - Copy the key

2. **Add to `.env` file:**
   ```
   GEMINI_API_KEY=your_actual_key_here
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

### How It Works
- Loads all financial data as context
- Sends your question + data to Gemini AI
- Returns a concise, data-backed answer

---

## Chatbot 3: Web UI (`chatbot_ui.py`)

### What It Does
Provides a beautiful dark-themed web interface powered by the Smart LLM Chatbot.

### Features
- Dark mode design (#0f0f0f background)
- Chat history
- 6 example question buttons
- Real-time AI responses
- Clear chat option

### How to Run
```bash
streamlit run chatbot_ui.py
```

Your browser will open automatically at `http://localhost:8501`

### Interface
- **Chat area:** Shows conversation history
- **Example buttons:** Click to ask common questions
- **Input box:** Type your own questions
- **Clear Chat:** Reset the conversation

---

## Quick Start Guide

### Step 1: Install Dependencies
```bash
pip install pandas python-dotenv httpx streamlit
```

### Step 2: Get Gemini API Key
1. Visit https://aistudio.google.com/apikey
2. Create an API key (free, no credit card needed)
3. Copy the key

### Step 3: Configure Environment
Create or edit `.env` file:
```
GEMINI_API_KEY=your_key_here
```

### Step 4: Choose Your Chatbot

**Option A - Rule-Based (No AI needed):**
```bash
python chatbot_5.py
```

**Option B - Smart AI Web Interface:**
```bash
streamlit run chatbot_ui.py
```

---

## Example Questions

### Financial Performance
- What is Apple's revenue in 2024?
- Which company has the highest profit margin?
- Compare Microsoft and Tesla profitability

### Growth Analysis
- How has Tesla's net income changed over the years?
- Which company grew revenue the fastest?
- What is Microsoft's revenue growth trend?

### Financial Health
- What is Apple's debt-to-asset ratio?
- Compare cash flow margins across all companies
- Which company is most leveraged?

### Summary
- What are the key financial findings?
- Which company performed best overall?
- How do the three companies compare?

---

## File Structure

```
├── chatbot_5.py                      # Rule-based chatbot
├── smart_chatbot.py                  # LLM-powered chatbot engine
├── chatbot_ui.py                     # Streamlit web interface
├── financial_data_summaryreport.csv  # Financial dataset
├── analysis.ipynb                    # Data analysis notebook
├── requirements.txt                  # Python dependencies
├── .env                              # API keys (create this)
└── .env.example                      # API key template
```

---

## Troubleshooting

### "LLM not available" error
- Check that `.env` file exists in project folder
- Verify `GEMINI_API_KEY=` is set correctly
- Make sure there are no spaces around the `=` sign

### "Data file not found" error
- Ensure `financial_data_summaryreport.csv` is in the same folder
- Check file name spelling

### Streamlit won't start
- Make sure you're in the project directory
- Try: `python -m streamlit run chatbot_ui.py`

### API quota exceeded
- Gemini free tier has limits
- Wait a few minutes or get a new API key

---

## Technical Details

### Dependencies
- **pandas**: Data loading and processing
- **python-dotenv**: Environment variable management
- **httpx**: HTTP requests to Gemini API
- **streamlit**: Web interface framework

### LLM Configuration
- **Model:** Google Gemini 2.0 Flash
- **Temperature:** 0.1 (factual, consistent answers)
- **Max tokens:** 300 (concise responses)
- **Context:** Full financial dataset sent with each query

### Data Format
Values in millions USD:
- Revenue: $391,035M = $391.035 billion
- All metrics calculated from raw financial statements
- Growth rates are year-over-year percentages

---

## Notes

- The LLM chatbot only answers questions about the available data (FY2022-2024)
- It will not make predictions or provide investment advice
- All responses are based on historical financial statements
- The chatbot does not access real-time data or the internet
