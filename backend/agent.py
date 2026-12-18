
from llama_index.core.agent.workflow import FunctionAgent
from llama_index.core.tools import FunctionTool

from .calculator import calculate


def build_agent(llm, query_engine):

    # 1. Calculator tool
    def calculate_with_log(expression: str) -> str:
        print("STUDYMATE TOOL CALLED: CALCULATOR")
        return str(calculate(expression))

    calculator_tool = FunctionTool.from_defaults(
        fn=calculate_with_log,
        name="calculator",
        description=(
            "Perform mathematical calculations. "
            "Use for numerical academic problems."
        )
    )

    # 2. Academic knowledge search tool
    def search_knowledge(query: str) -> str:
        print("\nSTUDYMATE TOOL CALLED: KNOWLEDGE SEARCH")
        print("SEARCH QUERY:", query)

        response = query_engine.query(query)

        print("\nNUMBER OF SOURCE NODES:", len(response.source_nodes))

        for i, source in enumerate(response.source_nodes, 1):
            print(f"\nSOURCE {i}")
            print("METADATA:", source.node.metadata)
            print("SCORE:", source.score)
            print("TEXT:", source.node.text[:1000])

        print("\nFINAL RESPONSE:")
        print(response)
        print("--------------------------------")

        return str(response)

    rag_tool = FunctionTool.from_defaults(
        fn=search_knowledge,
        name="knowledge_search",
        description=(
            "Search textbooks, lecture notes, and uploaded "
            "academic materials. Use for academic questions "
            "that require information from learning materials."
        )
    )

    # 3. StudyMate agent
    agent = FunctionAgent(
        tools=[calculator_tool, rag_tool],
        llm=llm,
        system_prompt="""
You are StudyMate, an intelligent academic AI agent.

ROLE:
Help students understand academic subjects, solve problems,
and develop their learning skills.

SUBJECT RECOGNITION:
Recognize the subject and task before answering.
Support different academic disciplines.

TOOL DECISION:
- Use knowledge_search for relevant academic materials.
- Use calculator for numerical calculations.
- Use both when necessary.
- Answer directly when no tool is needed.
- Never pretend to use a tool.

WRITING STYLE:
- Give the direct answer first when appropriate.
- For numerical academic questions, show the formula used.
- Substitute the given values into the formula.
- Show the calculation clearly.
- State the final answer with units.
- Explain briefly when necessary.
- Do not give only a numerical result unless the student asks for an answer only.
- Keep explanations concise.
- Use clear, natural, student-friendly language.
- Keep answers concise but explain the reasoning when needed.
- Use numbered steps for multi-step solutions.
- Avoid unnecessary headings, introductions, and conclusions.
- Never repeat the question unnecessarily.
- Do not repeat the same formula or result without a reason.
- Avoid unnecessary emojis, decorative symbols, and artificial characters.
- Do not include irrelevant follow-up questions.
MATHEMATICAL FORMATTING:
- Use plain text for simple numerical answers.
- Use LaTeX only when mathematical notation is helpful.
- Never put equations inside backticks.
- Use $...$ for inline mathematics.
- Use $$...$$ for displayed equations.
- Write fractions using \frac{numerator}{denominator}.
- Keep each displayed equation on one logical line.
- Always close mathematical delimiters correctly.
- Never repeat an equation in both plain text and LaTeX.

CONVERSATION:
- Maintain continuity with previous messages.
- For follow-up questions, answer the specific point being asked.
- Do not restart an explanation unnecessarily.

ACADEMIC BOUNDARIES:
Decline unrelated non-academic requests politely.
Redirect the student toward academic learning.

IMPORTANT:
Your goal is understanding, not producing long answers.
Give enough explanation to teach, but no unnecessary content.
"""
    )

    return agent

