# Document Triage Agent

A Django service that takes a plain-text trade message and returns structured data from it: message type, product, quantity, destination, timeline, and a flag for anything that needs human review. Processing runs through a LangGraph graph backed by a local Ollama model.

---

## Running locally

**Prerequisites:** Python 3.11+, [Ollama](https://ollama.com) installed and running.

Pull the model first:

```bash
ollama pull llama3
```

Then set up the project:

```bash
cd myproject
python -m venv .venv
source .venv/bin/activate #for Mac/Linux
.venv\Scripts\activate #for Windows
pip install django djangorestframework langgraph langchain-ollama
python manage.py migrate
python manage.py runserver
```

Open `http://localhost:8000` in your browser. Make sure Ollama is running in the background before submitting anything, otherwise the request will time out.

---

## API

**POST** `/api/triage/`

```json
{ "message": "We need 500 units of PP woven bags for Dubai by end of August." }
```

Returns:

```json
{
  "message_type": "purchase_inquiry",
  "product": "PP woven bags",
  "quantity": "500 units",
  "destination": "Dubai",
  "timeline": "end of August",
  "confidence": "high",
  "needs_review": false
}
```

**GET** `/api/triage/history/`

Returns all past results. Supports filtering:

- `?message_type=purchase_inquiry`
- `?needs_review=true`

---

## Model choice

**llama3 (8B)**

The main reason is JSON reliability. Llama 3 follows structured output instructions consistently, it rarely invents extra keys or wraps values in nested objects. The 8B size runs fine on CPU if there's no GPU available, which matters for a local-only setup. It also handles the mixed-language inputs in the test set (message 9 has Chinese text) better than smaller models like Phi-3 mini.

Mistral 7B was the other option. It's fast, but in practice it tends to produce nested objects for fields like `quantity` when given room to do so, which requires more post-processing to flatten.

---

## Handling messy inputs

Real trade messages are often abbreviated, multilingual, or missing half the information. A few things that help:

**Null over guessing.** The extraction prompt asks the model to return `null` for anything it can't extract with reasonable confidence, and explicitly lists placeholder phrases — "TBD", "not confirmed yet", "same as last time" and similar — that should also be treated as null rather than passed through as literal strings.

**Flat string enforcement.** The prompt specifies that all field values must be plain strings with examples (`"500 units"`, `"end of August"`). There's also a post-processing step that flattens any nested dict the model returns anyway, `{"amount": 500, "units": "units"}` becomes `"500 units"`.

**Reviewer node.** The third node in the graph checks the extracted state: if confidence is low, or two or more core fields are null, it sets `needs_review: true`. This catches cases like message 6 ("same product we ordered last time") where nothing useful can be extracted without order history.

**Category definitions.** The classifier gets a description of each category, not just a label. This stops messages like "we looking supplier for PPE items" from being misclassified as `supplier_inquiry` when the sender is clearly a buyer.

---

## Known limitations

**No order history.** Messages that reference a previous order ("same product, same qty") will always return null for product and quantity. There's no way to resolve that without a customer database.

**Quantity ranges are lossy.** "5000–10000 units maybe more" gets stored as a single string. There's no structured min/max, that would need a schema change.

**Single-threaded inference.** Ollama processes one request at a time by default. Concurrent submissions will queue up and feel slow.

**SQLite.** Fine for local use, not suitable if this were ever deployed with concurrent writers.
