# modules/data_processing.py
import streamlit as st
import pandas as pd
from bs4 import BeautifulSoup
import re
import io

# --- Các hàm xử lý data con ---
def _clean_column_headers(df: pd.DataFrame) -> pd.DataFrame:
    """
    (ĐÃ CẬP NHẬT) Làm sạch tiêu đề cột, xử lý cả cột ngày tháng và cột đầu tiên.
    """
    cleaned_columns = []
    date_pattern = r'\d{1,2}-\w{3}-\d{4}'  # Mẫu để tìm dd-mon-yyyy

    for col in df.columns:
        col_str = str(col)
        match = re.search(date_pattern, col_str)
        
        if match:
            # Nếu tìm thấy ngày tháng, lấy nó làm tên cột
            cleaned_columns.append(match.group(0))
        # --- ĐOẠN CODE SỬA LỖI ---
        # Thêm điều kiện để xử lý riêng cột đầu tiên
        elif 'Fiscal Year End' in col_str:
            cleaned_columns.append('Fiscal Year End')
        # --- KẾT THÚC ĐOẠN SỬA LỖI ---
        else:
            # Nếu không, giữ lại tên cột gốc
            cleaned_columns.append(col_str)
    
    df.columns = cleaned_columns
    return df

def process_fiingate_table(table_html):
    """Xử lý bảng HTML từ FiinGate với cấu trúc đặc biệt"""
    try:
        soup = BeautifulSoup(str(table_html), 'html.parser')
        rows = soup.find_all('tr')
        if not rows: return None
            
        data = []
        max_cols = 0
        for row in rows:
            if 'Legal Regulation' in row.get_text(strip=True): continue
            
            cells = row.find_all(['th', 'td'])
            if cells:
                row_data = [cell.get_text(strip=True) for cell in cells]
                data.append(row_data)
                max_cols = max(max_cols, len(row_data))
        
        if not data: return None
        for row in data:
            while len(row) < max_cols: row.append('')
            
        df = pd.DataFrame(data)
        
        if len(df) > 0:
            first_row = df.iloc[0].astype(str)
            if any('31-Dec' in str(x) or '30-Jun' in str(x) for x in first_row):
                df.columns = [col.strip() if col else f'Column_{i+1}' for i, col in enumerate(first_row)]
                df = df[1:].reset_index(drop=True)
            else:
                df.columns = [f'Column_{i+1}' for i in range(len(df.columns))]
        
        return df
    except Exception as e:
        st.warning(f"Lỗi khi xử lý bảng FiinGate: {str(e)}")
        return None

