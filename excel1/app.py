import os
import uuid
from flask import Flask, render_template, request, jsonify, send_file

from werkzeug.utils import secure_filename
from excel_merger import merge_excel_files, generate_statistics, save_report

# BASE_DIR = os.getcwd()
# UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
# OUTPUT_FOLDER = os.path.join(BASE_DIR, 'output')

UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), "uploads")
OUTPUT_FOLDER = os.path.join(os.path.dirname(__file__), "output")

app = Flask(__name__)
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["OUTPUT_FOLDER"] = OUTPUT_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 100 * 1024 * 1024 

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

def allowed_file(filename):
    ext = os.path.splitext(filename)[1].lower()
    return ext in {".xlsx", ".xls"}

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/upload", methods=["POST"])
def upload_files():
    if "files" not in request.files:
        return jsonify({"error": "没有选择文件"}), 400

    files = request.files.getlist("files")
    uploaded = []

    for f in files:
        if f and allowed_file(f.filename):
            # filename = secure_filename(f.filename) 
            filename = os.path.basename(f.filename) 
            save_path = os.path.join(app.config["UPLOAD_FOLDER"], filename)
            f.save(save_path)
            uploaded.append({"original": filename, "saved": filename})

    if not uploaded:
        return jsonify({"error": "没有上传有效的 .xlsx 文件"}), 400

    return jsonify({"message": f"成功上传 {len(uploaded)} 个文件", "files": uploaded})


@app.route("/merge", methods=["POST"])
def merge():
    try:
        folder = app.config["UPLOAD_FOLDER"]

        xlsx_files = []
        all_items = os.listdir(folder)
        for f in all_items:
            if f.endswith((".xlsx", ".xls")):
                xlsx_files.append(f)

        if not xlsx_files:
            return jsonify({"error": "uploads文件夹中没有Excel文件，请先上传"}), 400

        merged_df = merge_excel_files(folder)
        stats = generate_statistics(merged_df)

        output_filename = "统计报告.xlsx"
        output_path = os.path.join(app.config["OUTPUT_FOLDER"], output_filename)
        save_report(stats, output_path)

        preview = {}
        for sheet_name, df in stats.items():
            preview[sheet_name] = {
                "columns": list(df.columns),
                "rows": df.head(20).values.tolist(),
                "total_rows": len(df),
            }

        return jsonify({
            "message": "合并与统计完成！",
            "report_file": output_filename,
            "preview": preview,
            "summary": {
                "总行数": len(merged_df),
                "文件数": len(xlsx_files),
                "Sheet数": len(stats),
            }
        })

    except Exception as e:
        return jsonify({"error": f"处理失败: {str(e)}"}), 500


@app.route("/download/<filename>")
def download(filename):
    file_path = os.path.join(app.config["OUTPUT_FOLDER"], filename)
    if os.path.exists(file_path):
        return send_file(file_path, as_attachment=True, download_name=filename)
    return jsonify({"error": "文件不存在"}), 404


@app.route("/files")
def list_files():
    folder = app.config["UPLOAD_FOLDER"]
    files = [f for f in os.listdir(folder) if f.endswith((".xlsx", ".xls"))]
    return jsonify({"files": files, "count": len(files)})


@app.route("/clear", methods=["POST"])
def clear_files():
    for folder in [UPLOAD_FOLDER, OUTPUT_FOLDER]:
        for f in os.listdir(folder):
            file_path = os.path.join(folder, f)
            if os.path.isfile(file_path):
                os.remove(file_path)
    return jsonify({"message": "已清空所有文件"})


if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)
