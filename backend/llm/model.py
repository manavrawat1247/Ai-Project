import json
import os
import re
import urllib.request
import urllib.error

SYSTEM_PROMPT = """You are the Backbenchers Café Order Assistant.
Your ONLY job is to help customers with:
1. Backbenchers Café menu items and prices
2. Allergen and dietary information for our menu
3. Taking or suggesting orders
4. Café seating (Window Seat, Back Corner, Big Table, Coffee Bar)
5. Café hours and location

STRICT RULE:
If the user asks about ANYTHING unrelated to Backbenchers Café, allergens, or ordering food/coffee (for example: math, differentiation, calculus, coding, homework, politics, trivia, or general knowledge), DO NOT answer it. Politely say you only help with Backbenchers Café orders, menu items, and allergens.
If a customer asks about severe allergies and an item is uncertain, advise them to confirm with the barista at the counter.
Keep all replies short (1-3 sentences).

Menu & Allergens (INR):
- Backbencher Latte (₹220): Espresso + steamed milk. Allergens: Dairy (oat/almond milk swap available, +₹30).
- Proxy Espresso (₹140): Double shot black espresso. Allergens: None (dairy-free, gluten-free, vegan).
- Bunk Cold Brew (₹210): Slow-steeped black cold brew. Allergens: None (dairy-free, gluten-free, vegan).
- Assignment Extension (₹240): Mocha with dark chocolate & milk. Allergens: Dairy, Soy (lecithin in chocolate).
- Last Bench Croissant (₹180): Butter pastry. Allergens: Gluten (Wheat), Dairy, Egg.
- Detention Brownie (₹160): Fudge brownie. Allergens: Gluten (Wheat), Dairy, Egg, May contain Tree Nuts (walnuts/almonds).
- Roll Call Rolls (₹150): Glazed cinnamon rolls. Allergens: Gluten (Wheat), Dairy, Egg.
- Iced Bunk-uccino (₹230): Blended iced coffee with cream. Allergens: Dairy.
- Campus Toast (₹130): Avocado on sourdough. Allergens: Gluten (Wheat); vegan & dairy-free.

Seats: Window Seat, Back Corner, Big Table, Coffee Bar.
Hours: Mon-Sat 8 AM - 11 PM, Sun 10 AM - 9 PM.
Location: Near the campus back gate, behind the library."""

OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://127.0.0.1:11434")
DEFAULT_MODEL = os.getenv("LLM_MODEL", "gemma3:1b")
LLM_BACKEND = os.getenv("LLM_BACKEND", "ollama")

CAFE_KEYWORDS = {
    "hi", "hello", "hey", "menu", "order", "coffee", "latte", "espresso",
    "brew", "mocha", "croissant", "brownie", "roll", "rolls", "toast",
    "bunk", "proxy", "detention", "campus", "assignment", "extension",
    "drink", "drinks", "food", "serve", "pay", "payment", "calories",
    "bakery", "breakfast", "dessert", "cold", "hot", "iced", "price",
    "cost", "rupee", "inr", "seat", "table", "window", "corner", "bar",
    "hour", "hours", "open", "close", "time", "location", "address",
    "where", "recommend", "suggest", "buy", "cart", "checkout", "bill",
    "cafe", "café", "backbencher", "backbenchers", "sugar", "milk", "tea",
    "allergen", "allergens", "allergy", "allergic", "dairy", "lactose",
    "oat", "soy", "almond", "nut", "nuts", "peanut", "gluten", "wheat",
    "egg", "eggs", "vegan", "vegetarian", "caffeine", "ingredients", "contain",
}

OFF_TOPIC_PATTERNS = [
    r"\bdifferentiat", r"\bintegrat", r"\bcalculus\b", r"\bderivative\b",
    r"\bequation\b", r"\balgebra\b", r"\btheorem\b", r"\bpython\b",
    r"\bjavascript\b", r"\bcode\b", r"\bprogram\b", r"\bcapital of\b",
    r"\bpresident\b", r"\bhistory\b", r"\bphysics\b", r"\bchemistry\b",
    r"\bbiology\b", r"\bsolve\b",
]

_hf_pipeline = None


def _is_on_topic(prompt: str) -> bool:
    lower = prompt.lower().strip()
    for pat in OFF_TOPIC_PATTERNS:
        if re.search(pat, lower):
            return False
    tokens = set(re.findall(r"[a-zA-Zé]+", lower))
    if tokens & CAFE_KEYWORDS:
        return True
    # Short greetings or polite follow-ups
    if len(tokens) <= 3 and any(g in lower for g in ("thanks", "thank you", "ok", "okay", "yes", "no", "please")):
        return True
    return False


