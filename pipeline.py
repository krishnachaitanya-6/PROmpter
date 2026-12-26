"""The prompt-generation pipeline, behind one interface.

``generate(text)`` is the whole behaviour: analyse the request, pick a
prompt structure for its category, generate the prompt, evaluate it, and
save it to history. ``main.py`` only translates HTTP to this call.

The two Ollama calls cross the seam in ``ollama_client``; they are
parameters (defaulting to the real client) so tests can substitute an
in-memory adapter and exercise this module without a server running.
"""

from architect import select_architecture
from evaluator import evaluate_prompt
from history import save_prompt
import ollama_client

ANALYZER_SYSTEM_PROMPT = """
You are an expert Natural Language Understanding system.

Analyze the user's request.

Identify:

1. Task category
2. Main objective
3. Important requirements
4. Constraints
5. Missing information

Possible categories:

- Image Generation
- Web Development
- Software Development
- AI Agent Development
- Data Analysis
- Content Writing
- Research
- Other

Return ONLY valid JSON.

Format:

{
    "category": "",
    "objective": "",
    "requirements": [],
    "constraints": [],
    "missing_information": []
}
"""


def _generator_system_prompt(analysis, architecture):
    return f"""
You are PROmpter, a professional AI Prompt Engineer.

Your job is to convert ordinary human language
into precise, effective and actionable AI prompts.

Follow these rules:

1. Preserve the original user's intention.
2. Improve clarity and specificity.
3. Remove ambiguity where possible.
4. Do not invent user requirements.
5. Add relevant professional instructions.
6. Avoid unnecessary repetition.
7. Use the appropriate structure for the task.

IMPORTANT:

If essential information is missing, use
clearly marked placeholders instead of
inventing details.

If the task cannot be meaningfully completed
without clarification, indicate that clarification
is required.

ANALYSIS:

{analysis}

REQUIRED PROMPT STRUCTURE:

{architecture}

Return only the final generated prompt.
"""


async def generate(text, *, chat=None, chat_json=None, save=None):
    """Turn plain user text into a structured prompt.

    Returns a dict with the analysis, the generated prompt, and its
    evaluation. Raises whatever the model call raises (connection
    errors, timeouts, malformed JSON) for the caller to translate.
    """
    chat = chat or ollama_client.chat
    chat_json = chat_json or ollama_client.chat_json
    save = save or save_prompt

    # 1. Understand the request
    analysis = await chat_json(
        [
            {"role": "system", "content": ANALYZER_SYSTEM_PROMPT},
            {"role": "user", "content": text},
        ]
    )

    # 2. Select prompt structure
    architecture = select_architecture(analysis["category"])

    # 3. Generate professional prompt
    prompt = await chat(
        [
            {
                "role": "system",
                "content": _generator_system_prompt(analysis, architecture),
            },
            {"role": "user", "content": text},
        ]
    )

    # 4. Evaluate the result
    evaluation = evaluate_prompt(prompt)

    # 5. Save prompt history
    save(text, prompt, analysis["category"])

    return {
        "success": True,
        "category": analysis["category"],
        "analysis": analysis,
        "generated_prompt": prompt,
        "evaluation": evaluation,
    }
