# Library Assistant Bot (PS15)
A GenAI mini project for searching a sample library catalogue and recommending up to three books using a hosted LLM. No model training is required.

## Run on Windows / VS Code
1. Install Python 3.11 or 3.12 and open this folder in VS Code.
2. Run `setup_windows.bat` (or the commands below).
3. Obtain your own Groq API key from https://console.groq.com/keys . Open `.env` and set `GROQ_API_KEY=...`. Never commit that file. The default `GROQ_MODEL=openai/gpt-oss-120b` is configurable according to the models available to your account (https://console.groq.com/docs/models).
4. Run `run_windows.bat`; open http://127.0.0.1:7860 in your browser.

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
# Edit .env with your own key, then:
.venv\Scripts\python.exe app.py
```
If port 7860 is busy, set `$env:APP_PORT='7861'` and run again. The application will show the URL in the terminal. With no key it runs in explicitly labeled offline mode. If an API call fails, the bot uses a labeled fallback. The offline mode is not GenAI inference. For the final demonstration ensure the response says **Live LLM**.

## What it does
Pandas loads 45 sample catalogue records (real book titles used as examples; shelf and availability are synthetic). Keyword matching ranks title, author, category and description. The top 12 candidate records, current question and prior search context are sent to Groq. The prompt requests up to three IDs and reasons. Python validates returned IDs and displays book metadata directly from the CSV. No book records are fabricated by the application; generated explanations may still be imperfect. Basic pronoun-based follow-ups are supported. This is not connected to a live university library.

## Test cases and screenshots
Run `.venv\Scripts\python.exe -m unittest -v test_app.py`. The eight automated tests cover offline retrieval and mocked API validation. A live API test requires your key. For the final submission, run each of the following inputs in the chat UI, verify the response, capture the screen (Windows + Shift + S) and save it in the `screenshots` folder:
1. Suggest Python books for beginners.
2. Find books written by Eric Matthes.
3. Recommend books about artificial intelligence.
4. Show available machine learning books.
5. Where can I find Effective Java?
Also test `Suggest books about medieval pottery.` and the follow-up `Which of these is best for beginners?` after a Python search. Clear chat between independent tests. Replace the report's result placeholder with real screenshots, and add 1–2 to this README before submission.

## Files
`app.py` Gradio UI; `book_search.py` keyword retrieval; `chatbot.py` Groq call and ID validation; `prompts.py` system prompt; `library_catalogue.csv` sample dataset; `test_app.py` automated tests.
