# app.py
import streamlit as st
import os
from datetime import datetime
import pandas as pd

# Import các hàm từ các modules đã tách
from modules.utils import download_from_gdrive, extract_zip
from modules.data_processing import clean_html_content
from modules.ui_components import create_financial_charts, create_styled_html_table

# Cấu hình trang và CSS
st.set_page_config(page_title="Báo Cáo Tài Chính", page_icon="📊", layout="wide")
st.markdown("""
    <style>
    /* Import font Manrope */
    @import url('https://fonts.googleapis.com/css2?family=Manrope:wght@300;400;500;600;700;800&display=swap');
    
    /* Background gradient từ hình ảnh */
    .stApp {
        background: linear-gradient(135deg, #08C179 0%, #0C4130 50%, #12654A 100%);
        background-attachment: fixed;
        font-family: 'Manrope', sans-serif;
    }
    
    /* Main content với glass effect */
    .main {
        padding: 1rem 2rem;
        background: rgba(255, 255, 255, 0.95);
        border-radius: 20px;
        margin: 20px;
        backdrop-filter: blur(15px);
        box-shadow: 0 8px 32px rgba(12, 65, 48, 0.3);
        border: 1px solid rgba(255, 255, 255, 0.2);
        font-family: 'Manrope', sans-serif;
    }
    
    /* Sidebar background */
    .css-1d391kg {
        background: linear-gradient(180deg, #0C4130 0%, #12654A 100%);
    }
    
    /* Title styling với font Manrope */
    .stTitle, h1, h2, h3 {
        color: #0C4130;
        font-family: 'Manrope', sans-serif;
        font-weight: 700;
        text-shadow: 2px 2px 4px rgba(12, 65, 48, 0.1);
    }
    
    /* Button chính với primary color */
    .stButton>button {
        width: 100%;
        background: linear-gradient(45deg, #08C179, #0C4130);
        color: #FFFFFF;
        border: none;
        border-radius: 12px;
        padding: 0.7rem 1.5rem;
        font-weight: 600;
        font-size: 16px;
        font-family: 'Manrope', sans-serif;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(8, 193, 121, 0.3);
    }
    .stButton>button:hover {
        background: linear-gradient(45deg, #0C4130, #08C179);
        transform: translateY(-3px);
        box-shadow: 0 6px 20px rgba(8, 193, 121, 0.4);
    }
    
    /* Metric cards với màu accent */
    .metric-card {
        background: linear-gradient(135deg, #014ABD 0%, #08C179 100%);
        color: #FFFFFF;
        padding: 25px;
        border-radius: 15px;
        margin: 15px 0;
        box-shadow: 0 8px 25px rgba(1, 74, 189, 0.3);
        border: 1px solid rgba(255, 255, 255, 0.2);
        font-family: 'Manrope', sans-serif;
        font-weight: 500;
    }
    
    /* Success boxes */
    .success-box {
        background: linear-gradient(135deg, #08C179, #0C4130);
        color: #FFFFFF;
        border: none;
        border-radius: 12px;
        padding: 20px;
        margin: 15px 0;
        box-shadow: 0 6px 20px rgba(8, 193, 121, 0.3);
        font-family: 'Manrope', sans-serif;
    }
    
    /* Warning boxes */
    .warning-box {
        background: linear-gradient(135deg, #FFC000, #FF671B);
        color: #000000;
        border: none;
        border-radius: 12px;
        padding: 20px;
        margin: 15px 0;
        box-shadow: 0 6px 20px rgba(255, 192, 0, 0.3);
        font-family: 'Manrope', sans-serif;
        font-weight: 600;
    }
    
    /* Tabs với primary colors */
    .stTabs [data-baseweb="tab-list"] {
        gap: 10px;
        background: transparent;
        margin-bottom: 20px;
    }
    .stTabs [data-baseweb="tab"] {
        height: 30px;
        background: linear-gradient(135deg, #0C4130 0%, #12654A 100%);
        color: #FFFFFF !important;
        border-radius: 15px 15px 0 0;
        font-weight: 700;
        font-size: 16px;
        font-family: 'Manrope', sans-serif;
        text-transform: uppercase;
        letter-spacing: 1px;
        border: none;
        box-shadow: 0 6px 20px rgba(12, 65, 48, 0.4);
        transition: all 0.3s ease;
    }
    .stTabs [data-baseweb="tab"]:hover {
        background: linear-gradient(135deg, #08C179 0%, #0C4130 100%);
        transform: translateY(-3px);
        box-shadow: 0 8px 25px rgba(8, 193, 121, 0.5);
    }
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #08C179 0%, #0C4130 100%);
        box-shadow: 0 8px 25px rgba(8, 193, 121, 0.6);
        transform: translateY(-2px);
    }
    
    /* Table container */
    .stExpander {
        background: rgba(255, 255, 255, 0.95);
        border-radius: 15px;
        border: 1px solid rgba(12, 65, 48, 0.2);
        box-shadow: 0 4px 15px rgba(12, 65, 48, 0.1);
    }
    
    /* Input fields */
    .stTextInput>div>div>input {
        background: rgba(255, 255, 255, 0.9);
        border: 2px solid #08C179;
        border-radius: 10px;
        color: #0C4130;
        font-family: 'Manrope', sans-serif;
    }
    .stTextInput>div>div>input:focus {
        border-color: #0C4130;
        box-shadow: 0 0 10px rgba(8, 193, 121, 0.3);
    }
    
    /* Download button với accent color */
    .stDownloadButton>button {
        background: linear-gradient(45deg, #FF671B, #FFC000);
        color: #000000;
        border: none;
        border-radius: 10px;
        padding: 0.5rem 1rem;
        font-weight: 600;
        font-family: 'Manrope', sans-serif;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(255, 103, 27, 0.3);
    }
    .stDownloadButton>button:hover {
        background: linear-gradient(45deg, #FFC000, #FF671B);
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(255, 103, 27, 0.4);
    }
    
    /* Special button với purple accent */
    .stButton.purple>button {
        background: linear-gradient(45deg, #7030A0, #FF0066);
        color: #FFFFFF;
    }
    
    /* Spinner với primary color */
    .stSpinner {
        color: #08C179;
    }
    
    /* Alert boxes */
    .stAlert {
        border-radius: 12px;
        border: none;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
        font-family: 'Manrope', sans-serif;
    }
    
    /* Info box với blue accent */
    .stInfo {
        background: linear-gradient(135deg, #014ABD, #08C179);
        color: #FFFFFF;
        border: none;
        border-radius: 12px;
        font-family: 'Manrope', sans-serif;
    }
    
    /* Error box */
    .stError {
        background: linear-gradient(135deg, #FF0066, #FF671B);
        color: #FFFFFF;
        border: none;
        border-radius: 12px;
    }
    
    /* Text và typography */
    body, .stMarkdown, .stText {
        font-family: 'Manrope', sans-serif;
        color: #000000;
    }
    
    /* Dataframe styling */
    .dataframe {
        font-size: 12px;
        font-family: 'Manrope', sans-serif;
        background: rgba(255, 255, 255, 0.95);
        border-radius: 10px;
    }
    
    /* Plotly charts container */
    .js-plotly-plot {
        background: rgba(255, 255, 255, 0.95);
        border-radius: 15px;
        padding: 10px;
        box-shadow: 0 4px 15px rgba(12, 65, 48, 0.1);
        border: 1px solid rgba(12, 65, 48, 0.1);
    }
    
    /* Checkbox và radio buttons */
    .stCheckbox, .stRadio {
        font-family: 'Manrope', sans-serif;
    }
    
    /* Selectbox */
    .stSelectbox {
        font-family: 'Manrope', sans-serif;
    }
    </style>
    """, unsafe_allow_html=True)
