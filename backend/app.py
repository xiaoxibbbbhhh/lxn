from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from datetime import datetime
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)
CORS(app)

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///memories.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

UPLOAD_FOLDER = 'static'
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

class Memory(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.Text, nullable=True)
    category = db.Column(db.String(100))
    file_url = db.Column(db.String(500))
    file_type = db.Column(db.String(50))
    create_time = db.Column(db.DateTime, default=datetime.now)

    def to_dict(self):
        return {
            "id": self.id,
            "content": self.content,
            "category": self.category,
            "file_url": self.file_url,
            "file_type": self.file_type,
            "create_time": self.create_time.strftime("%Y-%m-%d %H:%M:%S")
        }

def get_file_type(filename):
    ext = filename.split('.')[-1].lower()
    if ext in ['jpg','jpeg','png','gif','webp']:
        return 'image'
    elif ext in ['mp4','mov','avi','flv','webm']:
        return 'video'
    else:
        return 'file'

@app.route("/api/memories", methods=['POST'])
def create():
    content = request.form.get('content', '').strip()
    category = request.form.get('category', 'default')
    file = request.files.get('file')

    # ✅ 匹配前端：至少要有文字 或 文件
    if not content and not file:
        return jsonify({"msg": "请输入文字或上传文件"}), 400

    file_url = None
    file_type = None

    if file:
        filename = secure_filename(file.filename)
        path = os.path.join(UPLOAD_FOLDER, filename)
        file.save(path)
        file_url = '/' + path
        file_type = get_file_type(filename)

    mem = Memory(
        content=content,
        category=category,
        file_url=file_url,
        file_type=file_type
    )
    db.session.add(mem)
    db.session.commit()
    return jsonify({"msg": "发布成功"})

@app.route("/api/memories", methods=['GET'])
def get_list():
    category = request.args.get('category')
    q = Memory.query

    if category:
        q = q.filter_by(category=category)

    items = q.order_by(Memory.id.desc()).all()
    return jsonify({
        "data": [i.to_dict() for i in items]
    })

@app.route("/api/memories/<int:id>", methods=['DELETE'])
def delete(id):
    mem = Memory.query.get(id)
    if mem:
        db.session.delete(mem)
        db.session.commit()
    return jsonify({"msg": "删除成功"})

with app.app_context():
    db.create_all()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)