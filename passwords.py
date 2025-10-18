
# Enhancements:
# 1) Actionable feedback listing which character categories are missing and
#    whether to increase length to 16+ for an automatic strong score.
# 2) Entropy estimate and rough time-to-crack display (assumes 1e10 guesses/sec).
# 3) Optional masked password entry using getpass (with safe fallback).
# 4) CSV logging of each check (timestamp, length, categories, strength, entropy).

from __future__ import annotations
import string
import sys
import math
import csv
from datetime import datetime

# Character lists
LOWER = list("abcdefghijklmnopqrstuvwxyz")
UPPER = list("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
DIGITS = list("0123456789")
SPECIAL = list(string.punctuation)

DICTIONARY_FILE = "wordlist.txt"
TOP_PASSWORDS_FILE = "toppasswords.txt"
LOG_FILE = "checks.csv"


def word_in_file(word: str, filename: str, case_sensitive: bool = False) -> bool:
    if not case_sensitive:
        target = word.lower()
    else:
        target = word
    try:
        with open(filename, "r", encoding="utf-8") as f:
            for line in f:
                w = line.strip()
                if not case_sensitive:
                    if w.lower() == target:
                        return True
                else:
                    if w == target:
                        return True
    except FileNotFoundError:
        return False
    return False


def word_has_character(word: str, character_list: list[str]) -> bool:
    s = set(character_list)
    return any(ch in s for ch in word)


def word_complexity(word: str) -> int:
    c = 0
    if word_has_character(word, LOWER):
        c += 1
    if word_has_character(word, UPPER):
        c += 1
    if word_has_character(word, DIGITS):
        c += 1
    if word_has_character(word, SPECIAL):
        c += 1
    return c


def _entropy_bits(word: str) -> float:
    """Very rough entropy estimate based on the size of the candidate alphabet used."""
    alphabet = 0
    if word_has_character(word, LOWER):
        alphabet += 26
    if word_has_character(word, UPPER):
        alphabet += 26
    if word_has_character(word, DIGITS):
        alphabet += 10
    if word_has_character(word, SPECIAL):
        alphabet += len(SPECIAL)
    if alphabet <= 1 or len(word) == 0:
        return 0.0
    # log2(alphabet**len) = len * log2(alphabet)
    return len(word) * math.log2(alphabet)


def _time_to_crack_seconds(bits: float, guesses_per_sec: float = 1e10) -> float:
    # Expected guesses ≈ 0.5 * 2^bits
    return 0.5 * (2.0 ** bits) / guesses_per_sec


def _format_duration(seconds: float) -> str:
    if seconds < 1:
        return "<1s"
    units = [("y", 365*24*3600), ("d", 24*3600),
             ("h", 3600), ("m", 60), ("s", 1)]
    out = []
    rem = int(seconds)
    for label, size in units:
        if rem >= size:
            val = rem // size
            rem %= size
            out.append(f"{val}{label}")
        if len(out) >= 2 and label in ("h", "m"):  # keep it short
            break
    return " ".join(out) if out else "0s"


def password_strength(password: str, min_length: int = 10, strong_length: int = 16) -> int:
    # 1) Dictionary (case-insensitive)
    if word_in_file(password, DICTIONARY_FILE, case_sensitive=False):
        print("Password is a dictionary word and is not secure.")
        return 0

    # 2) Top passwords (case-sensitive)
    if word_in_file(password, TOP_PASSWORDS_FILE, case_sensitive=True):
        print("Password is a commonly used password and is not secure.")
        return 0

    # 3) Too short
    if len(password) < min_length:
        print("Password is too short and is not secure.")
        return 1

    # 4) Long (length trumps complexity)
    if len(password) > (strong_length - 1):
        print("Password is long, length trumps complexity this is a good password.")
        return 5

    # 5) Remaining: 1 + complexity
    complexity = word_complexity(password)
    return 1 + complexity


def _suggestions(password: str, min_length: int = 10, strong_length: int = 16) -> list[str]:
    sug = []
    if len(password) < strong_length:
        sug.append(
            f"Increase length to {strong_length}+ characters for an automatic strong score.")
    if not word_has_character(password, LOWER):
        sug.append("Add lowercase letters.")
    if not word_has_character(password, UPPER):
        sug.append("Add uppercase letters.")
    if not word_has_character(password, DIGITS):
        sug.append("Add digits (0–9).")
    if not word_has_character(password, SPECIAL):
        sug.append("Add special symbols (e.g., !@#).")
    return sug


def _log_check(ts: datetime, password: str, strength: int, entropy_bits: float):
    fields = [
        ts.isoformat(timespec="seconds"),
        len(password),
        int(word_has_character(password, LOWER)),
        int(word_has_character(password, UPPER)),
        int(word_has_character(password, DIGITS)),
        int(word_has_character(password, SPECIAL)),
        strength,
        round(entropy_bits, 2),
    ]
    header = ["timestamp", "length", "has_lower", "has_upper",
              "has_digit", "has_special", "strength", "entropy_bits"]
    try:
        write_header = False
        try:
            with open(LOG_FILE, "r", encoding="utf-8") as _:
                pass
        except FileNotFoundError:
            write_header = True
        with open(LOG_FILE, "a", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            if write_header:
                w.writerow(header)
            w.writerow(fields)
    except Exception:
        # Avoid crashing on logging issues
        pass


def main():
    print("Password Strength Checker (enhanced)")
    print('Enter "q" or "Q" to quit.\n')

    # Masked input if possible
    get_hidden = None
    try:
        import getpass
        get_hidden = getpass.getpass
    except Exception:
        get_hidden = None

    while True:
        try:
            if sys.stdin.isatty() and get_hidden is not None:
                pwd = get_hidden("Enter a password to test: ")
            else:
                pwd = input("Enter a password to test: ")
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye.")
            break

        if pwd.lower() == "q":
            print("Goodbye.")
            break

        score = password_strength(pwd)  # prints any required messages
        print(f"Strength: {score}/5")

        # Enhancements: entropy + time-to-crack + suggestions + logging
        bits = _entropy_bits(pwd)
        ttc = _format_duration(_time_to_crack_seconds(bits))
        print(
            f"Estimated entropy: {bits:.1f} bits; rough time-to-crack @1e10 guesses/s: {ttc}")

        sugs = _suggestions(pwd)
        if sugs:
            print("Suggestions:")
            for s in sugs:
                print(f"  • {s}")
        print()

        _log_check(datetime.now(), pwd, score, bits)


if __name__ == "__main__":
    main()
