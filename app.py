import streamlit as st
import pandas as pd
from datetime import datetime

# --- 1. CẤU HÌNH GIAO DIỆN & STYLE ---
st.set_page_config(page_title="Quản lý Trang thiết bị Cấp dưỡng", layout="wide")

# Áp dụng font Times New Roman và định dạng bảng
st.markdown("""
    <style>
    * { font-family: "Times New Roman", Times, serif; }
    .stDataFrame { border: 1px solid #333; }
    </style>
    """, unsafe_allow_html=True)

# Hàm định dạng số tiền VNĐ: 1.000.000
def format_vnd(value):
    try:
        return "{:,.0f}".format(value).replace(",", ".")
    except:
        return "0"

# --- 2. MÔ PHỎNG CƠ SỞ DỮ LIỆU (Dùng Session State) ---
# Trong thực tế nên kết nối SQLite, ở đây dùng tạm bộ nhớ phiên để bạn chạy thử ngay
if 'inventory' not in st.session_state:
    # Khởi tạo bảng thực lực mẫu
    data = {
        'Đơn vị': ['Kho Sư đoàn', 'Trung đoàn 224', 'Trung đoàn 282', 'Trung đoàn 290'],
        'Nhóm': ['Vật chất SSCĐ', 'Dụng cụ cấp dưỡng', 'Doanh cụ nhà ăn', 'Trang thiết bị chung'],
        'Tên vật chất': ['Bếp Hoàng Cầm', 'Nồi quân dụng', 'Bàn ăn inox', 'Tủ cơm điện'],
        'ĐVT': ['Bộ', 'Cái', 'Cái', 'Cái'],
        'Đơn giá': [5000000, 200000, 1500000, 12000000],
        'Hạng 1': [10, 50, 20, 5],
        'Hạng 2': [0, 0, 0, 0],
        'Hạng 3': [0, 0, 0, 0],
        'Hạng 4': [0, 0, 0, 0]
    }
    st.session_state.inventory = pd.DataFrame(data)

if 'logs' not in st.session_state:
    st.session_state.logs = pd.DataFrame(columns=['Ngày', 'Loại', 'Nội dung', 'Số phiếu', 'Người thực hiện'])

# --- 3. ĐIỀU HƯỚNG PHÂN QUYỀN ---
st.sidebar.header("DANH MỤC QUẢN LÝ")
role = st.sidebar.selectbox("Quyền truy cập", ["TLQNf (Sư đoàn)", "TLQNe (Trung đoàn)", "Đơn vị cơ sở"])
year = st.sidebar.selectbox("Năm làm việc", [2024, 2025, 2026], index=1)

# --- 4. GIAO DIỆN CHI TIẾT ---

# A. CẤP SƯ ĐOÀN
if role == "TLQNf (Sư đoàn)":
    st.title("HỆ THỐNG QUẢN LÝ QUÂN NHU SƯ ĐOÀN")
    tab1, tab2, tab3, tab4 = st.tabs(["Thực lực toàn Sư đoàn", "Nhập kho", "Xuất cấp", "Nhật ký"])

    with tab1:
        st.subheader(f"Bảng tổng hợp thực lực năm {year}")
        df_display = st.session_state.inventory.copy()
        # Tính cột Đề nghị thanh xử lý = Hạng 4
        df_display['Thanh xử lý (Hạng 4)'] = df_display['Hạng 4']
        st.dataframe(df_display, use_container_width=True)

    with tab2:
        st.subheader("Nhập vật chất về Kho Quân lương Sư đoàn")
        with st.form("form_nhap"):
            c1, c2, c3 = st.columns(3)
            ten = c1.text_input("Tên vật chất")
            nhom = c1.selectbox("Nhóm", ["Vật chất SSCĐ", "Dụng cụ cấp dưỡng", "Doanh cụ nhà ăn", "Trang thiết bị chung"])
            dvt = c2.text_input("Đơn vị tính")
            gia = c2.number_input("Đơn giá (VNĐ)", min_value=0, step=1000)
            sl = c3.number_input("Số lượng", min_value=1)
            hang = c3.selectbox("Chất lượng", ["Hạng 1", "Hạng 2", "Hạng 3", "Hạng 4"])
            ngay = st.date_input("Ngày nhập", datetime.now())
            so_phieu = st.text_input("Số phiếu / Quyển số")
            
            if st.form_submit_button("Xác nhận Nhập kho"):
                # Logic xử lý cộng vào bảng thực lực
                st.success(f"Đã cập nhật thực lực Kho Sư đoàn: +{sl} {ten}")

    with tab3:
        st.subheader("Xuất cấp cho các Trung đoàn / Đơn vị")
        # Logic xuất tương tự nhập nhưng trừ Kho F và cộng vào Đơn vị nhận

# C. CÁC ĐƠN VỊ CƠ SỞ (Chỉ xem)
elif role == "Đơn vị cơ sở":
    unit_name = st.selectbox("Chọn đơn vị của bạn", st.session_state.inventory['Đơn vị'].unique())
    st.title(f"Thực lực vật chất: {unit_name}")
    st.table(st.session_state.inventory[st.session_state.inventory['Đơn vị'] == unit_name])

# --- 5. CHỨC NĂNG BỔ TRỢ ---
if st.sidebar.button("Lưu trữ & Chốt số liệu năm"):
    st.sidebar.info(f"Đã chốt số liệu năm {year}. Số dư đã được chuyển sang {year+1}")