# Tiêu đề
st.title("📊 FS Fiingate")
st.markdown("---")

# Logic chính của ứng dụng
gdrive_url = "https://drive.google.com/file/d/1A0yeEBAvLkX64PlatHboPAHhHVIcJICw/view?usp=drive_link"


if gdrive_url:
    with st.spinner("Đang tải file từ Google Drive..."):
        zip_path = download_from_gdrive(gdrive_url)
    
    if zip_path:
                
        with st.spinner("Đang giải nén và xử lý file HTML..."):
            html_files = extract_zip(zip_path)
        
        if html_files:
                        
            tabs = st.tabs([f"📄 {file['filename'].replace('.html', '').replace('.htm', '').upper()}" for file in html_files])
            
            for idx, (tab, file_data) in enumerate(zip(tabs, html_files)):
                with tab:
                    
                    
                    dataframes, _ = clean_html_content(file_data['content'])
                    
                    if dataframes:
                        for i, df in enumerate(dataframes):
                            with st.expander(f"", expanded=True):
                                try:
                                    # Sử dụng hàm đã import để tạo bảng
                                    html_table = create_styled_html_table(df)
                                    st.markdown(html_table, unsafe_allow_html=True)
                                    
                                    # Sử dụng hàm đã import để vẽ biểu đồ
                                    create_financial_charts(df)
                                    
                                    # Nút tải xuống
                                    csv = df.to_csv(index=False).encode('utf-8')
                                    st.download_button(
                                        label=f"📥 Tải xuống CSV",
                                        data=csv,
                                        file_name=f"{file_data['filename'].replace('.html', '')}_{i+1}.csv",
                                        mime="text/csv",
                                        key=f"download_{idx}_{i}"
                                    )
                                except Exception as e:
                                    st.error(f"Lỗi khi hiển thị bảng: {e}")
                    else:
                        st.warning("Không thể trích xuất dữ liệu từ file này")
        
        if zip_path and os.path.exists(zip_path):
            os.unlink(zip_path)
else:
    st.info("👆 Vui lòng nhập URL Google Drive để bắt đầu xử lý tự động.")
    # Phần hướng dẫn và demo có thể đặt ở đây nếu muốn