def add_financial_calculations(df, numeric_df):
    """Thêm các dòng tính toán growth và margin vào cuối bảng"""
    try:
        # Kiểm tra xem có phải Income Statement không
        df_text = df.to_string().lower()
        if not any(keyword in df_text for keyword in ['net revenue', 'doanh thu', 'gross profit', 'lợi nhuận', 'net profit']):
            return df
        
        # Tìm các dòng quan trọng
        net_revenue_idx = None
        gross_profit_idx = None
        net_profit_idx = None
        
        for idx in range(len(df)):
            first_cell = str(df.iloc[idx, 0]).lower()
            if 'net revenue' in first_cell and 'growth' not in first_cell:
                net_revenue_idx = idx
            elif 'gross profit' in first_cell and 'growth' not in first_cell:
                gross_profit_idx = idx
            elif 'net profit' in first_cell and 'after tax' in first_cell:
                net_profit_idx = idx
        
        if net_revenue_idx is None or gross_profit_idx is None or net_profit_idx is None:
            return df
        
        # Tạo các dòng mới
        new_rows = []
                       
        # 1. Net Revenue Growth
        growth_row = ['Net Revenue Growth']
        for col_idx in range(1, len(df.columns)):
            if col_idx == 1:
                growth_row.append('-')  # Năm đầu không có growth
            else:
                try:
                    current = numeric_df.iloc[net_revenue_idx, col_idx]
                    previous = numeric_df.iloc[net_revenue_idx, col_idx - 1]
                    
                    if pd.notna(current) and pd.notna(previous):
                        if previous == 0:
                            growth_row.append('N/A')
                        else:
                            growth = ((current - previous) / abs(previous)) * 100
                            growth_row.append(f"{growth:.1f}%")
                    else:
                        growth_row.append('-')
                except:
                    growth_row.append('-')
        new_rows.append(growth_row)
        
        # 2. Gross Profit Growth với logic đặc biệt
        growth_row = ['Gross Profit Growth']
        for col_idx in range(1, len(df.columns)):
            if col_idx == 1:
                growth_row.append('-')
            else:
                try:
                    current = numeric_df.iloc[gross_profit_idx, col_idx]
                    previous = numeric_df.iloc[gross_profit_idx, col_idx - 1]
                    
                    if pd.notna(current) and pd.notna(previous):
                        # Logic đặc biệt cho lỗ/lời
                        if previous < 0 and current > 0:
                            growth_row.append('LTP')  # Loss to Profit
                        elif previous > 0 and current < 0:
                            growth_row.append('PTL')  # Profit to Loss
                        elif previous < 0 and current < 0:
                            growth_row.append('Loss')  # Both Loss
                        elif previous == 0:
                            growth_row.append('N/A')
                        else:
                            growth = ((current - previous) / abs(previous)) * 100
                            growth_row.append(f"{growth:.1f}%")
                    else:
                        growth_row.append('-')
                except:
                    growth_row.append('-')
        new_rows.append(growth_row)
        
        # 3. Net Profit Growth với logic đặc biệt
        growth_row = ['Net Profit Growth']
        for col_idx in range(1, len(df.columns)):
            if col_idx == 1:
                growth_row.append('-')
            else:
                try:
                    current = numeric_df.iloc[net_profit_idx, col_idx]
                    previous = numeric_df.iloc[net_profit_idx, col_idx - 1]
                    
                    if pd.notna(current) and pd.notna(previous):
                        # Logic đặc biệt cho lỗ/lời
                        if previous < 0 and current > 0:
                            growth_row.append('LTP')  # Loss to Profit
                        elif previous > 0 and current < 0:
                            growth_row.append('PTL')  # Profit to Loss
                        elif previous < 0 and current < 0:
                            growth_row.append('Loss')  # Both Loss
                        elif previous == 0:
                            growth_row.append('N/A')
                        else:
                            growth = ((current - previous) / abs(previous)) * 100
                            growth_row.append(f"{growth:.1f}%")
                    else:
                        growth_row.append('-')
                except:
                    growth_row.append('-')
        new_rows.append(growth_row)
        
        # 4. Gross Margin
        margin_row = ['Gross Margin']
        for col_idx in range(1, len(df.columns)):
            try:
                gross_profit = numeric_df.iloc[gross_profit_idx, col_idx]
                net_revenue = numeric_df.iloc[net_revenue_idx, col_idx]
                
                if pd.notna(gross_profit) and pd.notna(net_revenue) and net_revenue != 0:
                    margin = (gross_profit / net_revenue) * 100
                    margin_row.append(f"{margin:.2f}%")
                else:
                    margin_row.append('-')
            except:
                margin_row.append('-')
        new_rows.append(margin_row)
        
        # 5. Net Margin
        margin_row = ['Net Margin']
        for col_idx in range(1, len(df.columns)):
            try:
                net_profit = numeric_df.iloc[net_profit_idx, col_idx]
                net_revenue = numeric_df.iloc[net_revenue_idx, col_idx]
                
                if pd.notna(net_profit) and pd.notna(net_revenue) and net_revenue != 0:
                    margin = (net_profit / net_revenue) * 100
                    margin_row.append(f"{margin:.2f}%")
                else:
                    margin_row.append('-')
            except:
                margin_row.append('-')
        new_rows.append(margin_row)
        
        # Thêm các dòng mới vào DataFrame
        for row in new_rows:
            df.loc[len(df)] = row
        
        return df
        
    except Exception as e:
        st.warning(f"Không thể thêm các chỉ số tài chính: {str(e)}")
        return df

