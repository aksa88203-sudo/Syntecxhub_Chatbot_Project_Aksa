"""
Simple Rule-Based Chatbot
Syntecxhub Internship - Project 1
Author: Intern
Description: A conversational bot using pattern matching with intent detection,
             a domain knowledge base, and conversation history logging.
"""

import re
import json
import datetime
import random
from pathlib import Path


# ─────────────────────────────────────────────
#  KNOWLEDGE BASE
# ─────────────────────────────────────────────
KNOWLEDGE_BASE = {
    "what is machine learning": "Machine Learning is a subset of AI where systems learn from data to improve performance without being explicitly programmed.",
    "what is python": "Python is a high-level, interpreted programming language known for its simplicity, readability, and large ecosystem of libraries.",
    "what is artificial intelligence": "Artificial Intelligence (AI) is the simulation of human intelligence by machines, enabling them to perform tasks like reasoning, learning, and problem-solving.",
    "what is deep learning": "Deep Learning is a subset of Machine Learning that uses neural networks with many layers to model complex patterns in data.",
    "what is nlp": "Natural Language Processing (NLP) is a branch of AI that helps computers understand, interpret, and generate human language.",
    "what is data science": "Data Science is an interdisciplinary field that uses statistics, programming, and domain knowledge to extract insights from data.",
    "what is a neural network": "A Neural Network is a series of algorithms that attempts to recognize relationships in data, inspired by how the human brain works.",
    "what is syntecxhub": "Syntecxhub is a technology company offering internship programs to help students gain hands-on experience in AI, ML, and software development.",
}

# ─────────────────────────────────────────────
#  INTENT PATTERNS & RESPONSES
# ─────────────────────────────────────────────
INTENTS = [
    {
        "tag": "greeting",
        "patterns": [r"\bhello\b", r"\bhi\b", r"\bhey\b", r"\bgreetings\b", r"\bgood (morning|afternoon|evening)\b"],
        "responses": [
            "Hello! How can I help you today? 😊",
            "Hi there! What can I do for you?",
            "Hey! Great to see you. Ask me anything!",
            "Greetings! How may I assist you?",
        ],
    },
    {
        "tag": "farewell",
        "patterns": [r"\bbye\b", r"\bgoodbye\b", r"\bsee you\b", r"\btake care\b", r"\bsee ya\b", r"\bfarewell\b"],
        "responses": [
            "Goodbye! Have a great day! 👋",
            "See you later! Take care!",
            "Bye! It was nice chatting with you!",
            "Farewell! Come back anytime you need help!",
        ],
    },
    {
        "tag": "thanks",
        "patterns": [r"\bthank(s| you)\b", r"\bthanks a lot\b", r"\bmuch appreciated\b", r"\bcheers\b"],
        "responses": [
            "You're welcome! 😊",
            "Happy to help!",
            "Anytime! That's what I'm here for.",
            "Glad I could assist!",
        ],
    },
    {
        "tag": "help",
        "patterns": [r"\bhelp\b", r"\bwhat can you do\b", r"\bwhat do you know\b", r"\byour capabilities\b", r"\bcommands\b"],
        "responses": [
            (
                "I can help you with:\n"
                "  • Greetings & small talk\n"
                "  • Answering domain questions (AI, ML, Python, etc.)\n"
                "  • General knowledge queries\n"
                "  • Type 'history' to see conversation log\n"
                "  • Type 'quit' or 'bye' to exit\n\n"
                "Just ask me anything!"
            )
        ],
    },
    {
        "tag": "small_talk_how",
        "patterns": [r"\bhow are you\b", r"\bhow('s| is) it going\b", r"\bwhat('s| is) up\b", r"\bhow do you do\b"],
        "responses": [
            "I'm doing great, thanks for asking! How about you?",
            "All good on my end! Ready to help you out 🤖",
            "Running at full capacity! What can I do for you?",
        ],
    },
    {
        "tag": "name",
        "patterns": [r"\bwhat('s| is) your name\b", r"\bwho are you\b", r"\bintroduce yourself\b"],
        "responses": [
            "I'm RuBot — a simple rule-based chatbot built for the Syntecxhub internship! 🤖",
            "My name is RuBot! I was created as part of the Syntecxhub AI internship project.",
        ],
    },
    {
        "tag": "joke",
        "patterns": [r"\btell me a joke\b", r"\bsay something funny\b", r"\bmake me laugh\b", r"\bjoke\b"],
        "responses": [
            "Why do programmers prefer dark mode? Because light attracts bugs! 🐛",
            "I told my computer I needed a break. Now it won't stop sending me Kit-Kat ads. 😂",
            "Why was the JavaScript developer sad? Because he didn't Node how to Express himself!",
            "A SQL query walks into a bar, walks up to two tables and asks... 'Can I JOIN you?' 😄",
        ],
    },
    {
        "tag": "time",
        "patterns": [r"\bwhat time is it\b", r"\bcurrent time\b", r"\bwhat('s| is) the time\b"],
        "responses": ["__TIME__"],
    },
    {
        "tag": "date",
        "patterns": [r"\bwhat('s| is) today('s| is)? date\b", r"\bwhat day is it\b", r"\bcurrent date\b", r"\btoday\b"],
        "responses": ["__DATE__"],
    },
    {
        "tag": "weather",
        "patterns": [r"\bweather\b", r"\btemperature\b", r"\bforecast\b"],
        "responses": [
            "I don't have access to live weather data, but you can check weather.com or Google Weather for accurate forecasts! 🌤️"
        ],
    },
    {
        "tag": "age",
        "patterns": [r"\bhow old are you\b", r"\bwhat('s| is) your age\b"],
        "responses": [
            "I was just created recently — so I'm pretty young! Age is just a number for bots anyway 😄",
        ],
    },
]


