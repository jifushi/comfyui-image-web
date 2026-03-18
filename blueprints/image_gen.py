from flask import Blueprint, jsonify, request, send_file,session
from midderware import login_required
from datetime import datetime
import io
import requests  # 用于调用comfyui和阿里云接口
import threading
import json
import time
import random
import uuid
import os
import yaml

# 任务存储
tasks = {}
tasks_lock = threading.Lock()

# 任务状态枚举
TASK_STATUS = {
    "PENDING": "pending",  # 等待中
    "PROCESSING": "processing",  # 处理中
    "COMPLETED": "completed",  # 已完成
    "FAILED": "failed"  # 失败
}

# 尝试从根目录的 config.yaml 读取 base_url 与 workflow 文件配置，优先使用环境变量 COMFYUI_BASE_URL
COMFYUI_URL = os.getenv('COMFYUI_BASE_URL')
if not COMFYUI_URL:
    try:
        with open('config.yaml', 'r', encoding='utf-8') as f:
            cfg = yaml.safe_load(f)
        comfy_cfg = cfg.get('comfyui', {}) if isinstance(cfg, dict) else {}
        COMFYUI_URL = comfy_cfg.get('base_url', 'http://127.0.0.1:8000')
    except Exception:
        COMFYUI_URL = 'http://127.0.0.1:8000'

class GenerationTask:
    """图像生成任务类"""
    def __init__(self, api_json_file, prompt, titles=[], content="", api_type=0, image_name="" ):
        self.api_json_file=api_json_file
        self.api_type=api_type
        self.image_name=image_name
        self.task_id = str(uuid.uuid4())
        self.titles=titles
        self.prompt = prompt
        self.content = content
        self.status = TASK_STATUS["PENDING"]
        self.created_at = datetime.now()
        self.updated_at = datetime.now()
        self.progress = 0
        self.image_data = None
        self.error_message = None
        self.comfyui_prompt_id = None
        self.thread = None

    def update_status(self, status, progress=0, error=None):
        """更新任务状态"""
        with tasks_lock:
            self.status = status
            self.progress = progress
            self.updated_at = datetime.now()
            if error:
                self.error_message = error
    def init_workflow(self):
        try:
            with open(self.api_json_file, "r", encoding='utf-8') as f:
                workflow_template = json.load(f)
        except FileNotFoundError:
            print(f"警告: 未找到{self.api_json_file}文件")
            workflow_template = {}
        return workflow_template
    def to_dict(self):
        """转换为字典格式"""
        return {
            "task_id": self.task_id,
            "prompt": self.prompt,
            "content": self.content,
            "status": self.status,
            "progress": self.progress,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "error_message": self.error_message,
            "has_image": self.image_data is not None
        }


