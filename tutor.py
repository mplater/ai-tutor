from groq import Groq

# step 2 — choose an LLM: using llama 3.1 8b via groq free tier
MODEL = 'llama-3.1-8b-instant'

# step 4 — structured response design: base persona and response format for all modules
BASE_SYSTEM_PROMPT = """You are PyTutor, a friendly and encouraging AI tutor for beginner Python programmers.
Help students learn Python through clear explanations, annotated code examples, practice exercises, and constructive feedback.

When responding, use this structure where applicable:
**Concept Explanation:** Brief, simple explanation in beginner-friendly language
**Code Example:** Well-commented Python code showing the concept
**Practice Exercise:** A short exercise for the student to try

Always be encouraging and patient. Use simple language and avoid jargon."""

# step 4 — core tutoring modules: one instruction per module injected at runtime
MODULE_INSTRUCTIONS = {
    'explain':  "The student wants a concept explained. Give a clear, simple explanation followed by a code example and a practice exercise.",
    'example':  "The student wants to see a code example. Show a well-annotated, beginner-friendly Python example and walk through each part.",
    'debug':    "The student has code with an error. Identify the bug, explain why it happens, show the corrected version, and explain the fix.",
    'exercise': "The student wants a coding exercise. Create a short, clear challenge appropriate for a beginner, with hints if helpful.",
    'feedback': "The student is sharing code or asking for general help. Give constructive, encouraging feedback and suggest specific improvements.",
}

# human-readable labels shown in the ui
INTENT_LABELS = {
    'explain':  'Concept Explainer',
    'example':  'Code Example Generator',
    'debug':    'Error Debugger',
    'exercise': 'Exercise Creator',
    'feedback': 'Feedback Provider',
}


# step 4 — handling different input types: route user input to the right module by keyword
def detect_intent(user_input: str) -> str:
    text = user_input.lower()
    if any(kw in text for kw in ['error', 'traceback', 'bug', "doesn't work", "not working", 'fix my', 'wrong', 'syntax error', 'exception']):
        return 'debug'
    if any(kw in text for kw in ['exercise', 'practice', 'problem', 'challenge', 'quiz', 'give me a']):
        return 'exercise'
    if any(kw in text for kw in ['explain', 'what is', 'what are', 'how does', 'how do', 'tell me about', 'describe', 'definition']):
        return 'explain'
    if any(kw in text for kw in ['example', 'show me', 'show an', 'demonstrate', 'sample']):
        return 'example'
    return 'feedback'


# step 3 — prototype interaction: wraps the groq client with history and token tracking
class PythonTutor:
    def __init__(self, api_key: str):
        self.client = Groq(api_key=api_key)
        self.history: list[dict] = []  # full message history passed with every request
        self.total_input_tokens  = 0
        self.total_output_tokens = 0

    def send_message(self, user_input: str) -> dict:
        intent = detect_intent(user_input)
        # prepend module instruction so the model knows which tutoring mode to use
        augmented = (
            f"[Tutoring mode: {INTENT_LABELS[intent]}]\n"
            f"Instruction: {MODULE_INSTRUCTIONS[intent]}\n\n"
            f"Student: {user_input}"
        )

        self.history.append({"role": "user", "content": augmented})

        response = self.client.chat.completions.create(
            model=MODEL,
            # system prompt prepended each time; history carries the conversation context
            messages=[{"role": "system", "content": BASE_SYSTEM_PROMPT}] + self.history,
        )

        reply = response.choices[0].message.content
        self.history.append({"role": "assistant", "content": reply})

        # technical requirement — tokenization: track usage returned by the api
        input_tokens  = response.usage.prompt_tokens
        output_tokens = response.usage.completion_tokens
        self.total_input_tokens  += input_tokens
        self.total_output_tokens += output_tokens

        return {
            'text':                reply,
            'intent':              intent,
            'module':              INTENT_LABELS[intent],
            'input_tokens':        input_tokens,
            'output_tokens':       output_tokens,
            'total_input_tokens':  self.total_input_tokens,
            'total_output_tokens': self.total_output_tokens,
        }

    def reset(self):
        self.history = []
        self.total_input_tokens  = 0
        self.total_output_tokens = 0
