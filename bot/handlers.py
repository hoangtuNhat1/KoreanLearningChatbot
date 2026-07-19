import logging
from telegram import Update
from telegram.ext import (
    ContextTypes,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    filters
)

from llm import learning_graph, memory_store
from bot.keyboards import (
    get_level_keyboard,
    get_mode_keyboard,
    get_session_control_keyboard
)

logger = logging.getLogger(__name__)

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Sends a message when the command /start is issued."""
    user = update.effective_user
    user_id = str(user.id)
    
    # Initialize or reset user memory state
    memory_store.update_user_data(user_id, {
        "level": "beginner",
        "mode": "chat"
    })
    
    welcome_text = (
        f"안녕! Hello {user.first_name}! 👋\n\n"
        "Tôi là Trợ lý Học tiếng Hàn thông minh của bạn. "
        "Hãy chọn trình độ hiện tại của bạn để bắt đầu nhé:"
    )
    await update.message.reply_text(welcome_text, reply_markup=get_level_keyboard())

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Sends a message when the command /help is issued."""
    help_text = (
        "📚 **Hướng dẫn sử dụng Bot Học Tiếng Hàn:**\n\n"
        "/start - Khởi động lại Bot và chọn trình độ/chế độ học.\n"
        "/help - Xem thông tin hướng dẫn này.\n\n"
        "**Các chế độ học:**\n"
        "- *Learn Vocab/Grammar:* Bot sẽ cung cấp từ vựng, ngữ pháp kèm ví dụ chi tiết.\n"
        "- *Do Quiz:* Thực hiện bài trắc nghiệm nhanh kiểm tra kiến thức.\n"
        "- *Free Chat with AI:* Trò chuyện tự do bằng tiếng Hàn với AI để luyện phản xạ.\n\n"
        "Nhập tin nhắn bất kỳ để tiếp tục hội thoại."
    )
    await update.message.reply_text(help_text, parse_mode="Markdown")

async def handle_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Parses the CallbackQuery and updates user state accordingly."""
    query = update.callback_query
    await query.answer()
    
    user_id = str(query.from_user.id)
    data = query.data
    
    if data.startswith("level_"):
        level = data.split("_")[1]
        memory_store.update_user_data(user_id, {"level": level})
        
        reply_msg = (
            f"✅ Đã lưu trình độ: **{level.capitalize()}**.\n\n"
            "Hãy chọn chế độ học bạn muốn trải nghiệm hôm nay:"
        )
        await query.message.edit_text(reply_msg, parse_mode="Markdown", reply_markup=get_mode_keyboard())
        
    elif data.startswith("mode_"):
        mode = data.split("_")[1]
        memory_store.update_user_data(user_id, {"mode": mode})
        
        user_data = memory_store.get_user_data(user_id)
        level = user_data["level"]
        
        desc = {
            "learn": "Học từ vựng và ngữ pháp",
            "quiz": "Luyện tập trắc nghiệm",
            "chat": "Trò chuyện tự do bằng tiếng Hàn"
        }
        
        intro_text = (
            f"🚀 Bắt đầu chế độ: **{desc.get(mode, mode)}** (Trình độ: **{level.capitalize()}**)\n\n"
            "Tôi đã sẵn sàng! Hãy đặt câu hỏi hoặc chào tôi bằng tiếng Hàn nhé."
        )
        await query.message.edit_text(intro_text, parse_mode="Markdown", reply_markup=get_session_control_keyboard())
        
    elif data == "back_to_level":
        await query.message.edit_text(
            "Hãy chọn trình độ học của bạn:",
            reply_markup=get_level_keyboard()
        )
        
    elif data == "end_session":
        await query.message.edit_text(
            "🏁 Đã kết thúc phiên học hiện tại. Bạn có thể gõ /start để bắt đầu lại bất cứ lúc nào. Chúc bạn học tốt!",
            reply_markup=None
        )

import os
import tempfile

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Sends user message to LangGraph and replies dynamically."""
    user = update.effective_user
    user_id = str(user.id)
    user_message = update.message.text
    
    # Send temporary typing status
    await context.bot.send_chat_action(chat_id=update.effective_chat.id, action="typing")
    
    # Retrieve user's configured level & mode
    user_data = memory_store.get_user_data(user_id)
    level = user_data.get("level", "beginner")
    mode = user_data.get("mode", "chat")
    
    try:
        # Call LangGraph LLM Chain
        reply = await learning_graph.get_response(
            user_id=user_id,
            message_content=user_message,
            level=level,
            mode=mode
        )
        
        await update.message.reply_text(reply, reply_markup=get_session_control_keyboard())
    except Exception as e:
        logger.error(f"Error handling message for user {user_id}: {e}")
        await update.message.reply_text("Xin lỗi, đã có lỗi kết nối với hệ thống AI. Vui lòng thử lại sau.")

async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Downloads human-sent photo and retrieves Gemini multimodal OCR explanation."""
    user = update.effective_user
    user_id = str(user.id)
    caption = update.message.caption or ""
    
    # Send temporary typing status
    await context.bot.send_chat_action(chat_id=update.effective_chat.id, action="typing")
    
    user_data = memory_store.get_user_data(user_id)
    level = user_data.get("level", "beginner")
    mode = user_data.get("mode", "chat")
    
    try:
        # Extract highest resolution photo
        photo = update.message.photo[-1]
        photo_file = await photo.get_file()
        
        # Download file to a secure temporary path
        with tempfile.NamedTemporaryFile(delete=False, suffix=".jpg") as temp_file:
            temp_path = temp_file.name
            
        try:
            await photo_file.download_to_drive(temp_path)
            with open(temp_path, "rb") as f:
                image_bytes = f.read()
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)
                
        # Invoke LangGraph model using the image
        reply = await learning_graph.get_response(
            user_id=user_id,
            message_content=caption,
            level=level,
            mode=mode,
            image_bytes=image_bytes
        )
        
        await update.message.reply_text(reply, reply_markup=get_session_control_keyboard())
    except Exception as e:
        logger.error(f"Error handling photo for user {user_id}: {e}")
        await update.message.reply_text("Không thể xử lý hình ảnh này. Vui lòng kiểm tra lại file gửi hoặc thử lại sau.")

def get_handlers():
    """Returns list of bot handlers to register in main application."""
    return [
        CommandHandler("start", start_command),
        CommandHandler("help", help_command),
        CallbackQueryHandler(handle_callback),
        # Handles all text messages except commands
        MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message),
        # Handles all image/photo messages
        MessageHandler(filters.PHOTO, handle_photo)
    ]
