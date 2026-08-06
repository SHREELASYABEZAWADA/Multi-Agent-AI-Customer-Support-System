"""
CrewAI implementation of the same four support agents, expressed as
role-based agents collaborating on tasks. This complements the LangGraph
graph in app/orchestrator.py: LangGraph is used for the deterministic,
production request path, while this Crew is useful for scenarios where
agents need to reason more freely about task delegation (e.g. a research
spike, or handling ambiguous multi-part tickets).

Run standalone: python -m app.crew
"""
from crewai import Agent, Task, Crew, Process
from langchain_openai import ChatOpenAI

from app.config import settings
from app.integrations.knowledge_base import search_knowledge_base
from app.integrations.accounts_client import get_account_details


def _llm():
    return ChatOpenAI(
        model=settings.LLM_MODEL,
        temperature=settings.LLM_TEMPERATURE,
        api_key=settings.OPENAI_API_KEY,
    )


def build_crew(customer_id: str, message: str) -> Crew:
    llm = _llm()

    account = get_account_details(customer_id)
    snippets, sources = search_knowledge_base(message)

    understanding_agent = Agent(
        role="Query Understanding Specialist",
        goal="Accurately classify customer intent and urgency",
        backstory="An expert triage analyst who has read thousands of support tickets.",
        llm=llm,
        verbose=False,
    )

    retrieval_agent = Agent(
        role="Knowledge Retrieval Specialist",
        goal="Surface the most relevant internal documentation for the query",
        backstory="A librarian-like agent who knows exactly where every policy lives.",
        llm=llm,
        verbose=False,
    )

    ticketing_agent = Agent(
        role="Ticket Generation Specialist",
        goal="Decide if a human-handled ticket is required and set its priority",
        backstory="A dispatcher who balances SLA commitments against team capacity.",
        llm=llm,
        verbose=False,
    )

    response_agent = Agent(
        role="Customer Response Specialist",
        goal="Write clear, empathetic, accurate responses to customers",
        backstory="A senior support agent known for turning frustrated customers into happy ones.",
        llm=llm,
        verbose=False,
    )

    understand_task = Task(
        description=f"Classify this customer message into intent and urgency: '{message}'",
        expected_output="A short classification: intent, urgency, and any key entities.",
        agent=understanding_agent,
    )

    retrieve_task = Task(
        description=(
            f"Given knowledge base snippets: {snippets} (sources: {sources}), "
            f"summarize what's relevant to: '{message}'"
        ),
        expected_output="A concise summary of the applicable policy/knowledge.",
        agent=retrieval_agent,
    )

    ticket_task = Task(
        description=(
            f"Given customer account status '{account.get('status')}' on the "
            f"'{account.get('plan')}' plan, and the classification from the previous task, "
            "decide whether a support ticket should be opened and at what priority."
        ),
        expected_output="A decision: ticket needed (yes/no) and priority if yes.",
        agent=ticketing_agent,
    )

    response_task = Task(
        description=(
            f"Using all prior context, write a 3-5 sentence reply to the customer's message: "
            f"'{message}'"
        ),
        expected_output="A customer-ready support response.",
        agent=response_agent,
    )

    return Crew(
        agents=[understanding_agent, retrieval_agent, ticketing_agent, response_agent],
        tasks=[understand_task, retrieve_task, ticket_task, response_task],
        process=Process.sequential,
        verbose=False,
    )


if __name__ == "__main__":
    crew = build_crew(
        customer_id="CUST-1002",
        message="I was charged twice this month and my dashboard won't load.",
    )
    result = crew.kickoff()
    print(result)
