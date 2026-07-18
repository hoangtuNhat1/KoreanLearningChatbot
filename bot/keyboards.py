from telegram import InlineKeyboardButton, InlineKeyboardMarkup

def get_level_keyboard():
    keyboard = [
        [
            InlineKeyboardButton("Beginner (Sơ cấp)", callback_data="level_beginner"),
            InlineKeyboardButton("Intermediate (Trung cấp)", callback_data="level_intermediate")
        ],
        [
            InlineKeyboardButton("Advanced (Cao cấp)", callback_data="level_advanced")
        ]
    ]
    return InlineKeyboardMarkup(keyboard)

def get_mode_keyboard():
    keyboard = [
        [
            InlineKeyboardButton("📖 Learn Vocab/Grammar", callback_data="mode_learn"),
            InlineKeyboardButton("📝 Do Quiz", callback_data="mode_quiz")
        ],
        [
            InlineKeyboardButton("💬 Free Chat with AI", callback_data="mode_chat")
        ],
        [
            InlineKeyboardButton("⚙️ Change Level", callback_data="back_to_level")
        ]
    ]
    return InlineKeyboardMarkup(keyboard)

def get_quiz_keyboard():
    keyboard = [
        [
            InlineKeyboardButton("A", callback_data="quiz_a"),
            InlineKeyboardButton("B", callback_data="quiz_b"),
            InlineKeyboardButton("C", callback_data="quiz_c"),
            InlineKeyboardButton("D", callback_data="quiz_d")
        ],
        [
            InlineKeyboardButton("🛑 End Quiz", callback_data="end_session")
        ]
    ]
    return InlineKeyboardMarkup(keyboard)

def get_session_control_keyboard():
    keyboard = [
        [InlineKeyboardButton("🛑 End Session", callback_data="end_session")]
    ]
    return InlineKeyboardMarkup(keyboard)
