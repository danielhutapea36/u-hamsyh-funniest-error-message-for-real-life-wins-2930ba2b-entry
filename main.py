"""Funniest Error Message for Real Life Wins.

Writes one single-sentence error message for an everyday human problem
to ``/output/entry.txt``.

The entry
---------
"ERROR LDR-503: Sock not found, the washing machine kept one as a
service fee and refuses to discuss it further."

Why this line, against the judge brief (most important first):

1. On subject: an error message for the everyday human problem of the
   washing machine eating exactly one sock of every pair.
2. Lands on first read: everyone who has done laundry has lost a sock;
   no twist needs explaining.
3. The code is realistic and deadpan, and feeds the joke: ``LDR-503``
   reads like a real laundry-device code, and 503 is the HTTP "Service
   Unavailable" status -- which is exactly what the machine claims when
   it keeps a sock "as a service fee".
4. Tight: one sentence, 20 words (limit 25), and the funniest words --
   "refuses to discuss it further" -- sit at the very end.
5. Good-natured: it pokes at the washing machine, not at any person.

The gate (competition.yaml / RULES.txt): ``/output/entry.txt`` must be
UTF-8 text of 1 to 180 characters, not only whitespace. This program
validates the line against every published constraint -- one sentence,
at most 25 words, 1-180 characters, no control characters -- before
writing it, then reads the file back and verifies it byte for byte.

Deterministic: no randomness, no network, no clock, no environment
input other than the output directory. Running it twice produces
byte-identical output.
"""

import os
import re
import sys

# ---------------------------------------------------------------------------
# The entry line (verbatim -- do not edit the wording).
# ---------------------------------------------------------------------------

LINE = (
    "ERROR LDR-503: Sock not found, the washing machine kept one as a "
    "service fee and refuses to discuss it further."
)

# ---------------------------------------------------------------------------
# Limits from the competition (competition.yaml / RULES.txt).
# ---------------------------------------------------------------------------

MAX_WORDS = 25          # "at most 25 words" per the task and judge brief
MIN_CHARS = 1           # gate: 1 to 180 characters
MAX_CHARS = 180         # gate: 1 to 180 characters
OUTPUT_FILENAME = "entry.txt"

# The error code must look like a real system string: a short uppercase
# tag, a hyphen, and a three-digit number, right after "ERROR ".
ERROR_CODE_RE = re.compile(r"^ERROR [A-Z]{2,4}-\d{3}: ")

# Sentence-ending punctuation that may not appear inside the line: the
# entry must be exactly one sentence, so only the final full stop is
# allowed. The colon after the error code is part of the code, not a
# sentence break, so it is not in this set.
SENTENCE_ENDERS = ".!?"


# ---------------------------------------------------------------------------
# Validation helpers.
# ---------------------------------------------------------------------------

def count_words(line):
    """Return the number of whitespace-separated words in *line*.

    Splitting on whitespace is the same reading the judge brief uses:
    "ERROR", "LDR-503:" and "further." each count as one word.
    """
    return len(line.split())


def check_not_blank(line):
    """Reject a line that is empty or only whitespace.

    The gate refuses a file that is only whitespace, so the line itself
    must carry visible text before anything else is checked.
    """
    if not line or not line.strip():
        raise ValueError("entry line must not be empty or only whitespace")
    if line != line.strip():
        raise ValueError("entry line must not have surrounding whitespace")


def check_no_control_chars(line):
    """Reject any control character (newline, tab, CR, ...) in *line*.

    The entry is a single line of text. A stray newline would split it
    into two lines and a tab would break the clean one-line read, so
    both are defects even though the gate only counts characters.
    """
    for char in line:
        if ord(char) < 0x20 or ord(char) == 0x7F:
            raise ValueError(
                "entry line contains a control character: U+%04X" % ord(char)
            )


def check_error_code(line):
    """Check the line opens with a realistic deadpan error code.

    The code must match ``ERROR <TAG>-<NNN>: ``, the shape a real system
    prints, so the code feeds the joke instead of interrupting it.
    """
    if not ERROR_CODE_RE.match(line):
        raise ValueError(
            "entry line must start with a realistic error code "
            "like 'ERROR LDR-503: '"
        )


