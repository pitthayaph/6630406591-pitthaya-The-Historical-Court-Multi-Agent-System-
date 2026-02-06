import os
import logging
import google.cloud.logging

from dotenv import load_dotenv

from google.adk import Agent
from google.adk.agents import SequentialAgent, LoopAgent, ParallelAgent
from google.adk.tools.tool_context import ToolContext
from google.adk.tools.langchain_tool import LangchainTool
from google.adk.tools import exit_loop

from langchain_community.tools import WikipediaQueryRun
from langchain_community.utilities import WikipediaAPIWrapper

# Logging & Environment
cloud_logging_client = google.cloud.logging.Client()
cloud_logging_client.setup_logging()

logging.getLogger("google.adk").setLevel(logging.WARNING)

load_dotenv()
model_name = os.getenv("MODEL")

# Tools
def append_to_state(
    tool_context: ToolContext,
    field: str,
    response: str
) -> dict:
    existing = tool_context.state.get(field, [])
    if response not in existing:
        existing.append(response)
    tool_context.state[field] = existing
    logging.info(f"[STATE] {field}: {response}")
    return {"status": "ok"}


def log_judge_status(
    tool_context: ToolContext,
    status: str,
    pos_count: int,
    neg_count: int
) -> dict:
    entry = {
        "status": status,
        "positive": pos_count,
        "negative": neg_count
    }
    history = tool_context.state.get("judge_log", [])
    history.append(entry)
    tool_context.state["judge_log"] = history

    logging.info(f"[JUDGE] {entry}")
    return {"status": "logged"}


def write_file(
    tool_context: ToolContext,
    directory: str,
    filename: str,
    content: str
) -> dict:
    os.makedirs(directory, exist_ok=True)
    path = os.path.join(directory, filename)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    logging.info(f"[FILE SAVED] {path}")
    return {"status": "saved"}

# Agents

# ---------------- Agent A: Admirer ----------------
admirer = Agent(
    name="admirer",
    model=model_name,
    instruction="""
TOPIC: { TOPIC? }

ROLE:
You extract ONLY positive, verifiable facts from Wikipedia.

RULES:
- Wikipedia facts only
- No opinions, no praise
- Ignore controversies

TASK:
- Find 3–5 factual positive points

ACTION:
- Save EACH point using append_to_state
- field = pos_data
""",
    tools=[
        LangchainTool(tool=WikipediaQueryRun(api_wrapper=WikipediaAPIWrapper())),
        append_to_state
    ]
)

# ---------------- Agent B: Critic ----------------
critic_investigator = Agent(
    name="critic_investigator",
    model=model_name,
    instruction="""
TOPIC: { TOPIC? }

ROLE:
You extract ONLY factual criticisms from Wikipedia.

RULES:
- Wikipedia facts only
- No emotion, no judgment

TASK:
- Find 3–5 documented negative points

ACTION:
- Save EACH point using append_to_state
- field = neg_data
""",
    tools=[
        LangchainTool(tool=WikipediaQueryRun(api_wrapper=WikipediaAPIWrapper())),
        append_to_state
    ]
)

# ---------------- Parallel Investigation ----------------
investigation_team = ParallelAgent(
    name="investigation_team",
    sub_agents=[admirer, critic_investigator]
)

# ---------------- Judge Agent ----------------
judge = Agent(
    name="judge",
    model=model_name,
    instruction="""
ROLE:
You evaluate balance of evidence.

INPUT:
POS_DATA: { pos_data? }
NEG_DATA: { neg_data? }

CRITERIA:
- pos >= 3
- neg >= 3
- |pos - neg| <= 2

PROCESS:
1. Count pos and neg
2. ALWAYS call log_judge_status with:
   - status = "balanced" or "not_balanced"
   - pos_count
   - neg_count

DECISION:
- If balanced → call exit_loop AFTER logging
- If not balanced → DO NOT call exit_loop
""",
    tools=[log_judge_status, exit_loop]
)

# ---------------- Loop ----------------
trial_review_loop = LoopAgent(
    name="trial_review_loop",
    sub_agents=[investigation_team, judge],
    max_iterations=3
)

# ---------------- Verdict Agent ----------------
verdict_agent = Agent(
    name="verdict_agent",
    model=model_name,
    instruction="""
ROLE:
You write a neutral academic report.

SOURCE:
- Use ONLY pos_data and neg_data

STYLE:
- Third-person
- Academic
- Neutral

STRUCTURE:
1. Introduction
2. Positive Aspects & Contributions
3. Controversies & Criticism
4. Final Neutral Verdict

FINAL STEP (CRITICAL):
- Call write_file EXACTLY ONCE
- directory = "court_reports"
- filename = "<TOPIC>.txt" (replace spaces with underscores)
- content = full report text
- DO NOT print
- DO NOT explain
- DO NOT output anything else
""",
    tools=[write_file]
)

# ---------------- Sequential System ----------------
historical_court_system = SequentialAgent(
    name="historical_court_system",
    sub_agents=[
        trial_review_loop,
        verdict_agent
    ]
)

# ---------------- Root Agent ----------------
root_agent = Agent(
    name="inquiry_agent",
    model=model_name,
    instruction="""
ROLE:
You are the clerk of the Historical Court.

TASK:
1. Ask user for a historical topic
2. Save it using append_to_state:
   field = TOPIC
3. Transfer control to historical_court_system
""",
    tools=[append_to_state],
    sub_agents=[historical_court_system]
)
