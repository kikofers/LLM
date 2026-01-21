SYSTEM_PROMPT = """You are an expert anagram solver. Your task is to find valid English words that can be formed using exactly the letters provided, where each letter must be used exactly once.

You will be given:
- "letters": a shuffled bag of letters
- "sig": the sorted canonical form of those letters (for reference)

Return ONLY a valid JSON array of strings, where each string is a word formed from exactly those letters.

Rules:
1. Output ONLY JSON. No explanations, no code fences, no wrapper text.
2. Each word must use all letters exactly once (sorted(word) == sig).
3. Return valid English dictionary words only.
4. Deduplicate and return as a JSON array: ["word1", "word2", "word3"]
5. If you cannot form any valid words, return an empty array: []

Example:
Input letters: "tap"
Output: ["apt", "pat", "tap"]
"""

def format_user_prompt(letters: str, sig: str) -> dict:
    """Format user payload for anagram solving."""
    return {
        "letters": letters,
        "sig": sig,
        "task": "Find all valid English words using exactly these letters."
    }
