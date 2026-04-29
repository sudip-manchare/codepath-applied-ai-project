# System Diagram

```mermaid
flowchart LR
    Human[Human student / player] -->|bug report, traceback, failed test| UI[Streamlit game + AI debug panel]
    UI -->|project facts and user report| Retriever[Retriever]
    Retriever -->|grounded prompt| Agent[AI debugging agent]
    Agent -->|glitch report and suggested test| Output[Debugging plan]
    Output --> Tester[Tester / pytest]
    Output --> HumanReview[Human review]
    Tester -->|pass/fail feedback| HumanReview
    HumanReview -->|next bug or revised prompt| UI
```

The human provides the confusing behavior or failed test. The Streamlit app sends it through a small retriever that adds project context, then an AI debugging agent produces a report. The output is checked by both pytest and a human reviewer before the student acts on the fix.
