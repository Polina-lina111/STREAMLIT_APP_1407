# CrewAI B2B Sales Leads

## Опис

Multi-agent застосунок на CrewAI та Streamlit для аналізу потенційних B2B-клієнтів.

Workflow:

Analysis → Qualification → Proposal → Review

## Запуск

```bash
pip install -r requirements.txt

streamlit run app.py
```

Для роботи потрібно додати:

```
OPENROUTER_API_KEY
```

у Streamlit Secrets або змінні середовища.

## Результат

Застосунок:

- аналізує компанію;
- оцінює перспективність ліда;
- створює комерційну пропозицію;
- перевіряє результат;
- дозволяє завантажити готовий Markdown-звіт.