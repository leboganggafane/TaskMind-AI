
from modules.config import GEMINI_API_KEY

from modules.intelligence.engine import engine as native_engine

from modules.ai_service import (
    analyse_note as gemini_analyse_note,
    ask_about_context as gemini_ask_about_context,
)

from modules.agents.memory import memory
from modules.agents.assistant import offline_assistant
from modules.agents.conversation_handler import conversational_assistant


class AgentController:
    """
    Coordinates TaskMind's native intelligence,
    local memory, conversational context and optional Gemini.

    Native intelligence remains the source of truth for
    retrieved evidence and source references.
    """

    VALID_PROVIDERS = ("auto", "native", "gemini")

    def __init__(self):
        self.native_engine = native_engine
        self.memory = memory
        self.conversational_assistant = conversational_assistant

    def _validate_provider(self, provider):
        if provider not in self.VALID_PROVIDERS:
            raise ValueError(
                "Provider must be auto, native or gemini."
            )

    def analyse_note(self, note_text, provider="auto"):
        """Analyse notes using Gemini or native intelligence."""

        if not isinstance(note_text, str):
            raise TypeError("Note must be a string.")

        self._validate_provider(provider)

        if not note_text.strip():
            result = self.native_engine.analyse_note(note_text)
            result["provider"] = "native"
            result["fallback_used"] = False
            return result

        if provider == "native":
            result = self.native_engine.analyse_note(note_text)
            result["provider"] = "native"
            result["fallback_used"] = False
            return result

        if GEMINI_API_KEY:
            try:
                result = gemini_analyse_note(note_text)

                if not isinstance(result, dict):
                    raise ValueError("Invalid Gemini response.")

                if not isinstance(result.get("tasks", []), list):
                    raise ValueError("Invalid Gemini task list.")

                result.setdefault("summary", "")
                result.setdefault("tasks", [])
                result["provider"] = "gemini"
                result["fallback_used"] = False

                return result

            except Exception as error:
                result = self.native_engine.analyse_note(note_text)
                result["provider"] = "native"
                result["fallback_used"] = True
                result["fallback_reason"] = str(error)

                return result

        result = self.native_engine.analyse_note(note_text)
        result["provider"] = "native"
        result["fallback_used"] = False

        return result

    def answer_question(
        self,
        question,
        provider="auto",
        conversation_id=None,
    ):
        """
        Answer questions using saved SQLite information.

        When a conversation ID is supplied, follow-up questions
        retain relevant filters from that conversation.

        Gemini may improve response wording but cannot replace
        the supporting native source references.
        """

        if not isinstance(question, str):
            raise TypeError("Question must be a string.")

        if conversation_id is not None and not isinstance(
            conversation_id, str
        ):
            raise TypeError("Conversation ID must be a string.")

        self._validate_provider(provider)

        if not question.strip():
            return {
                "answer": "Please enter a question.",
                "sources": [],
                "provider": "native",
                "fallback_used": False,
            }

        # Use conversational processing when a session ID is supplied.
        if conversation_id is not None:
            native_result = (
                self.conversational_assistant.answer_question(
                    question,
                    conversation_id,
                )
            )
        else:
            # Preserve the original behaviour for existing callers.
            native_result = offline_assistant.answer_question(
                question
            )

        # Explicit native mode always works offline.
        if provider == "native":
            return native_result

        # Do not ask Gemini to answer without supporting evidence.
        if not native_result.get("sources"):
            return native_result

        # Gemini is optional.
        if not GEMINI_API_KEY:
            return native_result

        try:
            context = self.memory.retrieve_context(question)

            no_results = (
                "No relevant saved notes or tasks were found."
                in context
            )

            if no_results:
                return native_result

            answer = gemini_ask_about_context(
                question,
                context,
            )

            if not isinstance(answer, str) or not answer.strip():
                raise ValueError(
                    "Gemini returned an empty answer."
                )

            return {
                "answer": answer,
                "sources": native_result["sources"],
                "provider": "gemini",
                "fallback_used": False,
            }

        except Exception as error:
            result = dict(native_result)
            result["fallback_used"] = True
            result["fallback_reason"] = str(error)

            return result

    def reset_conversation(self, conversation_id):
        """Reset one conversation without deleting saved data."""

        if not isinstance(conversation_id, str):
            raise TypeError("Conversation ID must be a string.")

        self.conversational_assistant.reset_conversation(
            conversation_id
        )


# Shared agent instance.
agent = AgentController()
