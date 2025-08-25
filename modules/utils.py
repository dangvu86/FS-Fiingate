# modules/utils.py
import streamlit as st
import os
import tempfile
import zipfile
import gdown

def download_from_gdrive(url):
    """Download file từ Google Drive URL"""
    try:
        file_id = None
        if '/file/d/' in url:
            file_id = url.split('/file/d/')[1].split('/')[0]
        elif 'id=' in url:
            file_id = url.split('id=')[1].split('&')[0]
        
        if not file_id:
            st.error("Không thể trích xuất ID file từ URL")
            return None
        
        download_url = f"https://drive.google.com/uc?id={file_id}"
        
        with tempfile.NamedTemporaryFile(delete=False, suffix='.zip') as tmp_file:
            gdown.download(download_url, tmp_file.name, quiet=False)
            return tmp_file.name
            
    except Exception as e:
        st.error(f"Lỗi khi download file: {str(e)}")
        return None

def extract_zip(zip_path):
    """Giải nén file zip và trả về danh sách file HTML"""
    html_files = []
    try:
        with tempfile.TemporaryDirectory() as tmp_dir:
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                zip_ref.extractall(tmp_dir)
            
            for root, dirs, files in os.walk(tmp_dir):
                for file in files:
                    if file.endswith(('.html', '.htm')):
                        file_path = os.path.join(root, file)
                        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                            content = f.read()
                            html_files.append({
                                'filename': file,
                                'content': content
                            })
    except Exception as e:
        st.error(f"Lỗi khi giải nén file: {str(e)}")
    
    return html_files