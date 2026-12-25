# 📊 Financial Report Analyzer (PSI & SEC)

An automated Python tool designed for financial analysts and economists to extract key accounting metrics and identify hidden risks from corporate Annual Reports (PDFs) using the Grok API.

## 🎯 Economic Purpose
Reading 200+ page financial reports manually is time-consuming. This script automates the extraction of core fundamentals (Revenue, EBITDA, Net Debt) and leverages LLM reasoning to flag financial and operational risks from footnotes and management discussions.

## 🛠️ Tech Stack
* **Python 3.10+**
* **pypdf:** PDF text extraction
* **Pydantic:** Structured data validation for financial metrics
* **xAI / Grok API:** Financial text analysis and risk synthesis

## 🚀 How to Run
1. Clone the repository:
   ```bash
   git clone https://github.com
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Set your xAI API key and run the analyzer:
   ```bash
   export XAI_API_KEY="your_api_key_here"
   python analyzer.py
   ```
