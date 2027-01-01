# Study Plan and Quiz

The **Study Plan & Quiz** tab in Streamlit submits a topic to the FastAPI
`POST /studyplan` endpoint. FastAPI calls the sequential CrewAI team and shows
the returned plan, quiz, and expandable research notes.

## Generate from the UI

1. Start the API and Streamlit as described in [[Quickstart]].
2. Select the **Study Plan & Quiz** tab.
3. Enter a topic covered by the course notes, such as `Factory Method`.
4. Select a model provider in the sidebar.
5. Select **Generate study material** and wait for the workflow to finish.

Local model runs can take several minutes. The UI request timeout is ten
minutes. The first request may be slower while local models are loaded.

## Crew workflow

The crew runs three tasks in sequence:

1. **Researcher:** searches the indexed course notes and summarizes relevant
   facts with exact source labels, filenames, and pages.
2. **Teacher:** uses the research to create an overview and an ordered study
   plan with four to six subtopics.
3. **Quiz maker:** creates ten distinct multiple-choice questions with four
   options each and one correct answer per question.

The quiz answer key explains each correct answer and cites the research
sources. A validator rejects quiz output unless it has questions numbered 1
through 10, four A-D options per question, all ten answer-key entries, and a
source citation in every answer-key entry.

The prompts instruct agents to use only information retrieved from the course
notes. If the notes do not cover the topic, the system should say so rather
than inventing course-backed information. Generated content should still be
checked against the cited PDF pages.

## Generated files

The backend writes the latest successful results to:

- `outputs/study_plan.md`
- `outputs/quiz.md`

These are generated local outputs, not course source documents.

## Troubleshooting generation

- Confirm the API is running at `http://localhost:8000`.
- Confirm the selected model/provider works through `/ask` first.
- For Ollama, ensure the server is running and the model configured in `.env`
  is installed.
- Check the API terminal for CrewAI errors or provider timeouts.
- Try a specific topic covered in the indexed notes rather than a broad topic.
- Hosted providers may have quota, rate limits, or account costs.

See [[Configuration]] and [[Troubleshooting]].
