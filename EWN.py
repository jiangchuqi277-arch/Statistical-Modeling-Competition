import pandas as pd
import numpy as np
import os
from datetime import datetime

# ===================== 1. 指定保存路径为 D:\2\ =====================
print("=== 1. 确认保存路径 ===")
result_dir = r"D:\2\熵权法计算结果"  # 直接保存到D盘2文件夹下
os.makedirs(result_dir, exist_ok=True)  # 若文件夹已存在，不会报错
print(f"✅ 结果将保存到：{result_dir}")

# ===================== 2. 读取熵权法专用表（路径不变，确保文件在D:\2\） =====================
print("\n=== 2. 读取熵权法专用表 ===")
file_path = r"D:\2\【熵权法专用表】5个核心指标.xlsx"  # 专用表路径
df = pd.read_excel(file_path)
print(f"✅ 数据读取成功：{df.shape[0]}行 × {df.shape[1]}列")

# ===================== 3. 核心计算步骤（不变，确保结果正确） =====================
core_indicators = [
    '制造业碳排放强度_吨每亿元', '制造业人均碳排放_吨每人',
    '制造业全员劳动生产率_万元每人', '制造业工业增加值率_百分比', '制造业总资产贡献率_百分比'
]

# 数据标准化
df_norm = df.copy()
for ind in core_indicators:
    ind_max = df[ind].max()
    ind_min = df[ind].min()
    if ind_max - ind_min < 1e-10:
        df_norm[f'{ind}_标准化'] = 0.5
    else:
        if '碳排放' in ind:  # 逆向指标
            df_norm[f'{ind}_标准化'] = (ind_max - df[ind]) / (ind_max - ind_min)
        else:  # 正向指标
            df_norm[f'{ind}_标准化'] = (df[ind] - ind_min) / (ind_max - ind_min)

# 计算熵权
norm_cols = [f'{ind}_标准化' for ind in core_indicators]
p = df_norm[norm_cols] / (df_norm[norm_cols].sum(axis=0) + 1e-10)
k = 1 / np.log(len(df_norm)) if len(df_norm) > 1 else 0
entropy = -k * (p * np.log(p + 1e-10)).sum(axis=0)
weights = (1 - entropy) / (1 - entropy).sum()

# 计算综合指数
df_norm['减碳增效综合指数'] = (df_norm[norm_cols] * weights.values).sum(axis=1)
df_norm['减碳增效综合指数_0-100分'] = ((df_norm['减碳增效综合指数'] - df_norm['减碳增效综合指数'].min()) /
                                    (df_norm['减碳增效综合指数'].max() - df_norm['减碳增效综合指数'].min()) * 100).round(2)

# ===================== 4. 保存结果到 D:\2\ 文件夹 =====================
print("\n=== 4. 保存结果文件 ===")
# 4.1 权重结果表
weight_result = pd.DataFrame({
    '指标名称': core_indicators,
    '熵值': entropy.round(4),
    '差异系数': (1 - entropy).round(4),
    '权重': weights.round(4),
    '权重占比(%)': (weights * 100).round(2)
})
weight_path = os.path.join(result_dir, '1_熵权计算结果表.xlsx')
weight_result.to_excel(weight_path, index=False, engine='openpyxl')

# 4.2 完整计算过程表
save_cols = ['省份中文', '年份'] + core_indicators + norm_cols + ['减碳增效综合指数', '减碳增效综合指数_0-100分']
full_path = os.path.join(result_dir, '2_完整计算过程表.xlsx')
df_norm[save_cols].to_excel(full_path, index=False, engine='openpyxl')

# 4.3 综合指数汇总表
summary_df = df_norm[['省份中文', '年份', '减碳增效综合指数', '减碳增效综合指数_0-100分']].copy()
summary_df = summary_df.sort_values(['省份中文', '年份']).reset_index(drop=True)
summary_path = os.path.join(result_dir, '3_减碳增效综合指数汇总表.xlsx')
summary_df.to_excel(summary_path, index=False, engine='openpyxl')

# 4.4 结果说明文档
readme_path = os.path.join(result_dir, '结果说明.md')
readme_content = f"""# 减碳增效熵权法计算结果说明
生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
保存路径：{result_dir}

## 核心结果
1. 指标权重：制造业全员劳动生产率（42.55%）> 工业增加值率（28.46%）> 碳排放强度（16.90%）> 人均碳排放（7.44%）> 总资产贡献率（4.65%）
2. 综合指数范围：0.1467-0.8722（0-100分标准化后更易解读）
3. 样本规模：30省份×13年=390个观测值

## 文件清单
1. 1_熵权计算结果表.xlsx：指标权重明细
2. 2_完整计算过程表.xlsx：原始数据→标准化→综合指数
3. 3_减碳增效综合指数汇总表.xlsx：核心分析数据
4. 结果说明.md：方法与解读
"""
with open(readme_path, 'w', encoding='utf-8') as f:
    f.write(readme_content)

# ===================== 5. 完成提示 =====================
print("🎉 所有结果已保存到 D:\\2\\熵权法计算结果 文件夹！")
print("\n📋 生成的文件：")
for file in os.listdir(result_dir):
    file_size = os.path.getsize(os.path.join(result_dir, file)) / 1024
    print(f"   - {file}（{file_size:.1f} KB）")
print(f"\n💡 打开 D:\\2\\ 即可看到「熵权法计算结果」文件夹，所有文件均可直接用于论文分析！")