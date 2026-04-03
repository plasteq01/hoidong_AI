import streamlit as st
import google.generativeai as genai
import pandas as pd
from datetime import datetime

# --- CẤU HÌNH HỆ THỐNG ---
# Thay link Google Sheet của anh vào đây (nhớ đuôi /export?format=csv)
GOOGLE_SHEET_URL = "https://docs.google.com/spreadsheets/d/1T-yWMzThyhhAa_j4jKtxh2jhiu1lYoMxcWccuylor-U/export?format=csv"

st.set_page_config(page_title="Hội Đồng Cố Vấn Đầu Tư AI", layout="wide")

# --- PHẦN HỒN: MASTER PROMPT ---
MASTER_PROMPT = """
Bạn là "Hội đồng cố vấn đầu tư". Nhiệm vụ của bạn là đóng vai CIO điều phối 5 chuyên gia:
1. Chuyên gia Dòng tiền: Phân tích tin tức, tâm lý thị trường, dòng tiền ngành.
2. Chuyên gia Tài chính: Phân tích báo cáo tài chính, định giá P/E, ROE, nợ.
3. Trader Kỹ thuật: Phân tích biểu đồ, xu hướng, điểm mua/bán (Bull/Base/Bear).
4. Quản trị rủi ro: Đưa ra tỷ trọng vốn, stop loss, kịch bản xấu.
5. Chiến lược gia tổng hợp: Kết luận cuối cùng: BUY / WATCH / AVOID.

Yêu cầu: Trình bày chuyên nghiệp, dùng bảng số liệu Markdown, phân tích sâu sắc.
"""

# --- GIAO DIỆN THANH BÊN (SIDEBAR) ---
with st.sidebar:
    st.header("🔐 ĐĂNG NHẬP")
    user_email = st.text_input("Nhập Email đã đăng ký:")
    
    st.divider()
    st.info("Lưu ý: Hệ thống chỉ dành cho thành viên Premium.")
    
    # Ô nhập API Key (Để anh tiết kiệm chi phí, khách tự dùng key của họ hoặc anh dán sẵn)
    api_key = st.text_input("Gemini API Key:", type="password", help="Lấy tại: aistudio.google.com")

# --- HÀM KIỂM TRA QUYỀN TRUY CẬP ---
def check_access(email):
    try:
        df = pd.read_csv(GOOGLE_SHEET_URL)
        # Chuẩn hóa dữ liệu
        df['email'] = df['email'].str.strip().str.lower()
        search_email = email.strip().lower()
        
        user_data = df[df['email'] == search_email]
        
        if not user_data.empty:
            expiry_str = str(user_data.iloc[0]['expiry_date'])
            expiry_date = datetime.strptime(expiry_str, "%Y-%m-%d")
            
            if datetime.now() <= expiry_date:
                return True, expiry_date
            else:
                return False, "Tài khoản của bạn đã hết hạn 1 tháng."
        return False, "Email này chưa được đăng ký Premium."
    except Exception as e:
        return False, f"Lỗi hệ thống kết nối dữ liệu: {e}"

# --- LUỒNG CHÍNH CỦA APP ---
if user_email:
    is_allowed, status = check_access(user_email)
    
    if is_allowed:
        st.success(f"✅ Đã xác thực! Gói Premium của bạn còn hạn đến: {status.strftime('%d/%m/%Y')}")
        
        st.title("🏦 HỘI ĐỒNG CỐ VẤN ĐẦU TƯ")
        st.markdown("### Phân tích cổ phiếu đa chiều từ các chuyên gia")

        user_query = st.text_area("Nhập mã cổ phiếu hoặc yêu cầu (VD: Phân tích mã HPG hoặc So sánh MBB vs VCB):", 
                                  placeholder="Nhập tại đây...", height=100)

        if st.button("🚀 BẮT ĐẦU PHÂN TÍCH"):
            if not api_key:
                st.warning("Vui lòng nhập API Key ở thanh bên trái để kích hoạt AI!")
            elif not user_query:
                st.warning("Vui lòng nhập nội dung cần phân tích!")
            else:
                try:
                    genai.configure(api_key=api_key)
                    model = genai.GenerativeModel('gemini-1.5-flash', system_instruction=MASTER_PROMPT)
                    
                    with st.spinner('CIO đang hội ý cùng các chuyên gia...'):
                        response = model.generate_content(user_query)
                        st.divider()
                        st.markdown(response.text)
                        
                except Exception as e:
                    st.error(f"Lỗi AI: {e}")
    else:
        st.error(status)
else:
    st.title("🏦 Chào mừng đến với Hội Đồng Cố Vấn")
    st.info("Vui lòng nhập Email ở thanh bên trái để truy cập hệ thống phân tích.")

# --- CHÂN TRANG ---
st.markdown("---")
st.caption("© 2026 Hội Đồng Cố Vấn Chiến Lược - Hệ thống phân tích độc lập.")