from enum import Enum, auto

class BotState:
    # State names for ConversationHandler
    SELECTING_LEVEL = "SELECTING_LEVEL"
    SELECTING_MODE = "SELECTING_MODE"
    LEARNING = "LEARNING"
    QUIZZING = "QUIZZING"
    CHAT = "CHAT"
