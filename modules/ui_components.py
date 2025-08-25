# modules/ui_components.py
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import re



def create_styled_table(df):
    """Tạo HTML table với Dragon Capital style"""
    try:
        html = '<table style="width: 100%; border-collapse: collapse; font-size: 13px; box-shadow: 0 2px 8px rgba(0,0,0,0.1); font-family: \'Manrope\', sans-serif;">'
        
        # Header với Dragon Capital colors
        html += '<thead><tr>'
        for col in df.columns:
            html += f'<th style="background: linear-gradient(135deg, #0C4130 0%, #08C179 100%); color: white; padding: 12px 8px; text-align: center; border: 1px solid rgba(255,255,255,0.1); font-weight: 600; font-size: 12px;">{col}</th>'
        html += '</tr></thead>'
        
        # Body
        html += '<tbody>'
        for row_idx in range(len(df)):
            html += '<tr>'
            first_cell = str(df.iloc[row_idx, 0])
            
            # Phân loại các dòng đặc biệt
            is_special_row = ('Fiscal Year' in first_cell or 'Audit' in first_cell)
            is_separator = '=' in first_cell
            is_calculation = any(x in first_cell for x in ['Growth', 'Margin'])
            
            for col_idx in range(len(df.columns)):
                val = df.iloc[row_idx, col_idx]
                display_val = '' if pd.isna(val) or val == '' else str(val)
                
                # Xác định style cho từng loại cell
                if is_separator:
                    style = 'text-align: center; padding: 4px 8px; border: 1px solid #ddd; font-weight: bold; background-color: #f0f0f0; font-size: 11px;'
                elif is_calculation:
                    if col_idx == 0:
                        style = 'text-align: left; padding: 8px; border: 1px solid #ddd; font-weight: 600; background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%); color: #0C4130;'
                    else:
                        if display_val in ['LTP', 'PTL', 'Loss']:
                            if display_val == 'LTP':
                                style = 'text-align: center; padding: 8px; border: 1px solid #ddd; font-weight: 600; color: #08C179; background-color: #f8f9fa;'
                            elif display_val == 'PTL':
                                style = 'text-align: center; padding: 8px; border: 1px solid #ddd; font-weight: 600; color: #FF671B; background-color: #f8f9fa;'
                            else:  # Loss
                                style = 'text-align: center; padding: 8px; border: 1px solid #ddd; font-weight: 600; color: #d63031; background-color: #f8f9fa;'
                        else:
                            style = 'text-align: right; padding: 8px; border: 1px solid #ddd; font-weight: 500; background-color: #f8f9fa;'
                elif is_special_row:
                    style = 'text-align: center; padding: 8px; border: 1px solid #ddd; background: linear-gradient(135deg, #f1f3f4 0%, #e8eaed 100%);'
                elif col_idx == 0:
                    style = 'text-align: left; padding: 8px; border: 1px solid #ddd; font-weight: 600; background: linear-gradient(135deg, #fafbfc 0%, #f1f3f4 100%); color: #0C4130;'
                else:
                    if any(month in display_val for month in ['Dec', 'Jun', 'Sep', 'Mar']):
                        style = 'text-align: center; padding: 8px; border: 1px solid #ddd; background-color: #fafafa;'
                    else:
                        style = 'text-align: right; padding: 8px; border: 1px solid #ddd;'
                
                html += f'<td style="{style}">{display_val}</td>'
            
            html += '</tr>'
        html += '</tbody></table>'
        
        return html
        
    except Exception as e:
        st.error(f"Lỗi khi tạo bảng: {str(e)}")
        return f"<p>Error creating table: {str(e)}</p>"