# ─────────────────────────────────────────────
#  CHATBOT CLASS
# ─────────────────────────────────────────────
class RuleBasedChatbot:
    def __init__(self, name="RuBot", log_file="conversation_history.json"):
        self.name = name
        self.log_file = log_file
        self.history = []
        self._load_history()

    # ── History ──────────────────────────────
    def _load_history(self):
        if Path(self.log_file).exists():
            with open(self.log_file, "r") as f:
                self.history = json.load(f)

    def _save_history(self):
        with open(self.log_file, "w") as f:
            json.dump(self.history, f, indent=2)

    def _log(self, role, text):
        entry = {
            "timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "role": role,
            "message": text,
        }
        self.history.append(entry)
        self._save_history()

    # ── Matching ─────────────────────────────
    def _match_knowledge_base(self, text):
        text_lower = text.lower().strip()
        for key, answer in KNOWLEDGE_BASE.items():
            if key in text_lower:
                return answer
        # Fuzzy: check if most words of key appear in text
        for key, answer in KNOWLEDGE_BASE.items():
            key_words = set(key.split())
            text_words = set(text_lower.split())
            if len(key_words & text_words) >= max(1, len(key_words) - 1):
                return answer
        return None

    def _match_intent(self, text):
        text_lower = text.lower().strip()
        for intent in INTENTS:
            for pattern in intent["patterns"]:
                if re.search(pattern, text_lower):
                    response = random.choice(intent["responses"])
                    # Dynamic responses
                    if response == "__TIME__":
                        response = f"The current time is {datetime.datetime.now().strftime('%I:%M %p')} ⏰"
                    elif response == "__DATE__":
                        response = f"Today is {datetime.datetime.now().strftime('%A, %B %d, %Y')} 📅"
                    return response
        return None

    # ── Main respond method ───────────────────
    def respond(self, user_input):
        user_input = user_input.strip()
        if not user_input:
            return "Please say something! I'm all ears 👂"

        self._log("user", user_input)

        # 1. Knowledge base check
        kb_response = self._match_knowledge_base(user_input)
        if kb_response:
            self._log("bot", kb_response)
            return kb_response

        # 2. Intent matching
        intent_response = self._match_intent(user_input)
        if intent_response:
            self._log("bot", intent_response)
            return intent_response

        # 3. Fallback
        fallback = random.choice([
            "Hmm, I'm not sure about that. Could you rephrase?",
            "I don't have an answer for that yet. Try asking about AI, ML, or Python!",
            "That's a tricky one! I'm still learning. Type 'help' to see what I can do.",
            "I didn't quite catch that. Can you ask differently?",
        ])
        self._log("bot", fallback)
        return fallback

    def show_history(self):
        if not self.history:
            print("No conversation history yet.")
            return
        print("\n" + "═" * 55)
        print("  CONVERSATION HISTORY")
        print("═" * 55)
        for entry in self.history[-20:]:  # last 20 entries
            role_label = "You " if entry["role"] == "user" else f"{self.name}"
            print(f"[{entry['timestamp']}] {role_label}: {entry['message']}")
        print("═" * 55 + "\n")


# ─────────────────────────────────────────────
#  MAIN CLI LOOP
# ─────────────────────────────────────────────
def main():
    bot = RuleBasedChatbot()
    print("=" * 55)
    print(f"  Welcome to {bot.name} — Rule-Based Chatbot")
    print("  Syntecxhub Internship | Project 1")
    print("=" * 55)
    print("  Type 'help' for available commands.")
    print("  Type 'history' to view conversation log.")
    print("  Type 'quit' or 'bye' to exit.\n")

    while True:
        try:
            user_input = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print(f"\n{bot.name}: Goodbye! 👋")
            break

        if not user_input:
            continue

        if user_input.lower() in ("quit", "exit"):
            print(f"{bot.name}: Goodbye! Have a great day! 👋")
            break

        if user_input.lower() == "history":
            bot.show_history()
            continue

        response = bot.respond(user_input)
        print(f"{bot.name}: {response}\n")


if __name__ == "__main__":
    main()
