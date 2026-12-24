
import time
from copy import deepcopy


class ConversationMemory:
    """
    Maintains isolated, temporary conversation contexts.

    Each conversation is identified by a unique session ID.
    Context expires after a period of inactivity.
    """

    def __init__(self, timeout_seconds=1800):
        if (
            not isinstance(timeout_seconds, int)
            or isinstance(timeout_seconds, bool)
            or timeout_seconds < 1
        ):
            raise ValueError(
                "Timeout must be a positive integer."
            )

        self.timeout_seconds = timeout_seconds
        self._conversations = {}

    def _validate_id(self, conversation_id):
        if (
            not isinstance(conversation_id, str)
            or not conversation_id.strip()
        ):
            raise ValueError(
                "A valid conversation ID is required."
            )

    def get_context(self, conversation_id):
        """Retrieve active context for one conversation."""

        self._validate_id(conversation_id)

        entry = self._conversations.get(conversation_id)

        if entry is None:
            return {}

        elapsed = time.monotonic() - entry["updated_at"]

        if elapsed >= self.timeout_seconds:
            self.reset(conversation_id)
            return {}

        entry["updated_at"] = time.monotonic()

        return deepcopy(entry["context"])

    def set_context(self, conversation_id, context):
        """Save context for one conversation."""

        self._validate_id(conversation_id)

        if not isinstance(context, dict):
            raise TypeError("Context must be a dictionary.")

        self._conversations[conversation_id] = {
            "context": deepcopy(context),
            "updated_at": time.monotonic(),
        }

    def reset(self, conversation_id):
        """Clear one conversation without affecting others."""

        self._validate_id(conversation_id)

        self._conversations.pop(conversation_id, None)

    def clear_expired(self):
        """Remove all expired conversations."""

        now = time.monotonic()

        expired = [
            conversation_id
            for conversation_id, entry
            in self._conversations.items()
            if now - entry["updated_at"] >= self.timeout_seconds
        ]

        for conversation_id in expired:
            self._conversations.pop(conversation_id, None)

        return len(expired)

    def conversation_count(self):
        """Return the number of currently stored conversations."""

        self.clear_expired()

        return len(self._conversations)


# Shared storage with isolated conversation IDs.
conversation_memory = ConversationMemory()
