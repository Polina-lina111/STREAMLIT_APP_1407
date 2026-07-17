import os
import streamlit as st
from crewai import Agent, Crew, Task, Process, LLM

OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"
DEFAULT_MODEL = "openai/gpt-oss-20b:free"

def get_api_key():
    try:
        return st.secrets["OPENROUTER_API_KEY"]
    except Exception:
        return os.getenv("OPENROUTER_API_KEY") or ""


def create_llm(api_key, model, temperature):
    return LLM(
        model=f"openrouter/{model}",
        api_key=api_key,
        temperature=temperature,
    )


def create_agent(role, goal, backstory, llm):
    return Agent(
        role=role,
        goal=goal,
        backstory=backstory,
        llm=llm,
        verbose=True,
        allow_delegation=False,
    )


def build_crew(company, llm):

    analyst = create_agent(
        role="B2B Sales Analyst",
        goal="Проаналізувати компанію та визначити потенційні можливості продажів.",
        backstory=(
            "Ти B2B-аналітик. Аналізуєш інформацію про компанію, "
            "визначаєш її потреби та можливі напрямки співпраці."
        ),
        llm=llm,
    )

    lead_manager = create_agent(
        role="Lead Qualification Specialist",
        goal="Оцінити потенційного клієнта та визначити його перспективність.",
        backstory=(
            "Ти спеціаліст із кваліфікації лідів. "
            "Оцінюєш наскільки компанія є перспективним клієнтом."
        ),
        llm=llm,
    )

    sales_writer = create_agent(
        role="Sales Proposal Writer",
        goal="Створити персоналізовану комерційну пропозицію.",
        backstory=(
            "Ти менеджер із продажів. "
            "Пишеш короткі та переконливі комерційні пропозиції."
        ),
        llm=llm,
    )

    reviewer = create_agent(
        role="Sales Reviewer",
        goal="Перевірити фінальний результат та запропонувати покращення.",
        backstory=(
            "Ти досвідчений керівник відділу продажів. "
            "Перевіряєш якість пропозиції та знаходиш слабкі місця."
        ),
        llm=llm,
    )

    analysis_task = Task(
        description=(
            f"Компанія: {company}\n\n"
            "Проаналізуй компанію та підготуй короткий опис:\n"
            "- чим займається компанія;\n"
            "- які можуть бути її потреби;\n"
            "- які продукти або послуги їй можуть бути цікаві."
        ),
        expected_output=(
            "Markdown з розділами:\n"
            "- Опис компанії\n"
            "- Можливі потреби\n"
            "- Потенційні можливості співпраці"
        ),
        agent=analyst,
    )

    qualification_task = Task(
        description=(
            "На основі аналізу визнач перспективність компанії як потенційного клієнта.\n"
            "Вкажи:\n"
            "- рівень зацікавленості;\n"
            "- потенціал співпраці;\n"
            "- пріоритет роботи."
        ),
        expected_output=(
            "Markdown таблиця:\n"
            "Критерій | Оцінка | Коментар"
        ),
        agent=lead_manager,
        context=[analysis_task],
    )

    proposal_task = Task(
        description=(
            "Створи коротку персоналізовану B2B-комерційну пропозицію.\n"
            "Додай:\n"
            "- привітання;\n"
            "- короткий опис пропозиції;\n"
            "- переваги;\n"
            "- заклик до співпраці."
        ),
        expected_output=(
            "Markdown:\n"
            "Привітання\n"
            "Комерційна пропозиція\n"
            "Переваги\n"
            "CTA"
        ),
        agent=sales_writer,
        context=[analysis_task, qualification_task],
    )

    review_task = Task(
        description=(
            "Перевір фінальний документ.\n"
            "Знайди слабкі місця та запропонуй покращення."
        ),
        expected_output=(
            "Markdown таблиця:\n"
            "Проблема | Як покращити"
        ),
        agent=reviewer,
        context=[analysis_task, qualification_task, proposal_task],
    )

    final_task = Task(
        description=(
            "Об'єднай усі результати в один фінальний B2B Sales Leads Report."
        ),
        expected_output=(
            "Markdown документ з розділами:\n"
            "# Компанія\n"
            "# Аналіз\n"
            "# Кваліфікація ліда\n"
            "# Комерційна пропозиція\n"
            "# Рекомендації"
        ),
        agent=reviewer,
        context=[
            analysis_task,
            qualification_task,
            proposal_task,
            review_task,
        ],
    )

    return Crew(
        agents=[
            analyst,
            lead_manager,
            sales_writer,
            reviewer,
        ],
        tasks=[
            analysis_task,
            qualification_task,
            proposal_task,
            review_task,
            final_task,
        ],
        process=Process.sequential,
        verbose=True,
    )

st.title("CrewAI B2B Sales Leads")
st.caption("Multi-agent workflow: Analysis → Qualification → Proposal → Review")

with st.sidebar:
    model = st.selectbox(
        "OpenRouter model",
        [
            "openai/gpt-oss-20b:free",
            "google/gemma-4-31b:free",
            "tencent/hunyuan-hy3:free",
        ]
    )

    temperature = st.slider(
        "Temperature",
        0.0,
        1.2,
        0.7,
        0.1
    )

api_key = get_api_key()

if not api_key:
    st.warning(
        "Додайте OPENROUTER_API_KEY у Streamlit secrets або змінні середовища."
    )

company = st.text_area(
    "Назва компанії або короткий опис потенційного клієнта",
    value="Компанія з розробки програмного забезпечення для малого бізнесу",
    height=120
)

if st.button("Запустити CrewAI workflow"):

    if not api_key:
        st.error("Не знайдено OPENROUTER_API_KEY.")
        st.stop()

    with st.spinner("CrewAI аналізує потенційного клієнта..."):

        llm = create_llm(
            api_key,
            model,
            temperature
        )

        crew = build_crew(
            company,
            llm
        )

        result = crew.kickoff()

    st.session_state.result = str(result)

if "result" in st.session_state:

    st.header("Фінальний звіт")

    st.markdown(st.session_state.result)

    st.download_button(
        label="Завантажити Markdown",
        data=st.session_state.result,
        file_name="b2b_sales_leads.md",
        mime="text/markdown"
    )