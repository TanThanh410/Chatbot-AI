import os
import json
import uuid
from typing import Dict, Any, List
from functools import lru_cache

# Thư viện LangChain cần thiết cho LLM
try:
    from langchain_ollama import OllamaLLM
    from langchain_google_genai import ChatGoogleGenerativeAI
    # Cần import các loại Message để xử lý ngữ cảnh
    from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
except ImportError:
    # Cài đặt thư viện: pip install langchain-ollama langchain-google-genai
    raise ImportError("⚠️ Thiếu thư viện LangChain cần thiết. Vui lòng chạy: pip install langchain-ollama langchain-google-genai")

# =========================
# 🔹 Cấu hình chung
# =========================
CHAT_FILE = "conversations.json"
MAX_HISTORY = 30  # Giới hạn số tin nhắn giữ lại trong mỗi hội thoại
HARDCODED_GEMINI_KEY = "AIzaSyAdyL_tU-mXFJyFp-uTbf7LcFl8bPhbCzA"
GEMINI_API_KEY_ENV = "GEMINI_API_KEY"
LOCAL_MODEL_KEYWORDS = ["gpt-oss", "llama", "mistral", "phi"]

# =========================
# 🔹 Quản lý hội thoại
# =========================
def load_all_chats() -> Dict[str, Any]:
    """Đọc tất cả hội thoại từ file JSON với xử lý lỗi tốt hơn."""
    if not os.path.exists(CHAT_FILE):
        return {}
    try:
        with open(CHAT_FILE, "r", encoding="utf-8") as f:
            data = f.read().strip()
            return json.loads(data) if data else {}
    except json.JSONDecodeError:
        print("⚠️ Cảnh báo: File JSON bị lỗi, tạo mới.")
        return {}


def save_all_chats(chats: Dict[str, Any]) -> None:
    """Lưu toàn bộ hội thoại vào file."""
    with open(CHAT_FILE, "w", encoding="utf-8") as f:
        json.dump(chats, f, ensure_ascii=False, indent=2)


def create_new_chat() -> Dict[str, Any]:
    """Tạo một hội thoại mới."""
    all_chats = load_all_chats()
    new_id = str(uuid.uuid4())
    new_chat = {"id": new_id, "title": "New Chat", "messages": []}
    all_chats[new_id] = new_chat
    save_all_chats(all_chats)
    return new_chat


def rename_chat(chat_id: str, new_title: str) -> None:
    """Đổi tên hội thoại."""
    all_chats = load_all_chats()
    if chat_id in all_chats:
        all_chats[chat_id]["title"] = new_title
        save_all_chats(all_chats)


def delete_chat(chat_id: str) -> None:
    """Xóa hội thoại theo ID."""
    all_chats = load_all_chats()
    if chat_id in all_chats:
        del all_chats[chat_id]
        save_all_chats(all_chats)


def add_message(chat_id: str, role: str, content: str) -> None:
    """Thêm tin nhắn vào hội thoại và giới hạn lịch sử."""
    all_chats = load_all_chats()
    if chat_id not in all_chats:
        return

    # Thêm tin nhắn
    all_chats[chat_id]["messages"].append({"role": role, "content": content})

    # Giới hạn lịch sử bằng slicing (ngắn gọn và hiệu quả)
    all_chats[chat_id]["messages"] = all_chats[chat_id]["messages"][-MAX_HISTORY:]

    save_all_chats(all_chats)


# =========================
# 🔹 Quản lý mô hình LLM (Hỗ trợ Local và Cloud)
# =========================
@lru_cache(maxsize=5)  # Giữ cache lớn hơn một chút (từ Code 1)
def get_llm(model_name: str, temperature: float = 0.7):
    model_name = model_name.lower()

    # 1. ✅ Dùng mô hình local (qua Ollama)
    if any(keyword in model_name for keyword in LOCAL_MODEL_KEYWORDS):
        print(f"🚀 Dùng mô hình LOCAL (Ollama): {model_name}")
        return OllamaLLM(model=model_name)

    # 2. ✅ Dùng mô hình Cloud GEMINI (CHỈ XEM XÉT NẾU KHÔNG PHẢI LOCAL)

    # 🔍 Lấy khóa API
    gemini_key = HARDCODED_GEMINI_KEY or os.getenv(GEMINI_API_KEY_ENV)

    # Kiểm tra nếu tên mô hình là gemini-* VÀ có khóa API
    if ("gemini" in model_name) and gemini_key:
        print(f"🔗 Dùng mô hình CLOUD (Gemini): {model_name}")
        return ChatGoogleGenerativeAI(
            model=model_name,
            google_api_key=gemini_key,
            temperature=temperature
        )

    # 3. ❌ Không tìm thấy mô hình hợp lệ
    raise ValueError(
        f"❌ Không tìm thấy mô hình hợp lệ cho '{model_name}'.\n"
        f"👉 Nếu là mô hình local, tên phải chứa một trong các từ khóa: {LOCAL_MODEL_KEYWORDS}.\n"
        f"👉 Nếu là mô hình cloud, cần phải là 'gemini-*' và thiết lập khóa API."
    )

# =========================
# 🔹 Sinh phản hồi từ LLM
# =========================
def get_response(llm: Any, messages: List[Dict[str, str]]) -> str:
    """
    Gửi danh sách tin nhắn lịch sử và nhận phản hồi từ mô hình.
    Sử dụng List[Dict] để duy trì ngữ cảnh (context).
    """

    # Chuyển đổi danh sách tin nhắn Dict[str, str] sang định dạng LangChain Message
    lc_messages = []
    for msg in messages:
        role = msg["role"].lower()
        content = msg["content"]
        if role == "user":
            lc_messages.append(HumanMessage(content=content))
        elif role == "assistant":
            lc_messages.append(AIMessage(content=content))
        # Có thể thêm SystemMessage nếu muốn

    try:
        # Sử dụng invoke() với danh sách message
        result = llm.invoke(lc_messages)

        # Xử lý kết quả từ ChatGoogleGenerativeAI hoặc OllamaLLM
        if isinstance(result, str):
            return result.strip()

        if hasattr(result, "content"):
            return str(result.content).strip()

        return str(result).strip()

    except Exception as e:
        print(f"❌ Lỗi khi gọi mô hình LLM: {e}")
        return f"⚠️ Lỗi khi gọi mô hình: {e}"