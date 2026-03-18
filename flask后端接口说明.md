
#### 账号登录
url路由：http://127.0.0.1:5000/api/user/login
作用：前端传入账号密码，后端返回cookie，用于账号登录
后端接口详情：
```python
@user_bp.route('/login', methods=['POST'])  
def login():  
    from model import User  # 导入你的模型  
    data = request.get_json()  
    username = data.get('username')  
    password = data.get('password')  
  
    # 参数检查  
    if not username or not password:  
        return jsonify({'status': 'error', 'message': '用户名和密码不能为空'}), 400  
    try:  
        # 直接查询匹配的用户记录  
        user = User.query.filter(User.username == username, User.password == password).first()  
        # 如果用户不存在  
        if not user:  
            return jsonify({'status': 'error', 'message': '用户名或密码错误'}), 401  
  
        if user:  
            # 用户存在，将信息存入Session  
            session['user_id'] = user.id  
            session['username'] = user.username  
            session['logged_in'] = True  
  
            return jsonify({  
                'status': 'success',  
                'message': '登录成功',  
                'user': {'id': user.id, 'username': user.username}  
            })  
        else:  
            return jsonify({'status': 'error', 'message': '用户名或密码错误'}), 401  
    except Exception as e:  
        return jsonify({'status': 'error', 'message': str(e)}), 500
```

#### 账户登出
url路由：http://127.0.0.1:5000/api/user/logout
作用：前端携带cookie发送post请求，进行账户登出
后端接口详情：
```python
@user_bp.route('/logout', methods=['POST'])  
def logout():  
    """用户注销接口"""  
    session.clear()  
    return jsonify({'status': 'success', 'message': '注销成功'})
```

#### 账号注册
url路由：http://127.0.0.1:5000/api/user/posts
作用：前端发送注册注册请求，后端返回注册后的用户的cookie，（虽然不够严谨但是只是用来做测试的）。
后端接口详情：
```python
@user_bp.route('/posts', methods=['POST'])  
def create_post():  
    from extensions import db  # 从主应用模块导入 db    from model import User  # 导入你的模型  
    data = request.json  
  
    username = data.get('username')  
    password = data.get('password')  
    # 参数检查  
    if not username or not password:  
        return jsonify({'status': 'error', 'message': '用户名和密码不能为空'}), 400  
    # 创建新记录  
    new_post = User(  
        username=data.get('username'),  
        password=data.get('password'),  
    )  
  
    # 使用 db.session    db.session.add(new_post)  
    db.session.commit()  
  
    try:  
        # 直接查询匹配的用户记录  
        user = User.query.filter(User.username == username, User.password == password).first()  
        # 如果用户不存在  
        if not user:  
            return jsonify({'status': 'error', 'message': '用户名或密码错误'}), 401  
  
        if user:  
            # 用户存在，将信息存入Session  
            session['user_id'] = user.id  
            session['username'] = user.username  
            session['logged_in'] = True  
  
            return jsonify({  
                'status': 'success',  
                'message': '登录成功',  
                'user': {'id': user.id, 'username': user.username}  
            })  
        else:  
            return jsonify({'status': 'error', 'message': '用户名或密码错误'}), 401  
    except Exception as e:  
        return jsonify({'status': 'error', 'message': str(e)}), 500
```

### community路由组
#### 获取社区图片列表信息
url路由：http://127.0.0.1:5000/api/community/images
作用：前端发送请求，后端返回images列表信息，包含加载图片的url路径。
后端接口详情：
```python
@community_bp.route('/images', methods=['GET'])  
def get_community_list():  
    """社区列表接口  
    查询参数: page(默认1), per_page(默认20), sort(默认'latest')  
    """    from model import Image, Title, ImageTitle  
    from sqlalchemy.orm import joinedload  
    images = Image.query.filter_by(is_template=1) \  
        .options(joinedload(Image.titles)).all()  
    image_list = []  
    for image in images:  
        # 此时 image.titles 已经预加载，不会产生额外查询  
        titles = [title.title_cn for title in image.titles]  
        image_data = {  
            'id': image.id,  
            'user_id': image.user_id,  
            'filename': image.filename,  
            'image_structure': image.image_structure,  
            'image_prompt': image.image_prompt,  
            'is_template': image.is_template,  
            'titles': titles,  
            'file_size': len(image.image_info) if image.image_info else 0,  
            'image_url': f'/api/image_gen/image/{image.id}/view'  # 添加图片访问URL  
        }  
        image_list.append(image_data)  
    return jsonify(image_list)
```

