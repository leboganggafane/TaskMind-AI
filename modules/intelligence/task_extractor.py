
import re
from datetime import date, datetime

from modules.intelligence.text_processor import split_sentences


PRONOUNS = {
    "i", "we", "you", "he", "she", "they",
    "it", "me", "us", "them"
}


OWNER_PATTERN = re.compile(
    r"^([A-Z][a-z]+)\s+"
    r"(must|should|needs to|has to|have to|"
    r"will|is responsible for)\s+"
    r"(.+)$",
    re.IGNORECASE
)


TEAM_PATTERN = re.compile(
    r"^(?:the\s+)?team\s+"
    r"(must|should|needs to|has to|have to|will)\s+"
    r"(.+)$",
    re.IGNORECASE
)


ACTION_PREFIXES = [
    r"^(?:I|we|you)\s+need to\s+",
    r"^(?:I|we|you)\s+must\s+",
    r"^(?:I|we|you)\s+should\s+",
    r"^(?:I|we|you)\s+have to\s+",
    r"^(?:I|we|you)\s+will\s+",
    r"^need to\s+",
    r"^needs to\s+",
    r"^must\s+",
    r"^should\s+",
    r"^have to\s+",
    r"^has to\s+",
    r"^remember to\s+",
    r"^please\s+",
    r"^TODO\s*:?\s*",
]


# Common action verbs used in standalone task statements.
ACTION_VERBS = {
    "add", "apply", "arrange", "ask", "attend",
    "back", "backup", "book", "buy", "call",
    "check", "clean", "complete", "confirm",
    "contact", "create", "deliver", "design",
    "discuss", "download", "email", "finish",
    "fix", "follow", "get", "install", "investigate",
    "make", "meet", "organise", "organize",
    "pay", "prepare", "print", "purchase",
    "read", "renew", "replace", "reply",
    "review", "send", "set", "submit",
    "test", "update", "upload", "verify",
    "write"
}


URGENCY_PREFIX_PATTERN = re.compile(
    r"^(?:URGENT|HIGH PRIORITY|IMPORTANT)\s*:\s*",
    re.IGNORECASE
)


PRIORITY_CONTEXT_PATTERN = re.compile(
    r"^(?:(?:this|that|it)\s+)?"
    r"(?:is|has been|should be|must be)\s+"
    r"(?:marked\s+)?"
    r"(?:high|medium|low)\s+priority[.!]?$",
    re.IGNORECASE
)


DEADLINE_PATTERN = re.compile(
    r"\b(?:by|due(?:\s+on)?|deadline(?:\s+is)?)\s+"
    r"(.+?)(?=[,.!?;]|$)",
    re.IGNORECASE
)


DATE_FORMATS = [
    "%Y-%m-%d",
    "%d %B %Y",
    "%d %b %Y",
    "%B %d %Y",
    "%b %d %Y",
    "%B %d, %Y",
    "%b %d, %Y",
]


def parse_explicit_date(date_text):
    value = date_text.strip().rstrip(".")

    for date_format in DATE_FORMATS:
        try:
            return datetime.strptime(
                value, date_format
            ).date().isoformat()
        except ValueError:
            continue

    try:
        return date.fromisoformat(value).isoformat()
    except ValueError:
        return None


def extract_deadline(sentence):
    match = DEADLINE_PATTERN.search(sentence)

    if not match:
        return None, None

    deadline_text = match.group(1).strip()
    due_date = parse_explicit_date(deadline_text)

    return due_date, deadline_text


def extract_action(sentence):
    if not isinstance(sentence, str):
        raise TypeError("Sentence must be a string.")

    sentence = sentence.strip()

    if not sentence:
        return None

    working_sentence = URGENCY_PREFIX_PATTERN.sub(
        "", sentence, count=1
    ).strip()

    owner = None
    description = working_sentence

    team_match = TEAM_PATTERN.match(working_sentence)

    if team_match:
        description = team_match.group(2)

    else:
        owner_match = OWNER_PATTERN.match(working_sentence)

        if owner_match:
            possible_owner = owner_match.group(1)

            if possible_owner.lower() not in PRONOUNS:
                owner = possible_owner
                description = owner_match.group(3)

        if owner is None and not team_match:
            matched_action = False

            for pattern in ACTION_PREFIXES:
                updated_description = re.sub(
                    pattern,
                    "",
                    description,
                    count=1,
                    flags=re.IGNORECASE
                )

                if updated_description != description:
                    description = updated_description
                    matched_action = True
                    break

            # Recognise standalone action statements.
            if not matched_action:
                first_word_match = re.match(
                    r"^([A-Za-z]+)\b",
                    description
                )

                if (
                    first_word_match
                    and first_word_match.group(1).lower()
                    in ACTION_VERBS
                ):
                    matched_action = True

            if not matched_action:
                return None

    description = DEADLINE_PATTERN.sub(
        "",
        description,
        count=1
    )

    description = re.sub(
        r"\s+",
        " ",
        description
    ).strip(" .,!?:;-")

    if not description:
        return None

    return owner, description


def extract_tasks(text):
    if not isinstance(text, str):
        raise TypeError("Input must be a string.")

    sentences = split_sentences(text)
    tasks = []

    for index, sentence in enumerate(sentences):
        action = extract_action(sentence)

        if action is None:
            continue

        owner, description = action

        due_date, deadline_text = extract_deadline(sentence)

        priority_context = ""

        if index + 1 < len(sentences):
            next_sentence = sentences[index + 1].strip()

            if PRIORITY_CONTEXT_PATTERN.match(next_sentence):
                priority_context = next_sentence

        tasks.append({
            "description": description,
            "owner": owner,
            "due_date": due_date,
            "priority": "Medium",
            "confidence": "Medium",
            "deadline_text": deadline_text,
            "source_sentence": sentence,
            "priority_context": priority_context
        })

    return tasks
