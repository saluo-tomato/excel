import pandas as pd
import os

def merge_excel_files(folder_path: str) -> pd.DataFrame:
    if not os.path.exists(folder_path):
        raise FileNotFoundError(f"找不到文件夹: {folder_path}")

    all_files = os.listdir(folder_path)
    
    file_list = []
    for f in all_files:
        if f.endswith(('.xlsx', '.xls')):
            full_path = os.path.join(folder_path, f)
            file_list.append(full_path)
    
    print(f"Debug: 在 {folder_path} 中找到了 {len(file_list)} 个有效 Excel 文件")

    if not file_list:
        raise FileNotFoundError(f"文件夹内没有找到任何 .xlsx 或 .xls 文件！(当前路径: {os.path.abspath(folder_path)})")

    all_dfs = []
    for file_path in file_list:
        try:
            engine = "openpyxl" if file_path.lower().endswith("xlsx") else "xlrd"
            df = pd.read_excel(file_path, engine=engine)
            
            df["来源文件"] = os.path.basename(file_path)
            all_dfs.append(df)
            print(f"成功读取: {os.path.basename(file_path)}")
        except Exception as e:
            print(f"警告：读取文件 {file_path} 失败 - {e}")

    if not all_dfs:
        raise ValueError("没有成功读取任何内容")

    merged_df = pd.concat(all_dfs, ignore_index=True)
    merged_df.dropna(how="all", inplace=True)

    return merged_df


def generate_statistics(df: pd.DataFrame) -> dict:
    stats = {}
    col_mapping = {}
    for col in df.columns:
        col_lower = col.strip().lower()
        if col_lower in ("日期", "date", "时间"):
            col_mapping[col] = "日期"
        elif col_lower in ("产品名称", "产品", "商品", "product", "商品名称"):
            col_mapping[col] = "产品名称"
        elif col_lower in ("销量", "销售数量", "数量", "quantity", "qty"):
            col_mapping[col] = "销量"
        elif col_lower in ("单价", "价格", "price", "售价"):
            col_mapping[col] = "单价"
        elif col_lower in ("销售额", "金额", "总价", "amount", "revenue"):
            col_mapping[col] = "销售额"

    df = df.rename(columns=col_mapping)

    for num_col in ["销量", "单价", "销售额"]:
        if num_col in df.columns:
            df[num_col] = pd.to_numeric(df[num_col], errors="coerce").fillna(0)

    if "产品名称" in df.columns:
        product_stats = df.groupby("产品名称").agg(
            总销量=("销量", "sum") if "销量" in df.columns else ("产品名称", "count"),
            总销售额=("销售额", "sum") if "销售额" in df.columns else ("产品名称", "count"),
        ).reset_index()

        if "总销量" in product_stats.columns and "总销售额" in product_stats.columns:
            product_stats["平均单价"] = (
                product_stats["总销售额"] / product_stats["总销量"].replace(0, float("nan"))
            ).round(2)

        if "总销售额" in product_stats.columns:
            product_stats = product_stats.sort_values("总销售额", ascending=False)

        stats["产品汇总"] = product_stats
        stats["销量Top3"] = product_stats.head(3)

    if "日期" in df.columns:
        try:
            df["日期"] = pd.to_datetime(df["日期"], errors="coerce")
            df["月份"] = df["日期"].dt.strftime("%Y-%m")
            monthly_stats = df.groupby("月份").agg(
                总销量=("销量", "sum") if "销量" in df.columns else ("月份", "count"),
                总销售额=("销售额", "sum") if "销售额" in df.columns else ("月份", "count"),
            ).reset_index()
            stats["月度销售"] = monthly_stats
        except Exception as e:
            print(f"日期处理出错: {e}")

    stats["合并总表"] = df
    return stats

def save_report(stats: dict, output_path: str) -> str:
    folder_path = os.path.dirname(output_path)
    if folder_path:
        os.makedirs(folder_path, exist_ok=True)

    with pd.ExcelWriter(output_path, engine="openpyxl") as writer:
        for sheet_name, df in stats.items():
            df.to_excel(writer, sheet_name=sheet_name, index=False)
    return output_path

def run_pipeline(folder_path: str, output_path: str) -> dict:
    print(f"正在合并文件夹: {folder_path}")
    merged_df = merge_excel_files(folder_path)
    print(f"合并完成，共 {len(merged_df)} 行数据")
    print("正在生成统计...")
    stats = generate_statistics(merged_df)
    print(f"正在保存报告到: {output_path}")
    save_report(stats, output_path)
    print("报告生成完成！")
    return stats

if __name__ == "__main__":
    FOLDER_PATH = "./uploads"
    OUTPUT_PATH = "./output/统计报告.xlsx"

    if os.path.exists(FOLDER_PATH):
        run_pipeline(FOLDER_PATH, OUTPUT_PATH)
    else:
        print(f"文件夹不存在: {FOLDER_PATH}")