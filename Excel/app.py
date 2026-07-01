import os
import pandas as pd
from flask import Flask, render_template, request, jsonify, send_file

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
OUTPUT_FOLDER = "output"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/upload", methods=["POST"])
def upload():
    files = request.files.getlist("files")
    if not files:
        return jsonify({"error": "没选文件"}), 400
    for f in files:
        f.save(os.path.join(UPLOAD_FOLDER, f.filename))
    return jsonify({"message": "上传成功！"})


@app.route("/merge", methods=["POST"])
def merge():
    files = []
    for f in os.listdir(UPLOAD_FOLDER):
        if f.endswith(('.xlsx', '.xls')):
            files.append(f)
    if not files:
        return jsonify({"error": "文件夹里没文件"}), 400
    
    try:
        df_list = [pd.read_excel(os.path.join(UPLOAD_FOLDER, f)) for f in files]
        combined_df = pd.concat(df_list, ignore_index=True)
        
        report_name = "result.xlsx"
        combined_df.to_excel(os.path.join(OUTPUT_FOLDER, report_name), index=False)
        
        return jsonify({
            "report_file": report_name,
            "summary": {"文件数": len(files), "总行数": len(combined_df)},
            "preview": {
                "合并结果": {
                    "columns": combined_df.columns.tolist(),
                    "rows": combined_df.head(10).values.tolist()
                }
            }
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/download/<filename>")
def download(filename):
    return send_file(os.path.join(OUTPUT_FOLDER, filename), as_attachment=True)

@app.route("/clear", methods=["POST"])
def clear():
    for f in os.listdir(UPLOAD_FOLDER):
        os.remove(os.path.join(UPLOAD_FOLDER, f))
    return jsonify({"message": "已清空"})

if __name__ == "__main__":
    app.run(debug=True)