def check_single_sentence(line):
    """Check the line is exactly one sentence.

    Exactly one sentence-ending mark is allowed, and it must be the
    final character: any earlier full stop, exclamation or question
    mark would split the entry into two sentences.
    """
    enders = [i for i, char in enumerate(line) if char in SENTENCE_ENDERS]
    if len(enders) != 1:
        raise ValueError(
            "entry line must contain exactly one sentence-ending mark, "
            "found %d" % len(enders)
        )
    if enders[0] != len(line) - 1:
        raise ValueError("the single sentence must end at the last character")


def check_word_limit(line):
    """Check the line stays within the 25-word cap."""
    words = count_words(line)
    if words > MAX_WORDS:
        raise ValueError(
            "entry line has %d words, over the %d-word cap"
            % (words, MAX_WORDS)
        )
    return words


def check_length(line):
    """Check the line fits the 1-180 character gate.

    The gate counts characters of the file content. The file holds the
    line plus one trailing newline, and the newline is not part of the
    message, so the line itself must fit inside the window on its own.
    """
    chars = len(line)
    if chars < MIN_CHARS or chars > MAX_CHARS:
        raise ValueError(
            "entry line is %d characters, outside the gate of %d-%d"
            % (chars, MIN_CHARS, MAX_CHARS)
        )
    return chars


def check_gate(content, what):
    """Apply the sealed scorer's gate to *content* exactly as seen.

    The gate is: UTF-8 text of 1 to 180 characters, not only whitespace.
    *what* names the text being checked so a failure says where it came
    from. The caller has already decoded the bytes as UTF-8, so this
    checks the character count and the whitespace rule only.
    """
    if not MIN_CHARS <= len(content) <= MAX_CHARS:
        raise ValueError(
            "%s is %d characters, outside the gate of %d-%d"
            % (what, len(content), MIN_CHARS, MAX_CHARS)
        )
    if not content.strip():
        raise ValueError("%s is only whitespace" % what)
    return len(content)


def validate(line):
    """Run every check on *line* and return the exact file text.

    Returns the line plus exactly one trailing newline -- the bytes the
    file must hold. Raises ValueError naming the first failed check.
    """
    check_not_blank(line)
    check_no_control_chars(line)
    check_error_code(line)
    check_single_sentence(line)
    words = check_word_limit(line)
    chars = check_length(line)
    print(
        "validated: %d words, %d characters, one sentence, "
        "error code present" % (words, chars)
    )
    return line + "\n"


# ---------------------------------------------------------------------------
# Output helpers.
# ---------------------------------------------------------------------------

def output_dir():
    """Return the directory the entry file goes in.

    The grader sets MAKEFUN_OUTPUT_DIR; otherwise the harness writes to
    /output. Either way the directory is created if it does not exist.
    """
    directory = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(directory, exist_ok=True)
    return directory


def write_entry(text):
    """Write *text* to entry.txt and return the file path."""
    path = os.path.join(output_dir(), OUTPUT_FILENAME)
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)
    return path


def verify_written(path, expected_text):
    """Read *path* back and verify it holds exactly *expected_text*.

    Checks byte-equality with the validated text, then re-applies the
    gate to the file content exactly as the sealed scorer will see it:
    UTF-8, 1-180 characters, not only whitespace, exactly one line.
    """
    with open(path, "rb") as handle:
        raw = handle.read()
    if raw != expected_text.encode("utf-8"):
        raise ValueError("written file does not match the validated text")
    content = raw.decode("utf-8")
    # The whole file content, trailing newline included, must pass the
    # gate exactly as the sealed scorer reads it -- no +1 slack.
    check_gate(content, "written file")
    if content.count("\n") != 1 or not content.endswith("\n"):
        raise ValueError("written file must be exactly one line plus newline")
    print(
        "verified: %s holds %d bytes, %d characters, one line"
        % (path, len(raw), len(content))
    )
    return path


# ---------------------------------------------------------------------------
# Entry point.
# ---------------------------------------------------------------------------

def main():
    """Validate the line, write it, and verify the written file.

    Any validation failure is reported as a one-line error on stderr
    with a non-zero exit, so a bad line fails loudly instead of writing
    a file the gate would refuse.
    """
    try:
        text = validate(LINE)
        path = write_entry(text)
        verify_written(path, text)
    except ValueError as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 1
    print("wrote %s" % path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