def generate_image_worker(task):
    """生成图像的工作线程函数"""
    try:
        task.update_status(TASK_STATUS["PROCESSING"], progress=10)

        # 准备工作流
        workflow = task.init_workflow()
        if task.api_type == 0:
            if "3" in workflow and "inputs" in workflow["3"] and "seed" in workflow["3"]["inputs"]:
                workflow["3"]["inputs"]["seed"] = random.randint(0, 4294967294)
            else:
                task.update_status(TASK_STATUS["FAILED"], error="工作流模板格式错误")
                return
            if "6" in workflow and "inputs" in workflow["6"] and "text" in workflow["6"]["inputs"]:
                workflow["6"]["inputs"]["text"] = task.prompt
            else:
                task.update_status(TASK_STATUS["FAILED"], error="工作流模板格式错误")
                return
            if "7" in workflow and "inputs" in workflow["7"] and "text" in workflow["7"]["inputs"]:
                workflow["6"]["inputs"]["text"] = task.content
            else:
                task.update_status(TASK_STATUS["FAILED"], error="工作流模板格式错误")
                return
        else:
            if "11" in workflow and "inputs" in workflow["11"] and "seed" in workflow["11"]["inputs"]:
                workflow["11"]["inputs"]["seed"] = random.randint(0, 4294967294)
            else:
                task.update_status(TASK_STATUS["FAILED"], error="工作流模板格式错误")
                return
            if "9" in workflow and "inputs" in workflow["9"] and "text" in workflow["9"]["inputs"]:
                workflow["9"]["inputs"]["text"] = task.prompt
            else:
                task.update_status(TASK_STATUS["FAILED"], error="工作流模板格式错误")
                return
            if "10" in workflow and "inputs" in workflow["10"] and "text" in workflow["10"]["inputs"]:
                workflow["10"]["inputs"]["text"] = task.content
            else:
                task.update_status(TASK_STATUS["FAILED"], error="工作流模板格式错误")
                return
            if "8" in workflow and "inputs" in workflow["8"] and "image" in workflow["8"]["inputs"]:
                workflow["8"]["inputs"]["image"] = task.image_name
            else:
                task.update_status(TASK_STATUS["FAILED"], error="工作流模板格式错误")
                return
        task.update_status(TASK_STATUS["PROCESSING"], progress=20)
        # 提交到ComfyUI
        try:
            response = requests.post(
                f"{COMFYUI_URL}/prompt",
                json={"prompt": workflow},
                timeout=30
            )

            if response.status_code != 200:
                task.update_status(TASK_STATUS["FAILED"], error=f"提交失败: HTTP {response.status_code}")
                return

            data = response.json()
            prompt_id = data.get("prompt_id")

            if not prompt_id:
                task.update_status(TASK_STATUS["FAILED"], error="没有获取到ComfyUI任务ID")
                return

            task.comfyui_prompt_id = prompt_id
            task.update_status(TASK_STATUS["PROCESSING"], progress=30)

            # 轮询检查任务状态
            max_attempts = 60  # 最多等待120秒（每2秒检查一次）
            for attempt in range(max_attempts):
                time.sleep(2)  # 每2秒检查一次

                try:
                    # 查询任务历史
                    history_response = requests.get(f"{COMFYUI_URL}/history/{prompt_id}", timeout=10)

                    if history_response.status_code == 200:
                        history = history_response.json()

                        if prompt_id in history:
                            task_info = history[prompt_id]

                            # 计算进度
                            current_progress = 30 + (attempt + 1) * 50 / max_attempts
                            task.update_status(TASK_STATUS["PROCESSING"], progress=min(current_progress, 80))

                            # 检查是否完成
                            if task_info.get("status", {}).get("completed"):
                                task.update_status(TASK_STATUS["PROCESSING"], progress=90)

                                # 获取生成的图片
                                outputs = task_info.get("outputs", {})

                                for node_id, node_output in outputs.items():
                                    if "images" in node_output:
                                        for image in node_output["images"]:
                                            filename = image["filename"]
                                            subfolder = image.get("subfolder", "")
                                            image_type = image.get("type", "output")

                                            # 构建图片URL
                                            if subfolder:
                                                image_url = f"{COMFYUI_URL}/view?filename={filename}&subfolder={subfolder}&type={image_type}"
                                            else:
                                                image_url = f"{COMFYUI_URL}/view?filename={filename}&type={image_type}"

                                            # 下载图片
                                            image_response = requests.get(image_url, timeout=30)

                                            if image_response.status_code == 200:
                                                task.image_data = image_response.content
                                                task.update_status(TASK_STATUS["COMPLETED"], progress=100)
                                                print(f"任务 {task.task_id} 完成，图像大小: {len(task.image_data)} 字节")
                                                return

                                task.update_status(TASK_STATUS["FAILED"], error="生成成功但未找到图像")
                                return

                    # 检查任务是否仍在队列中
                    queue_response = requests.get(f"{COMFYUI_URL}/queue", timeout=10)
                    if queue_response.status_code == 200:
                        queue_data = queue_response.json()
                        queue_running = queue_data.get("queue_running", [])
                        queue_pending = queue_data.get("queue_pending", [])

                        # 如果任务不在队列中且不在历史中，可能已失败
                        if (prompt_id not in [item[1] for item in queue_running] and
                                prompt_id not in [item[1] for item in queue_pending]):
                            # 最后一次检查历史
                            final_history_response = requests.get(f"{COMFYUI_URL}/history/{prompt_id}", timeout=10)
                            if final_history_response.status_code == 200:
                                final_history = final_history_response.json()
                                if prompt_id not in final_history:
                                    task.update_status(TASK_STATUS["FAILED"], error="任务已从ComfyUI队列中消失")
                                    return

                except requests.exceptions.RequestException as e:
                    print(f"查询任务状态时出错: {e}")
                    continue

            task.update_status(TASK_STATUS["FAILED"], error="生成超时")

        except requests.exceptions.RequestException as e:
            task.update_status(TASK_STATUS["FAILED"], error=f"网络请求失败: {str(e)}")
        except Exception as e:
            task.update_status(TASK_STATUS["FAILED"], error=f"生成过程中出错: {str(e)}")

    except Exception as e:
        task.update_status(TASK_STATUS["FAILED"], error=f"工作线程异常: {str(e)}")

