import pandas as pd
import os

def merge_files(folder_path):
    all_data = []
    files = os.listdir(folder_path)
    
    for name in files:
        if name.endswith(".xlsx"):
            path = folder_path + "/" + name
            print("正在读这个文件:", name)
            
            df = pd.read_excel(path)
            df["来自哪个文件"] = name
            all_data.append(df)
    
    big_df = pd.concat(all_data, ignore_index=True)
    return big_df

def do_stats(df):
    df = df.rename(columns={
        "date": "日期", "时间": "日期",
        "product": "产品名称", "商品": "产品名称",
        "quantity": "销量", "数量": "销量",
        "price": "单价", "金额": "销售额"
    })

    if "销量" in df.columns:
        df["销量"] = pd.to_numeric(df["销量"], errors='coerce').fillna(0)
    if "销售额" in df.columns:
        df["销售额"] = pd.to_numeric(df["销售额"], errors='coerce').fillna(0)

    product_sum = df.groupby("产品名称")["销量"].sum().reset_index()
    money_sum = df.groupby("产品名称")["销售额"].sum().reset_index()
    
    product_report = pd.merge(product_sum, money_sum, on="产品名称")

    df["日期"] = pd.to_datetime(df["日期"], errors='coerce')
    df["月份"] = df["日期"].dt.strftime("%Y-%m")
    month_report = df.groupby("月份")["销售额"].sum().reset_index()

    return product_report, month_report, df

def save_all(p_df, m_df, total_df, out_path):
    writer = pd.ExcelWriter(out_path, engine="openpyxl")
    p_df.to_excel(writer, sheet_name="产品汇总", index=False)
    m_df.to_excel(writer, sheet_name="每月销售", index=False)
    total_df.to_excel(writer, sheet_name="合并总表", index=False)
    writer.close()

input_dir = "./uploads"
output_file = "./output/统计结果.xlsx"

if os.path.exists(input_dir):
    print("第一步：开始合并...")
    merged_data = merge_files(input_dir)
    
    print("第二步：开始统计...")
    p_rep, m_rep, final_data = do_stats(merged_data)
    
    print("第三步：保存文件...")
    save_all(p_rep, m_rep, final_data, output_file)
    print("全部搞定了！")
else:
    print("找不到 uploads 文件夹，请先建一个")