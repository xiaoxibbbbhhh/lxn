from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from werkzeug.utils import secure_filename
import os
from datetime import datetime

app = Flask(__name__)
CORS(app)

# 数据库
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///memories.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['JSON_AS_ASCII'] = False

# 上传配置
UPLOAD_FOLDER = "static"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

db = SQLAlchemy(app)


# 模型
class Memory(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(100), nullable=False)
    image_url = db.Column(db.String(500))
    create_time = db.Column(db.DateTime, default=datetime.now)

    def to_dict(self):
        return {
            "id": self.id,
            "content": self.content,
            "category": self.category,
            "image_url": f"/{self.image_url}" if self.image_url else "",
            "create_time": self.create_time.strftime("%Y-%m-%d %H:%M:%S")
        }


# 初始化表
with app.app_context():
    db.create_all()


# ------------------- 统一接口 -------------------
@app.route('/api/memories', methods=['GET', 'POST'])
def handle_memories():
    # POST = 发布回忆
    if request.method == 'POST':
        try:
            content = request.form.get('content')
            category = request.form.get('category')
            image = request.files.get('image')

            if not content or not category or not image:
                return jsonify({"code": 400, "msg": "内容、分类、图片不能为空"})

            filename = secure_filename(image.filename)
            save_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            image.save(save_path)

            mem = Memory(
                content=content,
                category=category,
                image_url=save_path
            )
            db.session.add(mem)
            db.session.commit()
            return jsonify({"code": 200, "msg": "发布成功！"})
        except Exception as e:
            return jsonify({"code": 500, "msg": "错误：" + str(e)})

    # GET = 获取列表
    else:
        category = request.args.get('category')
        if not category:
            return jsonify({"code": 400, "msg": "缺少分类"})
        data = Memory.query.filter_by(category=category).order_by(Memory.id.desc()).all()
        return jsonify({"code": 200, "data": [d.to_dict() for d in data]})


# ------------------- 删除接口（只加了这一段） -------------------
@app.route('/api/memories/delete', methods=['POST'])
def delete_memory():
    try:
        memory_id = request.json.get('id')
        memory = Memory.query.get(memory_id)

        if memory:
            # 删除图片文件
            if memory.image_url and os.path.exists(memory.image_url):
                os.remove(memory.image_url)
            db.session.delete(memory)
            db.session.commit()

        return jsonify({"code": 200, "msg": "删除成功"})
    except Exception as e:
        return jsonify({"code": 500, "msg": "删除失败"})


if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000, debug=True)