def create_financial_charts(df):
    """Tạo charts theo style Dragon Capital với màu sắc chuyên nghiệp"""
    try:
        # Tìm các dòng quan trọng
        key_rows = {}
        for idx in range(len(df)):
            first_cell = str(df.iloc[idx, 0]).lower()
            if 'net revenue' in first_cell and 'growth' not in first_cell:
                key_rows['net_revenue'] = idx
            elif 'net profit' in first_cell and 'after tax' in first_cell:
                key_rows['net_profit'] = idx
            elif 'net revenue growth' in first_cell:
                key_rows['revenue_growth'] = idx
            elif 'net profit growth' in first_cell:
                key_rows['profit_growth'] = idx
            elif 'gross margin' in first_cell:
                key_rows['gross_margin'] = idx
            elif 'net margin' in first_cell:
                key_rows['net_margin'] = idx
        
        # SỬA LẠI PHẦN TRÍCH XUẤT YEARS
        years = []
        for col in df.columns[1:]:
            col_str = str(col)
            # Tìm pattern ngày tháng như 31-Dec-2023, 30-Jun-2024
            date_match = re.search(r'(\d{1,2})-(\w{3})-(\d{4})', col_str)
            if date_match:
                year = date_match.group(3)
                month = date_match.group(2)
                # Tạo label ngắn gọn: 2023, 2024 thay vì 31-Dec-2023
                years.append(year)
            else:
                # Nếu không phải format ngày, tìm năm 4 chữ số
                year_match = re.search(r'(\d{4})', col_str)
                if year_match:
                    years.append(year_match.group(1))
                else:
                    # Nếu không tìm thấy năm, sử dụng tên cột gốc nhưng làm ngắn
                    clean_col = col_str.replace('Column_', 'Col ')
                    years.append(clean_col)
        
       
        
        col1, col2 = st.columns(2)
        
        # Chart 1: Revenue & Profit Analysis
        with col1:
            if 'net_revenue' in key_rows and 'net_profit' in key_rows:
                revenue_values = []
                profit_values = []
                
                for col_idx in range(1, len(df.columns)):
                    # Revenue
                    val = str(df.iloc[key_rows['net_revenue'], col_idx]).replace(',', '').replace('(', '-').replace(')', '')
                    try:
                        revenue_values.append(float(val))
                    except:
                        revenue_values.append(0)
                    
                    # Profit
                    val = str(df.iloc[key_rows['net_profit'], col_idx]).replace(',', '').replace('(', '-').replace(')', '')
                    try:
                        profit_values.append(float(val))
                    except:
                        profit_values.append(0)
                
                # Tạo figure
                fig = make_subplots(specs=[[{"secondary_y": True}]])
                
                # Revenue bars
                fig.add_trace(
                    go.Bar(
                        name='Net Revenue',
                        x=years,
                        y=revenue_values,
                        marker_color='#08C179',
                        opacity=0.8,
                        text=[f'{v/1e12:.1f}T' if v >= 1e12 else f'{v/1e9:.1f}B' if v >= 1e9 else f'{v/1e6:.0f}M' for v in revenue_values],
                        textposition='inside',
                        textfont=dict(color='white', size=10, family='Manrope'),
                    ),
                    secondary_y=False,
                )
                
                # Profit bars
                profit_colors = ['#FF671B' if v < 0 else '#0C4130' for v in profit_values]
                fig.add_trace(
                    go.Bar(
                        name='Net Profit',
                        x=years,
                        y=profit_values,
                        marker_color=profit_colors,
                        opacity=0.9,
                        text=[f'{v/1e9:.1f}B' if abs(v) >= 1e9 else f'{v/1e6:.0f}M' for v in profit_values],
                        textposition='inside',
                        textfont=dict(color='white', size=10, family='Manrope'),
                    ),
                    secondary_y=False,
                )
                
                # Cập nhật layout
                fig.update_layout(
                    title=dict(
                        text="💰 Revenue & Profit ",
                        font=dict(family='Manrope', size=16, color='#0C4130'),
                        x=0.05
                    ),
                    height=450,
                    hovermode='x unified',
                    showlegend=True,
                    plot_bgcolor='rgba(0,0,0,0)',
                    paper_bgcolor='rgba(0,0,0,0)',
                    font=dict(family='Manrope'),
                    margin=dict(l=10, r=10, t=50, b=10)
                )
                
                st.plotly_chart(fig, use_container_width=True)
        
        # Chart 2: Margins Analysis - SỬA LẠI HOÀN TOÀN
        with col2:
            if 'gross_margin' in key_rows and 'net_margin' in key_rows:
                gross_margin_values = []
                net_margin_values = []
                valid_years = []  # CHỈ LẤY YEARS CÓ DỮ LIỆU HỢP LỆ
                
                for col_idx in range(1, len(df.columns)):
                    # Gross Margin
                    gross_val = str(df.iloc[key_rows['gross_margin'], col_idx])
                    net_val = str(df.iloc[key_rows['net_margin'], col_idx])
                    
                    # Chỉ thêm vào nếu có dữ liệu hợp lệ
                    if '%' in gross_val and '%' in net_val:
                        try:
                            gross_margin = float(gross_val.replace('%', ''))
                            net_margin = float(net_val.replace('%', ''))
                            
                            gross_margin_values.append(gross_margin)
                            net_margin_values.append(net_margin)
                            valid_years.append(years[col_idx-1])  # -1 vì years bắt đầu từ index 0
                        except:
                            continue
                    elif gross_val not in ['', '-', 'N/A'] and net_val not in ['', '-', 'N/A']:
                        # Thử parse không có %
                        try:
                            gross_margin = float(gross_val)
                            net_margin = float(net_val)
                            
                            gross_margin_values.append(gross_margin)
                            net_margin_values.append(net_margin)
                            valid_years.append(years[col_idx-1])
                        except:
                            continue
                
                                
                # Chỉ tạo chart nếu có dữ liệu
                if len(valid_years) > 0 and len(gross_margin_values) > 0:
                    fig2 = go.Figure()
                    
                    fig2.add_trace(go.Scatter(
                        name='Gross Margin',
                        x=valid_years,
                        y=gross_margin_values,
                        mode='lines+markers',
                        line=dict(color='#08C179', width=4),
                        marker=dict(size=10, color='#08C179'),
                    ))
                    
                    fig2.add_trace(go.Scatter(
                        name='Net Margin',
                        x=valid_years,
                        y=net_margin_values,
                        mode='lines+markers',
                        line=dict(color='#0C4130', width=4),
                        marker=dict(size=10, color='#0C4130'),
                    ))
                    
                    # Zero line
                    fig2.add_hline(y=0, line_dash="solid", line_color="#97999B", line_width=1)
                    
                    fig2.update_layout(
                        title=dict(
                            text="📊 Profit Margins Trend",
                            font=dict(family='Manrope', size=16, color='#0C4130'),
                            x=0.05
                        ),
                        xaxis_title="",
                        yaxis_title="Margin (%)",
                        height=450,
                        hovermode='x unified',
                        showlegend=True,
                        plot_bgcolor='rgba(0,0,0,0)',
                        paper_bgcolor='rgba(0,0,0,0)',
                        font=dict(family='Manrope'),
                        margin=dict(l=10, r=10, t=50, b=10)
                    )
                    
                    st.plotly_chart(fig2, use_container_width=True)
                else:
                    st.warning("Không có dữ liệu margin hợp lệ để hiển thị chart")
                
    except Exception as e:
        st.error(f"Lỗi khi tạo charts: {str(e)}")
      
