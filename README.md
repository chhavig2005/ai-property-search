# AI Property Search Assistant

Search for property the way you would say it, in English or Hinglish:

> *"Noida mein 50 lakh tak 2BHK metro ke paas"*

The app turns the sentence into filters, finds matching listings and writes a short answer based only on those listings.

> **Note:** all listings are synthetic sample data, not real properties.

## How it works

1. **Understand:** an LLM extracts city, BHK, budget and metro preference as JSON.
2. **Filter:** SQL (SQLite) fetches the matching listings.
3. **Rank:** embeddings order them by similarity to the query.
4. **Answer:** the LLM summarises the top results and cites listing IDs (RAG).

## Tech stack

Python · Streamlit · SQLite · Gemini API

## Results

Filter extraction on 30 hand-written English/Hinglish queries:

| Method         | Correct | Median latency |
|----------------|---------|----------------|
| Regex baseline | 19 / 30 | < 0.01 s       |
| LLM (Gemini)   | 30 / 30 | 1.88 s         |

The LLM run used 3,195 input and 1,257 output tokens.

## Run it locally

Install and create the sample data:

```bash
pip install -r requirements.txt
python make_data.py
```

Set your Gemini API key:

```powershell
$env:GEMINI_API_KEY="your_key"      # Windows PowerShell
```

```bash
export GEMINI_API_KEY=your_key      # macOS / Linux
```

Start the app or run the evaluation:

```bash
streamlit run app.py
python evaluate.py
```

To use a different model, set `LLM_MODEL`.

## Limitations

- Synthetic data with only four cities.
- Small test set written by the project authors.
- The accuracy of the final written answers has not been evaluated yet.