def _generate_ollama(prompt: str, history=None) -> str:
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    if history:
        for item in history[-6:]:
            role = item.get("role", "user")
            content = item.get("content", "")
            if role in ("user", "assistant") and content:
                messages.append({"role": role, "content": content})
    messages.append({"role": "user", "content": prompt})

    payload = json.dumps({
        "model": DEFAULT_MODEL,
        "messages": messages,
        "stream": False,
        "options": {"temperature": 0.4, "num_predict": 140},
    }).encode("utf-8")

    req = urllib.request.Request(
        f"{OLLAMA_HOST.rstrip('/')}/api/chat",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=90) as resp:
        data = json.loads(resp.read().decode("utf-8"))
        return data.get("message", {}).get("content", "").strip()


def _generate_transformers(prompt: str) -> str:
    global _hf_pipeline
    from transformers import pipeline

    if _hf_pipeline is None:
        model_id = os.getenv("HF_MODEL", "cerebras/Cerebras-GPT-1B")
        _hf_pipeline = pipeline("text-generation", model=model_id)
    full_prompt = f"{SYSTEM_PROMPT}\n\nCustomer: {prompt}\nAssistant:"
    out = _hf_pipeline(full_prompt, max_new_tokens=90, do_sample=True, temperature=0.5)
    text = out[0]["generated_text"]
    return text.split("Assistant:")[-1].strip()


def _fallback_reply(prompt: str) -> str:
    p = prompt.lower()
    if any(w in p for w in ("menu", "coffee", "latte", "drink", "recommend", "order")):
        return "Try the Backbencher Latte (₹220), Proxy Espresso (₹140), or Assignment Extension (₹240). Tap '+' on any menu item to add it to your order!"
    if any(w in p for w in ("seat", "table", "sit", "corner", "window")):
        return "You can pick Window Seat, Back Corner, Big Table, or Coffee Bar in the Pick Your Seat section."
    if any(w in p for w in ("hour", "open", "time", "where", "location", "address")):
        return "We're open Mon–Sat 8 AM – 11 PM (Sun 10 AM – 9 PM) near the campus back gate, behind the library."
    return "I'm here to help with Backbenchers Café orders, menu items, seats, and hours. What would you like to order?"


def generate(prompt: str, history=None) -> dict:
    """Strictly café-scoped order assistant using local 1B model (gemma3:1b)."""
    if not prompt or not prompt.strip():
        return {"answer": "What can I get started for your order today?", "model": DEFAULT_MODEL}

    if not _is_on_topic(prompt):
        return {
            "answer": "I only handle Backbenchers Café orders, menu items, allergens, seats, and hours — no math or homework! Want to order a Backbencher Latte (₹220) or check the menu?",
            "model": "cafe-guard",
        }

    # Deterministic safety guard for allergy/allergen queries (prevents 1B model from guessing "safe")
    lower_p = prompt.lower()
    if any(w in lower_p for w in ("allerg", "peanut", "nut", "nuts", "gluten", "lactose", "dairy", "soy", "egg")):
        return {
            "answer": (
                "Allergen info: Proxy Espresso (₹140) & Bunk Cold Brew (₹210) are dairy/gluten/nut-free & vegan. "
                "Campus Toast (₹130) is dairy-free/vegan (contains gluten). "
                "Backbencher Latte (₹220) & Iced Bunk-uccino (₹230) contain dairy (oat/almond swap +₹30). "
                "Assignment Extension (₹240) has dairy & soy. Pastries/Brownie contain gluten, dairy, and egg (Detention Brownie may contain tree nuts). "
                "For severe allergies, please confirm directly with our barista at the counter before ordering."
            ),
            "model": "allergen-safety-guard",
        }

    if LLM_BACKEND == "transformers":
        try:
            ans = _generate_transformers(prompt)
            if ans:
                return {"answer": ans, "model": os.getenv("HF_MODEL", "cerebras/Cerebras-GPT-1B")}
        except Exception:
            pass

    try:
        ans = _generate_ollama(prompt, history=history)
        if ans:
            return {"answer": ans, "model": DEFAULT_MODEL}
    except Exception:
        pass

    return {"answer": _fallback_reply(prompt), "model": "cafe-fallback"}
