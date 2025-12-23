import os
from flask import Flask, render_template, request, jsonify, send_file
from io import BytesIO

app = Flask(__name__)

def build_tree(path, prefix="", excluded=None, include_files=True, icons=True):
    if excluded is None:
        excluded = []

    tree = ""
    try:
        items = sorted(
            [i for i in os.listdir(path) if i not in excluded],
            key=lambda s: s.lower()
        )
    except PermissionError:
        return ""

    if not include_files:
        items = [i for i in items if os.path.isdir(os.path.join(path, i))]

    for index, item in enumerate(items):
        full_path = os.path.join(path, item)
        is_last = index == len(items) - 1
        connector = "└── " if is_last else "├── "
        icon = "📁 " if icons and os.path.isdir(full_path) else "📄 " if icons else ""

        tree += f"{prefix}{connector}{icon}{item}\n"

        if os.path.isdir(full_path):
            new_prefix = prefix + ("    " if is_last else "│   ")
            tree += build_tree(
                full_path,
                new_prefix,
                excluded,
                include_files,
                icons
            )

    return tree


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/generate", methods=["POST"])
def generate():
    data = request.json
    path = data.get("path")
    excluded = [e.strip() for e in data.get("exclude", "").split(",") if e.strip()]
    include_files = data.get("files", True)
    icons = data.get("icons", True)

    if not path or not os.path.exists(path):
        return jsonify({"error": "Invalid path"}), 400

    root_name = os.path.basename(path)
    header = f"📁 {root_name}/\n" if icons else f"{root_name}/\n"

    structure = header + build_tree(
        path,
        excluded=excluded,
        include_files=include_files,
        icons=icons
    )

    return jsonify({"structure": structure})


@app.route("/download", methods=["POST"])
def download():
    content = request.form.get("content", "")
    buffer = BytesIO()
    buffer.write(content.encode("utf-8"))
    buffer.seek(0)

    return send_file(
        buffer,
        as_attachment=True,
        download_name="project_structure.txt",
        mimetype="text/plain"
    )


if __name__ == "__main__":
    app.run(debug=True)