### repository路由组
#### 获取个人仓库图片列表信息
url路由：http://127.0.0.1:5000/api/repository/images
作用：通过user_id去数据库查找与之相对应的images信息。(需要携带cookie)
后端接口详情：
```python
@repository_bp.route('/images', methods=['GET'])  
@login_required  
def get_user_repositories():  
    """个人仓库列表接口  
    查询参数: page(默认1), per_page(默认20)  
    """    from model import Image,Title,ImageTitle  
    from sqlalchemy.orm import joinedload  
  
    images = Image.query.filter_by(user_id=session["user_id"]) \  
        .options(joinedload(Image.titles)).all()  
  
    image_list = []  
    for image in images:  
        # 此时 image.titles 已经预加载，不会产生额外查询  
        titles = [title.title_cn for title in image.titles]  
        image_data = {  
            'id': image.id,  
            'user_id': image.user_id,  
            'filename': image.filename,  
            'image_structure': image.image_structure,  
            'image_prompt': image.image_prompt,  
            'is_template': image.is_template,  
            'titles': titles,  
            'file_size': len(image.image_info) if image.image_info else 0,  
            # 建议使用 url_for 动态生成  
            'image_url': f'127.0.0.1:5000/api/image_gen/image/{image.id}/view'  
        }  
        image_list.append(image_data)  
  
        return jsonify(image_list)
```

### image_gen路由组
任务结构体：
```python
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
```
#### 创建文生图任务
url路由：http://127.0.0.1:5000/api/image_gen/create_text_task
作用：创建任务，返回给前端一个task结构体信息，其中有task_id。(需要携带cookie)
后端接口详情：
```python
image_gen_bp = Blueprint('image_gen', __name__)  
@image_gen_bp.route('/create_text_task', methods=['POST'])  
@login_required  
def create_text_task():  
    """图像生成接口  
    请求体: {  
        "prompt": "生成提示词",  
        "content": "自定义文本内容",  
        "resolution": "分辨率"  
    }    """    data = request.get_json()  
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
```
调用实例：
	前端传递body结构:
```json
{
    "prompt": "(Apsara Pattern), (Bamboo Pattern), Auspicious, Wealth, Beautiful, Circular, Radial",
    "content":"需要足够漂亮",
    "titles":[
        "Apsara Pattern",
        "Bamboo Pattern"
    ]
}
```
#### 创建图生图任务
url路由：http://127.0.0.1:5000/api/image_gen/create_image_task
作用：通过数据库中已存在的图片作为基础，进行图片的二次创作，同创建文生图任务一样，返回一个task结构体，结构体中有task_id。(需要携带cookie)
后端接口详情：
```python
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
```

#### 查询任务状态
url路由：http://127.0.0.1:5000/api/image_gen/tasks/<task_id>
作用：前端对该接口进行轮询操作，查看任务的完成进度，前端将之前创建任务获得的task_id加入路由中进行访问，返回一个task结构体，里面有status，通过该字段判断task是否完成。
后端接口详情：
```python
@image_gen_bp.route('/tasks/<task_id>', methods=['GET'])  
def get_task_status(task_id):  
    """查询任务状态"""  
    with tasks_lock:  
        task = tasks.get(task_id)  
  
    if not task:  
        return jsonify({"error": "任务不存在"}), 404  
  
    return jsonify({"task": task.to_dict()})
```

#### 加载任务完成图片
url路由：http://127.0.0.1:5000/api/image_gen/tasks/<task_id>/image
作用：对完成图片生成的任务，查找图片，将图片以二进制形式传到前端。(需要携带cookie)
后端接口详情：
```python
@image_gen_bp.route('/tasks/<task_id>/image', methods=['GET'])  
@login_required  
def get_task_image(task_id):  
    from model import Image,ImageTitle,Title  
    from extensions import db  # 从主应用模块导入 db    """获取任务生成的图像"""  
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
```

#### 加载数据库图片（根据图片id）
url路由：http://127.0.0.1:5000/api/image_gen/image/<int:image_id>/view
作用：通过url获取到数据库中存储的图片，将图片以二进制形式传到前端。
后端接口详情：
```python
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
```