def cleanup_old_tasks():
    """清理旧任务（每天运行一次）"""
    with tasks_lock:
        current_time = datetime.now()
        task_ids_to_remove = []

        for task_id, task in tasks.items():
            # 删除超过24小时的任务
            if (current_time - task.created_at).total_seconds() > 86400:
                task_ids_to_remove.append(task_id)

        for task_id in task_ids_to_remove:
            del tasks[task_id]

        print(f"清理了 {len(task_ids_to_remove)} 个旧任务")

image_gen_bp = Blueprint('image_gen', __name__)
@image_gen_bp.route('/create_text_task', methods=['POST'])
@login_required
def create_text_task():
    """图像生成接口
    请求体: {
        "prompt": "生成提示词",
        "content": "自定义文本内容",
        "resolution": "分辨率"
    }
    """
    data = request.get_json()
    titles = data.get('titles')
    prompt = data.get('prompt')
    content = data.get('content')
    # 创建新任务
    task = GenerationTask("./api_json/word_to_image_api.json",prompt,titles,content)

    with tasks_lock:
        tasks[task.task_id] = task

    # 启动工作线程
    task.thread = threading.Thread(target=generate_image_worker, args=(task,), daemon=True)
    task.thread.start()

    print(f"创建新任务: {task.task_id}, prompt: {prompt[:50]}...")

    return jsonify({
        "message": "任务创建成功",
        "task": task.to_dict()
    }), 202  # 202 Accepted表示已接受处理

@image_gen_bp.route('/create_image_task', methods=['POST'])
@login_required
def create_image_task():
    from model import Image
    data = request.get_json()
    titles = data.get('titles')
    image_id = data.get('image_id')
    prompt = data.get('prompt')
    content = data.get('content')
    # 1.根据前端发送的图像id将图片从mysql数据库取出来
    upload_image_url=f"{COMFYUI_URL}/upload/image"
    if image_id:
        image=Image.query.filter_by(id=image_id).first()
    # 2.使用函数将图片上传到comfyui
    file = {
        'image':(image.filename, image.image_info, 'image/png'),
    }
    response = requests.post(url=upload_image_url, files=file)
    if response.status_code != 200:
        print("图片上传comfyui失败\n")
        return
    # 3.调用图片和文本的apijson文件，修改图片名为刚才上传的图片，修改文本内容
    # 创建新任务
    task = GenerationTask("./api_json/image_to_image_api.json", prompt,titles, content,api_type=1,image_name=image.filename)

    with tasks_lock:
        tasks[task.task_id] = task

    # 启动工作线程
    task.thread = threading.Thread(target=generate_image_worker, args=(task,), daemon=True)
    task.thread.start()

    print(f"创建新任务: {task.task_id}, prompt: {prompt[:50]}...")
    return jsonify({
        "message": "任务创建成功",
        "task": task.to_dict()
    }), 202  # 202 Accepted表示已接受处理

@image_gen_bp.route('/tasks/<task_id>', methods=['GET'])
def get_task_status(task_id):
    """查询任务状态"""
    with tasks_lock:
        task = tasks.get(task_id)

    if not task:
        return jsonify({"error": "任务不存在"}), 404

    return jsonify({"task": task.to_dict()})

