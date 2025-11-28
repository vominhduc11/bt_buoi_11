# -*- coding: utf-8 -*-
"""
Bài tập Python Phân tích dữ liệu chuỗi cửa hàng tiện lợi Shop K+
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# =============================================================================
# Yêu cầu 1: Đọc & Làm sạch dữ liệu
# =============================================================================
print("YÊU CẦU 1: ĐỌC & LÀM SẠCH DỮ LIỆU")

# 1. Đọc đủ 3 sheet bằng pandas
# Link Google Sheet đã được chỉnh sửa để có thể tải file Excel trực tiếp
url = 'https://docs.google.com/spreadsheets/d/1y69_Ha_ZqPxnenT1L9Fcc4p90ZSq3ZHL/export?format=xlsx'

try:
    df_cua_hang = pd.read_excel(url, sheet_name='CuaHang')
    df_hang_hoa = pd.read_excel(url, sheet_name='HangHoa')
    df_giao_dich = pd.read_excel(url, sheet_name='GiaoDich')
    print("1. Đọc dữ liệu từ 3 sheet thành công.")
except Exception as e:
    print(f"Lỗi khi đọc file Excel từ URL: {e}")
    exit()

# Sao chép dữ liệu để xử lý, giữ lại bản gốc
df_ch_cleaned = df_cua_hang.copy()
df_hh_cleaned = df_hang_hoa.copy()
df_gd_cleaned = df_giao_dich.copy()

# 2. Chuẩn hóa tên tỉnh/thành, tên quận/huyện
def chuan_hoa_chuoi(s):
    if isinstance(s, str):
        return s.strip().title()
    return s

df_ch_cleaned['TinhThanh'] = df_ch_cleaned['TinhThanh'].apply(chuan_hoa_chuoi)
df_ch_cleaned['QuanHuyen'] = df_ch_cleaned['QuanHuyen'].apply(chuan_hoa_chuoi)
print("\n2. Đã chuẩn hóa tên tỉnh/thành, quận/huyện.")

# 3. Kiểm tra giá trị null, trùng lặp
print("\n3. Kiểm tra giá trị null và trùng lặp:")
print("Giá trị null trong bảng Cửa hàng:\n", df_ch_cleaned.isnull().sum())
print("\nGiá trị null trong bảng Hàng hóa:\n", df_hh_cleaned.isnull().sum())
print("\nGiá trị null trong bảng Giao dịch:\n", df_gd_cleaned.isnull().sum())

print(f"\nSố dòng trùng lặp trong bảng Cửa hàng: {df_ch_cleaned.duplicated().sum()}")
print(f"Số dòng trùng lặp trong bảng Hàng hóa: {df_hh_cleaned.duplicated().sum()}")
print(f"Số dòng trùng lặp trong bảng Giao dịch: {df_gd_cleaned.duplicated().sum()}")

# Xử lý null và trùng lặp nếu có (ở đây dữ liệu khá sạch nên không cần)

# 4. Chuyển kiểu dữ liệu (Type Casting)
df_gd_cleaned['Ngay'] = pd.to_datetime(df_gd_cleaned['Ngay'])
df_hh_cleaned['GiaBan'] = df_hh_cleaned['GiaBan'].astype(int)
df_gd_cleaned['SoLuong'] = df_gd_cleaned['SoLuong'].astype(int)
print("\n4. Đã chuyển đổi kiểu dữ liệu cho các cột 'Ngay', 'GiaBan', 'SoLuong'.")

# =============================================================================
# Yêu cầu 2: Gộp dữ liệu
# =============================================================================
print("\n" + "="*50)
print("YÊU CẦU 2: GỘP DỮ LIỆU")

# Gộp GiaoDich với HangHoa theo MaHang
df_all = pd.merge(df_gd_cleaned, df_hh_cleaned, on='MaHang', how='left')

# Gộp tiếp với CuaHang theo MaCuaHang
df_all = pd.merge(df_all, df_ch_cleaned, on='MaCuaHang', how='left')

print("Đã gộp 3 bảng thành công. Bảng df_all có", df_all.shape[0], "dòng và", df_all.shape[1], "cột.")
print("5 dòng đầu tiên của bảng tổng hợp:")
print(df_all.head())

# =============================================================================
# Yêu cầu 3: Tính toán & Phân tích thống kê
# =============================================================================
print("\n" + "="*50)
print("YÊU CẦU 3: TÍNH TOÁN & PHÂN TÍCH THỐNG KÊ")

# 1. Tạo thêm các cột: DoanhThu, Thang
df_all['DoanhThu'] = df_all['SoLuong'] * df_all['GiaBan']
df_all['Thang'] = df_all['Ngay'].dt.month
print("1. Đã tạo thêm cột 'DoanhThu' và 'Thang'.")

# 2. Phân tích tổng quan
print("\n2. Phân tích tổng quan:")
# Đơn vị tính: nghìn đồng
tong_doanh_thu = df_all['DoanhThu'].sum()
print(f"- Tổng doanh thu toàn hệ thống: {tong_doanh_thu:,.0f} (nghìn đồng)")

doanh_thu_theo_cua_hang = df_all.groupby('TenCuaHang')['DoanhThu'].sum().sort_values(ascending=False)
print("\n- Doanh thu theo từng cửa hàng (Top 5):")
print(doanh_thu_theo_cua_hang.head().to_string(header=False))

doanh_thu_theo_tinh_thanh = df_all.groupby('TinhThanh')['DoanhThu'].sum().sort_values(ascending=False)
print("\n- Doanh thu theo từng tỉnh/thành:")
print(doanh_thu_theo_tinh_thanh.to_string(header=False))

doanh_thu_theo_danh_muc = df_all.groupby('DanhMuc')['DoanhThu'].sum().sort_values(ascending=False)
print("\n- Doanh thu theo danh mục sản phẩm:")
print(doanh_thu_theo_danh_muc.to_string(header=False))

# 3. Sản phẩm & Cửa hàng
print("\n3. Phân tích Sản phẩm & Cửa hàng:")
top_10_ban_chay = df_all.groupby('TenHang')['SoLuong'].sum().nlargest(10)
print("\n- Top 10 sản phẩm bán chạy nhất (theo Số lượng):")
print(top_10_ban_chay.to_string(header=False))

top_10_doanh_thu_sp = df_all.groupby('TenHang')['DoanhThu'].sum().nlargest(10)
print("\n- Top 10 sản phẩm có doanh thu cao nhất:")
print(top_10_doanh_thu_sp.to_string(header=False))

top_5_doanh_thu_ch = doanh_thu_theo_cua_hang.nlargest(5)
print("\n- Top 5 cửa hàng doanh thu cao nhất:")
print(top_5_doanh_thu_ch.to_string(header=False))

top_5_ban_thap_ch = df_all.groupby('TenCuaHang')['SoLuong'].sum().nsmallest(5)
print("\n- Top 5 cửa hàng có lượng bán thấp nhất (theo Số lượng):")
print(top_5_ban_thap_ch.to_string(header=False))

# 4. Phân tích theo vị trí cửa hàng
print("\n4. Phân tích theo vị trí cửa hàng:")
doanh_thu_tb_theo_vi_tri = df_all.groupby('ViTri')['DoanhThu'].mean().sort_values(ascending=False)
print("\n- Doanh thu trung bình của các loại vị trí:")
print(doanh_thu_tb_theo_vi_tri.to_string(header=False))

so_giao_dich_theo_vi_tri = df_all.groupby('ViTri')['MaGD'].nunique().sort_values(ascending=False)
print("\n- Số giao dịch theo từng loại vị trí:")
print(so_giao_dich_theo_vi_tri.to_string(header=False))

print(f"\n- Loại vị trí có doanh thu trung bình cao nhất: {doanh_thu_tb_theo_vi_tri.index[0]}")
print(f"- Loại vị trí có số giao dịch nhiều nhất: {so_giao_dich_theo_vi_tri.index[0]}")

# =============================================================================
# Yêu cầu 4: Phân tích nâng cao & Trực quan hóa (Phần không bắt buộc)
# =============================================================================
print("\n" + "="*50)
print("YÊU CẦU 4: PHÂN TÍCH NÂNG CAO & TRỰC QUAN HÓA")

# 1. Phân tích xu hướng doanh thu từng tháng
print("\n1. Phân tích xu hướng doanh thu từng tháng:")
doanh_thu_theo_thang = df_all.groupby('Thang')['DoanhThu'].sum()
print(doanh_thu_theo_thang.to_string())

# 2. Top 5 sản phẩm bán chạy theo từng thành phố
print("\n2. Top 5 sản phẩm bán chạy theo từng thành phố:")
top_5_sp_theo_tp = df_all.groupby(['TinhThanh', 'TenHang'])['SoLuong'].sum().groupby('TinhThanh', group_keys=False).nlargest(5)
print(top_5_sp_theo_tp.to_string())

# 3. Top 3 nhà cung cấp mang lại doanh thu lớn nhất
print("\n3. Top 3 nhà cung cấp có doanh thu lớn nhất:")
top_3_ncc = df_all.groupby('NhaCungCap')['DoanhThu'].sum().nlargest(3)
print(top_3_ncc.to_string(header=False))

# 4. Top 5 sản phẩm bán chậm nhất
print("\n4. Top 5 sản phẩm bán chậm nhất (số lượng bán thấp nhất):")
sp_ban_cham = df_all.groupby('TenHang')['SoLuong'].sum().nsmallest(5)
print(sp_ban_cham.to_string(header=False))

# 5. Vẽ biểu đồ trực quan hóa
print("\n5. Đang tạo và lưu các biểu đồ trực quan hóa...")

# Cấu hình font hỗ trợ tiếng Việt
plt.rcParams['font.family'] = 'Arial'
sns.set_style("whitegrid")

# Biểu đồ: Doanh thu theo tháng (Line chart)
plt.figure(figsize=(10, 6))
sns.lineplot(data=doanh_thu_theo_thang, marker='o')
plt.title('Doanh Thu Toàn Hệ Thống Theo Tháng (1-4/2024)', fontsize=16)
plt.xlabel('Tháng', fontsize=12)
plt.ylabel('Doanh Thu (nghìn đồng)', fontsize=12)
plt.ticklabel_format(style='plain', axis='y')
plt.grid(True)
plt.savefig('doanh_thu_theo_thang.png')
print("- Đã lưu biểu đồ 'doanh_thu_theo_thang.png'")

# Biểu đồ: Top 10 mặt hàng có doanh thu cao nhất (Bar chart)
plt.figure(figsize=(12, 8))
top_10_doanh_thu_sp.sort_values().plot(kind='barh')
plt.title('Top 10 Mặt Hàng Có Doanh Thu Cao Nhất', fontsize=16)
plt.xlabel('Doanh Thu (nghìn đồng)', fontsize=12)
plt.ylabel('Tên Hàng', fontsize=12)
plt.ticklabel_format(style='plain', axis='x')
plt.tight_layout()
plt.savefig('top_10_doanh_thu_cao_nhat.png')
print("- Đã lưu biểu đồ 'top_10_doanh_thu_cao_nhat.png'")

# Biểu đồ: So sánh doanh thu TB của các loại vị trí cửa hàng (Bar chart)
plt.figure(figsize=(12, 7))
doanh_thu_tb_theo_vi_tri.sort_values().plot(kind='barh')
plt.title('So Sánh Doanh Thu Trung Bình Theo Vị Trí Cửa Hàng', fontsize=16)
plt.xlabel('Doanh Thu Trung Bình (nghìn đồng)', fontsize=12)
plt.ylabel('Loại Vị Trí', fontsize=12)
plt.tight_layout()
plt.savefig('so_sanh_dt_tb_theo_vi_tri.png')
print("- Đã lưu biểu đồ 'so_sanh_dt_tb_theo_vi_tri.png'")

print("\nHoàn tất phân tích và trực quan hóa!")
