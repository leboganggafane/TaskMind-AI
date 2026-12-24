
import re

from modules.agents.assistant import offline_assistant
from modules.agents.conversation import conversation_memory
from modules.agents.query_engine import query_engine
from modules.agents.memory import memory, extract_keywords
from modules.database import list_tasks


class ConversationalAssistant:
    """
    Adds session-specific conversational context to TaskMind.
    """

    FOLLOW_UP_PATTERN = re.compile(
        r"\b("
        r"they|them|their|those|these|"
        r"ones|it|its|"
        r"which ones|what about|"
        r"and the|also|instead|"
        r"when are they|who owns them"
        r")\b",
        re.IGNORECASE,
    )

    GENERIC_TOPIC_WORDS = {
        "one", "ones", "it", "they", "them",
        "their", "these", "those", "what",
        "which", "when", "where", "about",
        "also", "instead", "then",
    }

    FILTER_KEYS = (
        "owner",
        "status",
        "priority",
        "date_range",
        "topic",
    )

    def __init__(self):
        self.assistant = offline_assistant
        self.query_engine = query_engine
        self.memory = memory
        self.conversations = conversation_memory

    def _is_follow_up(self, question, previous_context):
        return bool(
            previous_context
            and self.FOLLOW_UP_PATTERN.search(question)
        )

    def _clean_topic(self, topic, owner=None):
        """Remove conversational words, punctuation and owner names."""

        if not topic:
            return []

        ignored = set(self.GENERIC_TOPIC_WORDS)

        if owner:
            ignored.update(
                word.lower()
                for word in extract_keywords(owner)
            )

        cleaned = []

        for word in topic:
            token = str(word).lower().strip()

            # Remove possessive suffixes and surrounding punctuation.
            token = re.sub(r"(?:'s|’s)$", "", token)
            token = re.sub(r"^[^\w]+|[^\w]+$", "", token)

            if (
                token
                and token not in ignored
                and token not in cleaned
            ):
                cleaned.append(token)

        return cleaned

    def _merge_filters(self, current, previous):
        """Update explicitly supplied filters and retain the rest."""

        merged = {}

        for key in self.FILTER_KEYS:
            new_value = current.get(key)
            old_value = previous.get(key)

            if key == "topic":
                new_value = self._clean_topic(
                    new_value,
                    current.get("owner"),
                )

                old_value = self._clean_topic(
                    old_value,
                    previous.get("owner"),
                )

            if new_value:
                merged[key] = new_value
            else:
                merged[key] = old_value

        return merged

    def _is_standalone_question(self, question_type):
        return question_type in {
            "workload",
            "focus",
            "note_search",
            "general",
        }

    def _build_context_answer(self, question, filters, tasks):
        question_type = self.assistant._detect_question_type(
            question
        )

        if not tasks:
            return self.assistant._empty_result_message(
                question_type
            )

        return self.assistant._build_task_answer(
            tasks,
            question_type,
        )

    def answer_question(self, question, conversation_id):
        """Answer a question while retaining session context."""

        if not isinstance(question, str):
            raise TypeError("Question must be a string.")

        if not isinstance(conversation_id, str):
            raise TypeError("Conversation ID must be a string.")

        if not question.strip():
            return {
                "answer": "Please enter a question.",
                "sources": [],
                "provider": "native",
                "fallback_used": False,
            }

        previous = self.conversations.get_context(
            conversation_id
        )

        question_type = self.assistant._detect_question_type(
            question
        )

        if self._is_standalone_question(question_type):
            self.conversations.reset(conversation_id)
            return self.assistant.answer_question(question)

        all_tasks = list_tasks()

        current_filters = self.query_engine.parse_question(
            question,
            all_tasks,
        )

        current_filters["topic"] = self._clean_topic(
            current_filters.get("topic"),
            current_filters.get("owner"),
        )

        if self._is_follow_up(question, previous):
            filters = self._merge_filters(
                current_filters,
                previous,
            )
        else:
            filters = current_filters

        self.conversations.set_context(
            conversation_id,
            filters,
        )

        tasks = self.query_engine.filter_tasks(
            all_tasks,
            filters,
        )

        notes = []

        if question_type == "note_search":
            evidence = self.memory.retrieve_records(
                question,
                limit=20,
            )

            notes = evidence.get("notes", [])
            tasks = []

        answer = self._build_context_answer(
            question,
            filters,
            tasks,
        )

        if question_type == "note_search":
            answer = self.assistant._build_note_answer(notes)

        sources = self.assistant._format_sources(
            notes,
            tasks,
        )

        return {
            "answer": answer,
            "sources": sources,
            "provider": "native",
            "fallback_used": False,
            "conversation_context": filters.copy(),
        }

    def reset_conversation(self, conversation_id):
        """Reset one conversation without deleting saved data."""

        self.conversations.reset(conversation_id)


conversational_assistant = ConversationalAssistant()