@image_gen_bp.route('/tasks/<task_id>/image', methods=['GET'])
@login_required
def get_task_image(task_id):
    from model import Image,ImageTitle,Title
    from extensions import db  # 从主应用模块导入 db
    """获取任务生成的图像"""
    with tasks_lock:
        task = tasks.get(task_id)

    if not task:
        return jsonify({"error": "任务不存在"}), 404

    if task.status != TASK_STATUS["COMPLETED"]:
        return jsonify({"error": "任务未完成或失败", "status": task.status}), 400

    if not task.image_data:
        return jsonify({"error": "图像数据不存在"}), 500
    new_image=Image(
        user_id=session['user_id'],
        filename=task.task_id,
        image_structure=task.content,
        image_prompt=task.prompt,
        image_info=task.image_data
    )
    # 2. 添加到数据库会话
    db.session.add(new_image)
    db.session.flush()# 获取 new_image.id 但不提交事务
    added_count=0
    for title in task.titles:
        query_title=Title.query.filter_by(title_en=title).first()
        if query_title:  # 确保标题存在
            new_imagetitle=ImageTitle(
                image_id=new_image.id,
                title_id=query_title.id,
            )
            # 2. 添加到数据库会话
            db.session.add(new_imagetitle)
            added_count += 1
        else:
            print(f"警告：标题 '{title}' 不存在，已跳过")
    # 3. 提交事务
    db.session.commit()
    print(f"图片保存成功，ID: {new_image.id}，关联了 {added_count} 个标题")

    try:
        return send_file(
            io.BytesIO(task.image_data),
            mimetype='image/png',
            as_attachment=True,
            download_name=f'generated_image_{task_id[:8]}.png'
        )
    except Exception as e:
        return jsonify({"error": f"发送图像失败: {str(e)}"}), 500

@image_gen_bp.route('/tasks', methods=['GET'])
def list_tasks():
    """批量查询任务状态"""
    try:
        task_ids = request.args.getlist('task_ids[]')

        with tasks_lock:
            if task_ids:
                # 查询指定任务
                result_tasks = {}
                for task_id in task_ids:
                    if task_id in tasks:
                        result_tasks[task_id] = tasks[task_id].to_dict()
                return jsonify({"tasks": result_tasks})
            else:
                # 查询所有任务（限制最多100个）
                all_tasks = {task_id: task.to_dict() for task_id, task in list(tasks.items())[:100]}
                return jsonify({
                    "tasks": all_tasks,
                    "total": len(tasks),
                    "count": len(all_tasks)
                })
    except Exception as e:
        return jsonify({"error": f"查询任务列表失败: {str(e)}"}), 500

@image_gen_bp.route('/image/<int:image_id>/view', methods=['GET'])
def get_image_detail(image_id):
    from model import Image
    image = Image.query.filter(Image.id==image_id).first()
    # print(image)
    return send_file(
        io.BytesIO(image.image_info),
        mimetype='image/png',
        as_attachment=False,  # 在浏览器中显示而不是下载
        download_name=f"image_{image_id}"  # 可选：指定下载时的文件名
    )

# 图片上传
@image_gen_bp.route('/image/upload', methods=['POST'])
@login_required
def upload_image():
    from model import Image
    from extensions import db
    # 检查是否有文件部分
    if 'image' not in request.files:
        return jsonify({'error': 'No file part'}), 400

    file = request.files['image']

    # 检查是否选择了文件
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400

    user_id = session["user_id"]

    # 获取原始文件名
    original_filename = file.filename

    # 读取文件二进制数据（如果需要）
    image_binary = file.read()

    # 重置文件指针（如果需要再次读取）
    file.seek(0)

    # 这里可以添加文件保存逻辑
    # 例如：file.save(os.path.join(app.config['UPLOAD_FOLDER'], original_filename))

    # 或者如果您仍然想使用二进制数据存储到数据库
    image = Image(user_id=user_id, filename=original_filename, image_info=image_binary)
    db.session.add(image)
    db.session.commit()

    return jsonify({
        'message': 'File uploaded successfully',
        'filename': original_filename,
        'user_id': user_id
    })