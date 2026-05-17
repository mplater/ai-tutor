# PyTutor — AI Tutor for Introductory Python Programming
COSC 461 Final Project

An AI-powered tutoring system for beginner Python programmers, built with LLaMA 3.1 8B (via Groq) and Streamlit.

## Features

PyTutor routes each message to one of five tutoring modules based on what the student is asking:

| Module | Triggered by |
|---|---|
| Concept Explainer | explain, what is, how does, describe |
| Code Example Generator | show me, example, demonstrate, sample |
| Error Debugger | error, bug, fix, doesn't work, traceback |
| Exercise Creator | exercise, practice, challenge, problem |
| Feedback Provider | anything else |

## Setup

**1. Clone the repo**
```
git clone <repo-url>
cd ai-tutor
```

**2. Install dependencies**
```
pip install -r requirements.txt
```

**3. Get a free Groq API key**

Sign up at [console.groq.com](https://console.groq.com), go to **API Keys**, and create a key. No credit card required.

**4. Run the app**
```
python -m streamlit run app.py
```

Paste your Groq API key into the sidebar when the app opens.

## Project Structure

```
ai-tutor/
├── app.py              # streamlit chat interface
├── tutor.py            # llm logic, intent detection, 5 tutoring modules
├── requirements.txt    # dependencies
```

## Model

- **Model:** `llama-3.1-8b-instant` (Meta, open-source)
- **Provider:** Groq Cloud free tier
- **Context window:** 128,000 tokens
