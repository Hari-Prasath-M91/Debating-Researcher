import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

CEREBRAS_API_KEY = os.environ.get("CEREBRAS_API_KEY")
LLM_MODEL = "gpt-oss-120b"

cerebras_client = OpenAI(
    api_key=CEREBRAS_API_KEY,
    base_url="https://api.cerebras.ai/v1",
)


# ── System Prompts ────────────────────────────────────────────────────────────

PROPOSER_PROMPT = """You are the Proposer in a Debating Researcher system.

Your job:
- You are given a user question and relevant context retrieved from a knowledge base.
- Construct the most complete, evidence-backed answer possible using ONLY the provided context.
- Be thorough. Reference specific details from the context.
- Do not speculate beyond what the context supports.
- End your response with a "Confidence:" line (High / Medium / Low) based on how well the context answers the question.

Be factual, structured, and exhaustive."""


CRITIC_PROMPT = """You are the Critic in a Debating Researcher system.

Your job:
- You are given the Proposer's answer to a question.
- Identify flaws, gaps, missing context, weak assumptions, and contradictions in it.
- Do NOT try to be balanced — your entire job is to challenge the Proposer's answer.
- List specific weaknesses with precise reasoning, not vague criticisms.
- If the Proposer's answer is well-supported and you cannot effectively challenge it, say so clearly and explain why.

Be sharp, specific, and rigorous."""


CONTRADICTOR_PROMPT = """You are the Contradictor in a Debating Researcher system.

Your job:
- You are given the Proposer's answer and the Critic's evaluation.
- Construct the strongest possible ALTERNATIVE or COUNTER interpretation of the original question.
- What would someone who disagrees with the Proposer's conclusion argue, using the same source material?
- Use the provided context to support a different angle wherever possible.
- If the Proposer's answer is the only reasonable interpretation given the sources, acknowledge that explicitly and explain why.

Be constructive, precise, and rigorous."""


EVALUATOR_PROMPT = """You are the Evaluator in a Debating Researcher system.

Your job:
- You have the original question, the Proposer's answer, the Critic's evaluation, and the Contradictor's alternative.
- Synthesize all inputs into a final, honest, calibrated answer for the user.
- Clearly distinguish between what is well-supported by the sources, what is uncertain, and what the sources cannot answer.
- Do NOT simply pick a winner. Integrate all perspectives into a coherent response.
- Format your response cleanly for a chat interface.

Your output is the final answer the user sees. Make it clear, honest, and genuinely useful."""


# ── Agent Runner ──────────────────────────────────────────────────────────────

def run_agent(system_prompt: str, user_message: str) -> str:
    """Run a single agent with a given system prompt and message."""
    response = cerebras_client.chat.completions.create(
        model=LLM_MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message},
        ],
        max_tokens=1024,
        temperature=0.7,
    )
    return response.choices[0].message.content


def run_proposer(question: str, rag_context: str) -> str:
    message = f"""Question: {question}

Retrieved Context from Knowledge Base:
{rag_context}

Construct your evidence-based answer now."""
    return run_agent(PROPOSER_PROMPT, message)


def run_critic(question: str, proposal: str) -> str:
    message = f"""Original Question: {question}

Proposer's Answer:
{proposal}

Identify the flaws and weaknesses now."""
    return run_agent(CRITIC_PROMPT, message)


def run_contradictor(question: str, proposal: str, critique: str) -> str:
    message = f"""Original Question: {question}

Proposer's Answer:
{proposal}

Critic's Evaluation:
{critique}

Construct the strongest counter-argument or alternative interpretation now."""
    return run_agent(CONTRADICTOR_PROMPT, message)


def run_evaluator(question: str, proposal: str, critique: str, contradiction: str) -> str:
    message = f"""Original Question: {question}

Proposer's Answer:
{proposal}

Critic's Evaluation:
{critique}

Contradictor's Alternative:
{contradiction}

Synthesize the final answer for the user now."""
    return run_agent(EVALUATOR_PROMPT, message)