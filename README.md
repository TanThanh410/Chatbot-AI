# 🌙 Chatbot AI Midnight Emerald Miền Đa Nền Tảng

**Midnight Emerald** là một ứng dụng Chatbot AI đa nền tảng được phát triển trên nền tảng **Streamlit**. Ứng dụng cung cấp giao diện hiện đại, tối giản với tông màu tối chủ đạo, hỗ trợ kết nối linh hoạt giữa các mô hình ngôn ngữ lớn (LLM) chạy cục bộ (**Local**) và trên đám mây (**Cloud**), tích hợp cùng kỹ thuật **RAG (Retrieval-Augmented Generation)** cho phép truy vấn trực tiếp trên tài liệu PDF cá nhân.

---

## 🌟 Tính Năng Nổi Bật

- **🎨 Giao diện Midnight Emerald (UI/UX):** Phong cách Dark Mode sang trọng với tông màu chủ đạo `#0e1117` và điểm nhấn xanh ngọc `#00bfa6`. Hiệu ứng mượt mà cho các bong bóng chat và ô nhập liệu.
- **🧠 Hỗ trợ đa mô hình (Local & Cloud):**
  - **Cloud:** Tích hợp mô hình Google Gemini (`gemini-2.5-flash`).
  - **Local:** Hỗ trợ các mô hình chạy qua Ollama như `gpt-oss:20b`, `gpt-oss:7b`, `llama3.1:8b`, và `mistral:7b`.
- **💬 Quản lý lịch sử trò chuyện:** Tạo cuộc trò chuyện mới, lưu trữ, đổi tên, xóa và quản lý ngữ cảnh linh hoạt thông qua các tệp JSON.
- **📚 Truy xuất dữ liệu nâng cao (RAG):** Đọc tài liệu PDF, phân đoạn văn bản, lưu trữ vector nhúng với Chroma DB và hỗ trợ tìm kiếm ngữ nghĩa theo ngữ cảnh.

---

## 📁 Cấu Trúc Dự Án

```text
├── app.py              # Tệp chạy chính thiết lập giao diện Streamlit & Sidebar
├── chatbot.py          # Bộ nào xử lý logic LLM, kết nối LangChain & lưu trữ hội thoại
├── rag.py              # Xử lý RAG (đọc PDF, tạo vectorstore với Chroma DB)
├── style.css           # Cấu hình giao diện, màu sắc và animation Midnight Emerald
├── requirements.txt    # Danh sách các thư viện Python cần thiết
├── .gitignore          # Cấu hình loại bỏ các tệp không cần thiết khỏi Git
└── chats/              # Thư mục chứa dữ liệu lưu trữ lịch sử trò chuyện (JSON)
