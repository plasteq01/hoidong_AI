import streamlit as st
import google.generativeai as genai
import pandas as pd
from datetime import datetime

# --- C?U HÌNH H? TH?NG ---
# Thay link Google Sheet c?a anh vào dây (nh? duôi /export?format=csv)
GOOGLE_SHEET_URL = "https://docs.google.com/spreadsheets/d/ID_CUA_ANH/export?format=csv"

st.set_page_config(page_title="H?i Ð?ng C? V?n Ð?u Tu AI", layout="wide")

# --- PH?N H?N: MASTER PROMPT ---
MASTER_PROMPT = """
B?n là "H?i d?ng c? v?n d?u tu". Nhi?m v? c?a b?n là dóng vai CIO di?u ph?i 5 chuyên gia:
1. Chuyên gia Dòng ti?n: Phân tích tin t?c, tâm lý th? tru?ng, dòng ti?n ngành.
2. Chuyên gia Tài chính: Phân tích báo cáo tài chính, d?nh giá P/E, ROE, n?.
3. Trader K? thu?t: Phân tích bi?u d?, xu hu?ng, di?m mua/bán (Bull/Base/Bear).
4. Qu?n tr? r?i ro: Ðua ra t? tr?ng v?n, stop loss, k?ch b?n x?u.
5. Chi?n lu?c gia t?ng h?p: K?t lu?n cu?i cùng: BUY / WATCH / AVOID.

Yêu c?u: Trình bày chuyên nghi?p, dùng b?ng s? li?u Markdown, phân tích sâu s?c.
"""

# --- GIAO DI?N THANH BÊN (SIDEBAR) ---
with st.sidebar:
    st.header("?? ÐANG NH?P")
    user_email = st.text_input("Nh?p Email dã dang ký:")
    
    st.divider()
    st.info("Luu ý: H? th?ng ch? dành cho thành viên Premium.")
    
    # Ô nh?p API Key (Ð? anh ti?t ki?m chi phí, khách t? dùng key c?a h? ho?c anh dán s?n)
    api_key = st.text_input("Gemini API Key:", type="password", help="L?y t?i: aistudio.google.com")

# --- HÀM KI?M TRA QUY?N TRUY C?P ---
def check_access(email):
    try:
        df = pd.read_csv(GOOGLE_SHEET_URL)
        # Chu?n hóa d? li?u
        df['email'] = df['email'].str.strip().str.lower()
        search_email = email.strip().lower()
        
        user_data = df[df['email'] == search_email]
        
        if not user_data.empty:
            expiry_str = str(user_data.iloc[0]['expiry_date'])
            expiry_date = datetime.strptime(expiry_str, "%Y-%m-%d")
            
            if datetime.now() <= expiry_date:
                return True, expiry_date
            else:
                return False, "Tài kho?n c?a b?n dã h?t h?n 1 tháng."
        return False, "Email này chua du?c dang ký Premium."
    except Exception as e:
        return False, f"L?i h? th?ng k?t n?i d? li?u: {e}"

# --- LU?NG CHÍNH C?A APP ---
if user_email:
    is_allowed, status = check_access(user_email)
    
    if is_allowed:
        st.success(f"? Ðã xác th?c! Gói Premium c?a b?n còn h?n d?n: {status.strftime('%d/%m/%Y')}")
        
        st.title("?? H?I Ð?NG C? V?N Ð?U TU")
        st.markdown("### Phân tích c? phi?u da chi?u t? các chuyên gia")

        user_query = st.text_area("Nh?p mã c? phi?u ho?c yêu c?u (VD: Phân tích mã HPG ho?c So sánh MBB vs VCB):", 
                                  placeholder="Nh?p t?i dây...", height=100)

        if st.button("?? B?T Ð?U PHÂN TÍCH"):
            if not api_key:
                st.warning("Vui lòng nh?p API Key ? thanh bên trái d? kích ho?t AI!")
            elif not user_query:
                st.warning("Vui lòng nh?p n?i dung c?n phân tích!")
            else:
                try:
                    genai.configure(api_key=api_key)
                    model = genai.GenerativeModel('gemini-1.5-flash', system_instruction=MASTER_PROMPT)
                    
                    with st.spinner('CIO dang h?i ý cùng các chuyên gia...'):
                        response = model.generate_content(user_query)
                        st.divider()
                        st.markdown(response.text)
                        
                except Exception as e:
                    st.error(f"L?i AI: {e}")
    else:
        st.error(status)
else:
    st.title("?? Chào m?ng d?n v?i H?i Ð?ng C? V?n")
    st.info("Vui lòng nh?p Email ? thanh bên trái d? truy c?p h? th?ng phân tích.")

# --- CHÂN TRANG ---
st.markdown("---")
st.caption("© 2026 H?i Ð?ng C? V?n Chi?n Lu?c - H? th?ng phân tích d?c l?p.")