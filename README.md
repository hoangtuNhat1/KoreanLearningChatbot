# 🇰🇷 Korean Learning Telegram Bot (Trợ lý Học Tiếng Hàn)

Dự án Telegram Bot giúp người dùng học tiếng Hàn ở nhiều trình độ khác nhau bằng cách tích hợp mô hình ngôn ngữ **Google Gemini** thông qua **LangGraph** (để quản lý chu kỳ đối thoại và bộ nhớ lưu trữ) và thư viện **python-telegram-bot**.

## 📁 Cấu trúc Thư mục

```text
korean-learning-bot/
├── .env                      # Lưu trữ API keys (Đã loại trừ trong .gitignore)
├── .env.example               # Mẫu file môi trường tham khảo
├── .gitignore                # Các loại trừ commit Git
├── requirements.txt          # Danh sách thư viện Python phụ thuộc
├── README.md                 # Tài liệu hướng dẫn sử dụng
├── config.py                  # Load biến môi trường & cấu hình hệ thống
├── main.py                    # Điểm khởi chạy chính của Bot
├── bot/
│   ├── __init__.py
│   ├── handlers.py            # Xử lý các command (/start, /help) & tin nhắn
│   ├── keyboards.py           # Thiết kế nút bấm (Inline/Reply Keyboard)
│   └── states.py              # Định nghĩa các trạng thái hội thoại
├── llm/
│   ├── __init__.py
│   ├── graph.py                # Thiết lập chuỗi LangGraph (Gemini + MemorySaver)
│   ├── prompts.py              # System prompt và mẫu gợi ý huấn luyện AI
│   └── memory_store.py         # Quản lý tiến trình học & dữ liệu người dùng
├── data/
│   └── vocab.json              # Dữ liệu từ vựng / ngữ pháp mẫu
└── tests/
    └── test_graph.py           # Unit tests kiểm thử hoạt động của LangGraph
```

---

## 🚀 Hướng dẫn Cấu hình & Chạy ứng dụng

### 1. Chuẩn bị Môi trường

Yêu cầu máy tính cài đặt sẵn **Python 3.10+**.

Cách khởi tạo môi trường ảo Python và cài đặt thư viện:

```bash
# Di chuyển vào thư mục dự án
cd korean-learning-bot/

# Khởi tạo môi trường ảo python virtualenv
python -m venv .venv

# Kích hoạt môi trường ảo
# Trên Linux/macOS:
source .venv/bin/activate
# Trên Windows (PowerShell):
# .venv\Scripts\Activate.ps1

# Cài đặt các thư viện cần thiết
pip install -r requirements.txt
```

### 2. Cấu hình biến môi trường `.env`

1. Tạo file `.env` từ file mẫu:
   ```bash
   cp .env.example .env
   ```
2. Điền thông tin khoá API của bạn vào file `.env`:
   - **`TELEGRAM_BOT_TOKEN`**: Lấy từ [@BotFather](https://t.me/BotFather) trên Telegram.
   - **`GEMINI_API_KEY`**: Tạo key tại [Google AI Studio](https://aistore.google.com/studio).

### 3. Cách chạy Bot

Sau khi cấu hình xong `.env`, chạy lệnh sau để khởi động Bot:

```bash
python main.py
```

### 4. Chạy Unit Tests

Để chạy kiểm thử đối với mô-đun LangGraph:

```bash
python -m unittest tests/test_graph.py
```

---

## 🛠️ Các công nghệ chủ chốt sử dụng

- **`python-telegram-bot v21+`**: Framework để dựng và chạy bot Telegram tối ưu bằng mô hình lập trình không đồng bộ (`asyncio`).
- **`LangGraph`**: Quản lý vòng đời trò chuyện (Agent workflow), tự động kiểm soát ngữ cảnh hội thoại (`MemorySaver`) theo từng `thread_id` tương ứng với mỗi Telegram `user_id`.
- **`LangChain Google GenAI`**: Tích hợp trực tiếp với API Google Gemini (Model `gemini-1.5-flash` được dùng mặc định để tăng tối đa tốc độ phản hồi).