def clean_financial_dataframe(df):
    """(ĐÃ CẬP NHẬT) Làm sạch DataFrame, gọi hàm làm sạch header ở đầu."""
    if df is None or df.empty:
        return None, None

    # BƯỚC 1: LÀM SẠCH HEADER NGAY TỪ ĐẦU
    df = _clean_column_headers(df)
        
    # Loại bỏ các hàng hoàn toàn trống
    df = df.dropna(how='all')
    
    # Xử lý từng hàng
    rows_to_keep = []
    for idx in range(len(df)):
        row = df.iloc[idx].copy()
        
        # Kiểm tra toàn bộ hàng có chứa Legal Regulation không
        row_text = ' '.join([str(cell) for cell in row])
        if 'Legal Regulation' in row_text:
            continue  # Bỏ qua toàn bộ hàng này
        
        first_cell = str(row.iloc[0]) if len(row) > 0 else ""
        
        # Xử lý hàng Fiscal Year End
        if 'Fiscal Year' in first_cell:
            row.iloc[0] = 'Fiscal Year End'
            
        # Xử lý hàng Audit Status và các text duplicate
        if 'Audit' in first_cell:
            row.iloc[0] = 'Audit Status'
        
        # Xử lý duplicate text trong tất cả các ô (không chỉ Audited)
        for j in range(len(row)):
            cell_val = str(row.iloc[j])
            
            # Phát hiện và xử lý duplicate bằng cách tìm pattern lặp
            if len(cell_val) > 2:
                # Kiểm tra xem có phải text bị duplicate không
                half_len = len(cell_val) // 2
                if len(cell_val) % 2 == 0 and cell_val[:half_len] == cell_val[half_len:]:
                    # Text bị duplicate hoàn toàn
                    row.iloc[j] = cell_val[:half_len]
                # Xử lý các trường hợp duplicate không hoàn hảo
                elif 'AuditedAudited' in cell_val:
                    row.iloc[j] = 'Audited'
                elif 'UnauditedUnaudited' in cell_val:
                    row.iloc[j] = 'Unaudited'
        
        rows_to_keep.append(row)
    
    # Tạo DataFrame mới từ các hàng đã xử lý
    if rows_to_keep:
        df = pd.DataFrame(rows_to_keep).reset_index(drop=True)
    else:
        return pd.DataFrame()
    
    # Lưu giá trị số thực để tính toán sau
    numeric_df = df.copy()
    
    # Xử lý format số cho các cột từ cột thứ 2 trở đi
    for col_idx in range(1, len(df.columns)):
        for row_idx in range(len(df)):
            try:
                val = df.iloc[row_idx, col_idx]
                
                # Xử lý các giá trị đặc biệt
                if pd.isna(val) or str(val).upper() == 'N/A' or str(val) == '-' or str(val).upper() == 'NAN':
                    df.iloc[row_idx, col_idx] = ''
                    numeric_df.iloc[row_idx, col_idx] = None
                    continue
                
                # Kiểm tra nếu là string
                if isinstance(val, str):
                    # Bỏ qua các giá trị text như "Audited", dates, etc.
                    if any(x in val for x in ['Audited', 'Dec', 'Jun', 'Sep', 'Mar']):
                        numeric_df.iloc[row_idx, col_idx] = None
                        continue
                        
                    # Xử lý số
                    cleaned_val = val.strip()
                    
                    # Xử lý số âm trong ngoặc
                    is_negative = False
                    if cleaned_val.startswith('(') and cleaned_val.endswith(')'):
                        is_negative = True
                        cleaned_val = cleaned_val[1:-1]
                    
                    # Loại bỏ các ký tự không phải số (giữ lại dấu chấm thập phân)
                    cleaned_val = re.sub(r'[^\d.-]', '', cleaned_val)
                    
                    if cleaned_val and cleaned_val not in ['', '-', '.']:
                        try:
                            numeric_val = float(cleaned_val)
                            if is_negative:
                                numeric_val = -numeric_val
                            
                            # Lưu giá trị số thực
                            numeric_df.iloc[row_idx, col_idx] = numeric_val
                            
                            # Format với dấu phân cách nghìn cho hiển thị
                            if numeric_val == 0:
                                df.iloc[row_idx, col_idx] = '0'
                            else:
                                # Format số với dấu phẩy phân cách nghìn
                                if numeric_val < 0:
                                    df.iloc[row_idx, col_idx] = f"({abs(numeric_val):,.0f})"
                                else:
                                    df.iloc[row_idx, col_idx] = f"{numeric_val:,.0f}"
                        except:
                            numeric_df.iloc[row_idx, col_idx] = None
                            pass
                            
            except Exception:
                continue
    
    # Đặt lại tên cột và xử lý duplicate column names
    if len(df.columns) > 0:
        new_columns = []
        empty_col_count = 0
        
        for i, col in enumerate(df.columns):
            if pd.isna(col) or str(col).strip() == '' or (isinstance(col, str) and col.startswith('Col_')):
                # Tạo tên cột duy nhất cho cột trống
                new_columns.append(f'Column_{i+1}')
                empty_col_count += 1
            else:
                # Giữ nguyên tên cột có dữ liệu
                col_name = str(col).strip()
                # Đảm bảo không có duplicate
                if col_name in new_columns:
                    new_columns.append(f'{col_name}_{i}')
                else:
                    new_columns.append(col_name)
        
        df.columns = new_columns
        numeric_df.columns = new_columns
    
    # Thêm các dòng tính toán tài chính nếu là Income Statement
    df = add_financial_calculations(df, numeric_df)
    
    return df
        
    

# --- Hàm xử lý chính ---

def clean_html_content(html_content):
    """Làm sạch và trích xuất dữ liệu từ HTML"""
    try:
        soup = BeautifulSoup(html_content, 'html.parser')
        for script in soup(["script", "style"]):
            script.decompose()
        
        tables = soup.find_all('table')
        if not tables:
            return None, [line.strip() for line in soup.get_text().split('\n') if line.strip()]

        dataframes = []
        for table in tables:
            df = None
            try:
                df_list = pd.read_html(str(table))
                if df_list: df = df_list[0]
            except:
                df = process_fiingate_table(table)
            
            if df is not None and not df.empty:
                df_cleaned = clean_financial_dataframe(df) # Gọi hàm clean
                if len(df_cleaned.columns) >= 3 and len(df_cleaned) >= 5:
                    dataframes.append(df_cleaned)
        
        return dataframes, None
    except Exception as e:
        st.error(f"Lỗi khi xử lý HTML: {str(e)}")
        return None, None