def create_styled_html_table(df):
    """Tạo HTML table với style căn lề"""
    html = '<table style="width: 100%; border-collapse: collapse; font-size: 13px;">'
    
    # Header
    html += '<thead><tr>'
    for col in df.columns:
        html += f'<th style="background-color: #f0f0f0; padding: 8px; text-align: center; border: 1px solid #ddd; font-weight: 600;">{col}</th>'
    html += '</tr></thead>'
    
    # Body
    html += '<tbody>'
    for row_idx in range(len(df)):
        html += '<tr>'
        first_cell = str(df.iloc[row_idx, 0])
        
        # Kiểm tra xem có phải dòng đặc biệt không
        is_special_row = ('Fiscal Year' in first_cell or 'Audit' in first_cell)
        is_separator = '=' in first_cell
        is_calculation = any(x in first_cell for x in ['Growth', 'Margin'])
        
        for col_idx in range(len(df.columns)):
            val = df.iloc[row_idx, col_idx]
            
            # Xử lý giá trị rỗng
            if pd.isna(val) or val == '' or val is None:
                display_val = ''
            else:
                display_val = str(val)
            
            # Xác định style cho cell
            if is_separator:
                # Dòng separator
                style = 'text-align: center; padding: 2px; border: 1px solid #ddd; font-weight: bold; background-color: #e0e0e0;'
            elif is_calculation:
                # Dòng tính toán - highlight
                if col_idx == 0:
                    style = 'text-align: left; padding: 8px; border: 1px solid #ddd; font-weight: 600; background-color: #f5f5f5;'
                else:
                    # Kiểm tra giá trị đặc biệt
                    if display_val in ['LTP', 'PTL', 'Loss']:
                        if display_val == 'LTP':
                            style = 'text-align: center; padding: 8px; border: 1px solid #ddd; font-weight: 600; color: green; background-color: #f5f5f5;'
                        elif display_val == 'PTL':
                            style = 'text-align: center; padding: 8px; border: 1px solid #ddd; font-weight: 600; color: red; background-color: #f5f5f5;'
                        else:  # Loss
                            style = 'text-align: center; padding: 8px; border: 1px solid #ddd; font-weight: 600; color: darkred; background-color: #f5f5f5;'
                    else:
                        style = 'text-align: right; padding: 8px; border: 1px solid #ddd; font-weight: 600; background-color: #f5f5f5;'
            elif is_special_row:
                # Dòng Fiscal Year và Audit Status - căn giữa
                style = 'text-align: center; padding: 8px; border: 1px solid #ddd;'
            elif col_idx == 0:
                # Cột đầu tiên - căn trái, font đậm
                style = 'text-align: left; padding: 8px; border: 1px solid #ddd; font-weight: 500;'
            else:
                # Kiểm tra nếu là ngày tháng
                if any(month in display_val for month in ['Dec', 'Jun', 'Sep', 'Mar']):
                    style = 'text-align: center; padding: 8px; border: 1px solid #ddd;'
                else:
                    # Các cột số - căn phải
                    style = 'text-align: right; padding: 8px; border: 1px solid #ddd;'
            
            html += f'<td style="{style}">{display_val}</td>'
        
        html += '</tr>'
    html += '</tbody>'
    
    html += '</table>'
    return html