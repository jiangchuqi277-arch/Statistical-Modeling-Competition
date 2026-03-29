import pandas as pd
import os
import re


def parse_ceads_manufacturing(file_path):
    xl = pd.ExcelFile(file_path)
    sheet_names = xl.sheet_names
    result_list = []

    # 从文件名提取年份（只取4位数字）
    filename = os.path.basename(file_path)
    year_match = re.search(r'(\d{4})年', filename)
    if not year_match:
        return pd.DataFrame()
    year = year_match.group(1)

    for sheet in sheet_names:
        if sheet == "NOTE":
            continue
        df = pd.read_excel(file_path, sheet_name=sheet, header=None)

        # 制造业范围：A13~A41 → 索引12~40
        manufacturing_start = 12
        manufacturing_end = 40
        total_col = df.columns[-1]
        manu_sum_mt = df.loc[manufacturing_start:manufacturing_end, total_col].sum()
        manu_sum_wan = manu_sum_mt * 100

        # 从工作表名提取省份名（去掉末尾的年份数字）
        province = re.sub(r'\d+$', '', sheet).strip()

        result_list.append({
            '省份': province,
            '年份': int(year),
            '制造业碳排放_百万吨(Mt)': round(manu_sum_mt, 4),
            '制造业碳排放_万吨': round(manu_sum_wan, 4)
        })
    return pd.DataFrame(result_list)


# ================= 主程序 =================
folder_path = r'D:\data'  # 改成你的文件夹路径
all_data = []

for filename in os.listdir(folder_path):
    if filename.endswith('.xlsx') and '30个省份排放清单' in filename:
        file_full_path = os.path.join(folder_path, filename)
        print(f"处理：{filename}")
        df_year = parse_ceads_manufacturing(file_full_path)
        if not df_year.empty:
            all_data.append(df_year)

final_df = pd.concat(all_data, ignore_index=True)
output_path = os.path.join(os.path.expanduser("~"), 'Desktop', 'CEADs_制造业碳排放_2009-2021_修正版.csv')
final_df.to_csv(output_path, index=False, encoding='utf-8-sig')

print("✅ 修正完成！省份和年份已清理干净。")
print(final_df.head())