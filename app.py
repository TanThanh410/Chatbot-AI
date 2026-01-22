
import streamlit as st
import os
import json
import time
from datetime import datetime
import chatbot

# =========================
# 🔹 Cấu hình chung
# =========================
st.set_page_config(page_title="Chatbot AI", layout="wide")

# =========================
# 🔹 Khởi tạo session state
# =========================
if "chat_data" not in st.session_state:
    st.session_state.chat_data = {
        "title": "Cuộc trò chuyện mới",
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "messages": []
    }

if "current_file" not in st.session_state:
    st.session_state.current_file = None


# =========================
# 🔹 Load CSS
# =========================
def local_css(file_name: str):
    try:
        with open(file_name, "r", encoding="utf-8") as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
    except FileNotFoundError:
        st.warning("⚠️ Không tìm thấy style.css")


local_css("style.css")

# =========================
# 🔹 Thư mục lưu chat và hàm quản lý
# =========================
CHAT_DIR = "chats"
os.makedirs(CHAT_DIR, exist_ok=True)


def list_chat_files():
    files = [f for f in os.listdir(CHAT_DIR) if f.endswith(".json")]
    chats = []
    for f in files:
        try:
            path = os.path.join(CHAT_DIR, f)
            with open(path, "r", encoding="utf-8") as file:
                data = json.load(file)
                title = data.get("title", "Không tiêu đề")
                created = data.get("created_at", time.strftime("%Y-%m-%d %H:%M:%S"))
                chats.append((f, title, created))
        except:
            pass

    chats.sort(
        key=lambda x: os.path.getmtime(os.path.join(CHAT_DIR, x[0])),
        reverse=True
    )
    return chats


def save_chat(data, filename):
    with open(os.path.join(CHAT_DIR, filename), "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def load_chat(filename):
    with open(os.path.join(CHAT_DIR, filename), "r", encoding="utf-8") as f:
        return json.load(f)


# =========================
# 🔹 Sidebar – Cài đặt và Lựa chọn Mô hình
# =========================
st.sidebar.title("⚙️ Cài đặt Chatbot")

model_choice = st.sidebar.selectbox(
    "🧠 Chọn mô hình",
    [
        "gemini-2.5-flash",  # <-- Thêm mô hình Cloud Gemini
        "gpt-oss:20b",
        "gpt-oss:7b",
        "llama3.1:8b",  # Tên chính xác hơn
        "mistral:7b",
    ]
)
selected_model = model_choice

# =========================
# 🔹 Cache mô hình (sử dụng Streamlit cache_resource)
# =========================
@st.cache_resource
def get_llm_cached(model_name: str):
    with st.spinner(f"🔄 Đang tải mô hình: {model_name}..."):
        return chatbot.get_llm(model_name)


llm = get_llm_cached(selected_model)

# =========================
# 🔹 Context window
# =========================
st.sidebar.subheader("🧩 Cấu hình nâng cao")
context_window = st.sidebar.slider("Số tin nhắn giữ lại trong ngữ cảnh", 3, 20, 8)

# =========================
# 🔹 Sidebar lịch sử chat (ĐÃ THÊM LẠI KHỐI NÀY)
# =========================
st.sidebar.subheader("💬 Lịch sử trò chuyện")

chats = list_chat_files()

if chats:
    for i, (filename, title, created) in enumerate(chats):
        col1, col2 = st.sidebar.columns([7, 1])

        with col1:
            label = f"🕓 {created[5:16]} — {title}"
            if st.session_state.current_file == filename:
                st.markdown(f"**✅ {label}**")
            else:
                if st.button(label, key=f"chat_{i}"):
                    st.session_state.chat_data = load_chat(filename)
                    st.session_state.current_file = filename
                    st.toast(f"📂 Đã mở: {title}")
                    st.rerun()

        with col2:
            if st.button("🗑️", key=f"del_{i}"):
                os.remove(os.path.join(CHAT_DIR, filename))
                st.toast("🗑️ Đã xóa cuộc trò chuyện")
                st.rerun()

else:
    st.sidebar.info("📭 Chưa có lịch sử trò chuyện")

# =========================
# 🔹 Tạo mới cuộc trò chuyện (ĐÃ THÊM LẠI KHỐI NÀY)
# =========================
if st.sidebar.button("🆕 Cuộc trò chuyện mới"):
    filename = f"chat_{time.strftime('%Y%m%d-%H%M%S')}.json"
    st.session_state.chat_data = {
        "title": "Cuộc trò chuyện mới",
        "created_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "messages": []
    }
    st.session_state.current_file = filename
    st.sidebar.success("✨ Đã tạo cuộc trò chuyện mới")
    st.rerun()

# =========================
# 🔹 Đổi tên chat (ĐÃ THÊM LẠI KHỐI NÀY)
# =========================
if st.session_state.get("current_file"):
    new_title = st.sidebar.text_input(
        "✏️ Tên cuộc trò chuyện",
        value=st.session_state.chat_data.get("title", "")
    )

    if st.sidebar.button("💾 Lưu tên"):
        st.session_state.chat_data["title"] = new_title
        save_chat(st.session_state.chat_data, st.session_state.current_file)
        st.sidebar.success("✅ Đã lưu")

# =========================
# 🔹 UI chính
# =========================
st.title("🤖 Chatbot AI (Local & Cloud)")

# Hiển thị các tin nhắn
for msg in st.session_state.chat_data["messages"]:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# =========================
# 🔹 Xử lý khi người dùng gửi tin
# =========================
user_input = st.chat_input("💬 Nhập tin nhắn của bạn...")

if user_input:
    # 1. Thêm tin nhắn user vào session state
    st.session_state.chat_data["messages"].append({"role": "user", "content": user_input})

    with st.chat_message("user"):
        st.markdown(user_input)

    # 2. Tạo block assistant + typing effect
    with st.chat_message("assistant"):
        placeholder = st.empty()

        # 3. Lấy tin nhắn ngữ cảnh
        context_messages = st.session_state.chat_data["messages"][-context_window:]

        with st.spinner("🤖 Đang nhập..."):
            # Gửi DANH SÁCH tin nhắn (List of Dicts) vào hàm get_response
            response = chatbot.get_response(llm, context_messages)

        # Hiệu ứng typing
        typed = ""
        for ch in response:
            typed += ch
            placeholder.markdown(typed + "▌")
            time.sleep(0.005)

        placeholder.markdown(response)

    # 4. Lưu phản hồi và cập nhật lịch sử
    st.session_state.chat_data["messages"].append({"role": "assistant", "content": response})

    if not st.session_state.current_file:
        st.session_state.current_file = f"chat_{time.strftime('%Y%m%d-%H%M%S')}.json"

        # Đặt tiêu đề tự động
        first_words = " ".join(user_input.split()[:5])
        st.session_state.chat_data["title"] = first_words + "..."

    save_chat(st.session_state.chat_data, st.session_state.current_file)
    st.rerun()  # Giữ lại rerun để đảm bảo sidebar cập nhật ngay lập tức (ví dụ: tên file mới)