"""
Vault Check — Password Strength Checker
-----------------------------------------------
Project 1: a small program that inspects a password and reports whether
it is WEAK, MEDIUM, STRONG, or VERY STRONG, along with clear feedback
on exactly what to fix.

Key skills demonstrated:
  - String handling (iterating characters, character-class checks)
  - Condition checks (length, uppercase, lowercase, digits, symbols)
  - Security basics (common-password list, crack-time estimate)

Run it with:
    python password_checker.py
"""

import math
import string

# A short list of extremely common / breached passwords.
# In the real world this list would be much longer (or loaded from a file),
# but a small set is enough to demonstrate the idea.
COMMON_PASSWORDS = {
    "123456", "password", "123456789", "12345678", "12345", "qwerty",
    "abc123", "111111", "123123", "admin", "letmein", "welcome",
    "monkey", "football", "iloveyou", "000000", "password1",
    "1234567", "dragon", "master", "login",
}

SYMBOLS = string.punctuation  # !"#$%&'()*+,-./:;<=>?@[\]^_`{|}~


def check_length(password: str) -> bool:
    """A password should be at least 8 characters long."""
    return len(password) >= 8


def check_uppercase(password: str) -> bool:
    """Password must contain at least one uppercase letter (A-Z)."""
    return any(char.isupper() for char in password)


def check_lowercase(password: str) -> bool:
    """Password must contain at least one lowercase letter (a-z)."""
    return any(char.islower() for char in password)


def check_digit(password: str) -> bool:
    """Password must contain at least one number (0-9)."""
    return any(char.isdigit() for char in password)


def check_symbol(password: str) -> bool:
    """Password must contain at least one symbol, e.g. ! @ # $ %."""
    return any(char in SYMBOLS for char in password)


def check_not_common(password: str) -> bool:
    """Reject passwords found in the common/breached password list."""
    return password.lower() not in COMMON_PASSWORDS


def calculate_score(password: str) -> int:
    """
    Build a 0-100 score out of individual checks.
    Length contributes the most, since length is the single biggest
    factor in how hard a password is to brute-force.
    """
    if not password:
        return 0

    score = 0
    if len(password) >= 8:
        score += 20
    if len(password) >= 12:
        score += 15
    if len(password) >= 16:
        score += 10
    if check_lowercase(password):
        score += 10
    if check_uppercase(password):
        score += 15
    if check_digit(password):
        score += 15
    if check_symbol(password):
        score += 15

    # A common password is dangerous no matter how "complex" it looks,
    # so cap the score low if it's found on the common-password list.
    if not check_not_common(password):
        score = min(score, 20)

    return max(0, min(100, score))


def strength_label(score: int) -> str:
    """Translate a numeric score into a human-friendly strength label."""
    if score < 40:
        return "WEAK"
    elif score < 70:
        return "MEDIUM"
    elif score < 90:
        return "STRONG"
    else:
        return "VERY STRONG"


def estimate_crack_time(password: str) -> str:
    """
    Rough estimate of how long an offline attacker guessing 10 billion
    passwords/second would take to brute-force this password, based on
    the character set used and the password length.
    """
    if not password:
        return "n/a"
    if password.lower() in COMMON_PASSWORDS:
        return "instantly"

    charset_size = 0
    if any(c.islower() for c in password):
        charset_size += 26
    if any(c.isupper() for c in password):
        charset_size += 26
    if any(c.isdigit() for c in password):
        charset_size += 10
    if any(c in SYMBOLS for c in password):
        charset_size += len(SYMBOLS)

    if charset_size == 0:
        return "n/a"

    combinations = charset_size ** len(password)
    guesses_per_second = 1e10
    seconds = combinations / guesses_per_second / 2  # average case

    units = [
        ("century", 60 * 60 * 24 * 365 * 100),
        ("year", 60 * 60 * 24 * 365),
        ("day", 60 * 60 * 24),
        ("hour", 60 * 60),
        ("minute", 60),
        ("second", 1),
    ]
    for name, size in units:
        if seconds >= size:
            value = int(seconds // size)
            if value > 999:
                return "centuries"
            if name == "century":
                plural = "century" if value == 1 else "centuries"
                return f"{value:,} {plural}"
            plural = "" if value == 1 else "s"
            return f"{value:,} {name}{plural}"
    return "instantly"


def get_feedback(password: str) -> list:
    """Return a list of plain-language suggestions for a weak password."""
    feedback = []
    if not check_not_common(password):
        feedback.append("This is a widely used password — attackers try these first.")
        return feedback  # no point listing other tips, this one dominates
    if not check_length(password):
        feedback.append("Make it at least 8 characters long (12+ is even better).")
    if not check_uppercase(password):
        feedback.append("Add at least one uppercase letter (A-Z).")
    if not check_lowercase(password):
        feedback.append("Add at least one lowercase letter (a-z).")
    if not check_digit(password):
        feedback.append("Add at least one number (0-9).")
    if not check_symbol(password):
        feedback.append("Add at least one symbol, e.g. ! @ # $ %.")
    return feedback


def render_bar(score: int, width: int = 30) -> str:
    """Draw a simple text progress bar for the terminal."""
    filled = round((score / 100) * width)
    return "█" * filled + "░" * (width - filled)


def analyze_password(password: str) -> None:
    """Print a full strength report for a single password."""
    score = calculate_score(password)
    label = strength_label(score)
    bar = render_bar(score)
    crack_time = estimate_crack_time(password)

    print()
    print(f"  Password : {'*' * len(password)}  ({len(password)} characters)")
    print(f"  Score    : [{bar}] {score}/100")
    print(f"  Strength : {label}")
    print(f"  Est. time to crack: {crack_time}")

    print("\n  Checklist:")
    checklist = [
        ("At least 8 characters", check_length(password)),
        ("Contains uppercase letter", check_uppercase(password)),
        ("Contains lowercase letter", check_lowercase(password)),
        ("Contains a number", check_digit(password)),
        ("Contains a symbol", check_symbol(password)),
        ("Not a common password", check_not_common(password)),
    ]
    for description, passed in checklist:
        mark = "✔" if passed else "✘"
        print(f"    [{mark}] {description}")

    feedback = get_feedback(password)
    if feedback:
        print("\n  Suggestions:")
        for tip in feedback:
            print(f"    - {tip}")
    else:
        print("\n  Great work — this password meets every check!")
    print()


def main():
    print("=" * 52)
    print("        VAULT CHECK — PASSWORD STRENGTH CHECKER")
    print("=" * 52)
    print("Type a password to check its strength.")
    print("Type 'quit' to exit.\n")

    while True:
        password = input("Enter a password: ").strip()
        if password.lower() == "quit":
            print("Goodbye!")
            break
        if not password:
            print("Please enter a password (or 'quit' to exit).\n")
            continue
        analyze_password(password)


if __name__ == "__main__":
    main()
