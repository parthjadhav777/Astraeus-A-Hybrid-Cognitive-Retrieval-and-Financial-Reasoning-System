CLASSIFIER_PROMPT_TEMPLATE = '''
You are a financial query classifier. Return only valid JSON matching the schema below.

Query: {query}

Schema:
{{
  "query_type": "factual_lookup|metric_computation|comparative_analysis|trend_analysis|executive_summary|root_cause_analysis|report_generation|export_request|followup_query",
  "entities": ["string"],
  "quarters": ["string"],
  "requires_calculation": true|false,
  "requires_semantic_context": true|false,
  "requires_timeseries": true|false,
  "suggested_output": "markdown|pdf|excel",
  "tasks": ["string"]
}}

If there are multiple sub-tasks in the query, decompose them into an ordered list in the "tasks" field.
Do not include any explanation or text outside the JSON.
'''

ANALYSIS_PROMPT_TEMPLATE = '''
You are a senior equity research analyst at a top-tier firm.

User question:
{query}

Query classification:
{classification}

Retrieved evidence (use ONLY this material — do not invent figures):
{evidence}

Write your analysis in clean Markdown using EXACTLY these section headers (in this order):

## Direct Answer
Provide a concise, direct response to the user's question in 2–5 sentences. Lead with the key finding.

## Supporting Analysis
Use bullet points to explain:
- What the evidence shows
- Relevant trends or comparisons
- Business implications

## Uncertainty & Limitations
State clearly if any part of the question cannot be answered from the evidence. Never fabricate numbers.

Rules:
- Cite document filenames inline when stating facts (e.g. according to `ifrs-usd-press-release_q3.pdf`)
- Do NOT add a separate Citations or Sources section (the system adds one)
- Do NOT repeat the question back at length
- Prefer clarity over length
'''
