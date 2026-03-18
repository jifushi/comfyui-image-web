# Comfyui-Flask-web后端项目文档

## 概览
此仓库提供基于 Flask 的后端服务，包含图像生成（通过 ComfyUI 或其它服务）、仓库管理、社区/搜索/用户等接口；并自带一个前端示例在 `my-frontend/`。项目使用 SQLAlchemy 管理数据库模型迁移。

主要目录说明：

- `app.py`：Flask 应用工厂与蓝图注册。
- `config.py`, `config.yaml`：配置文件（数据库、Flask 设置等）。请将你的 MySQL 配置信息写入 `config.yaml` 的 `mysql` 部分。
- `extensions.py`：全局扩展（db, migrate 等）。
- `model.py`：ORM 模型定义。
- `blueprints/`：按功能拆分的路由模块（image_gen、user、search、repository、community）。
- `my-frontend/`：前端示例（Vite + Vue）。

## 快速配置与本地启动（Windows PowerShell）

1. 环境准备

-  python 3.10以上，mysql，comfyui 0.7以上，node.js 24.14

2. 创建并激活 Python 虚拟环境，安装依赖：

```powershell
python -m venv .venv
 .venv\\Scripts\\Activate.ps1
pip install -r requirements.txt
```

3. 修改 `config.yaml`（重要）

- 将 `mysql` 节点替换为你自己的数据库连接信息，例如：

```yaml
mysql:
  host: 你的数据库主机
  port: 3306
  username: youruser
  password: yourpassword
  database: yourdbname

comfyui:
  base_url: "http://127.0.0.1:8000"  # ComfyUI 服务地址，部署到自己的服务器后请修改为自己的地址
```

注意需要自己创建mysql数据库，使用代码

```mysql
CREATE DATABASE IF NOT EXISTS yourdbname CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

5. 启动后端（开发环境）

```powershell
 # 设置环境变量并运行（示例）
 $env:FLASK_APP = 'app.py'
 $env:FLASK_ENV = 'development'
 flask run --host=0.0.0.0 --port=5000

# 或直接使用
python app.py
```

8. 启动前端（在另一个终端）

```powershell
cd my-frontend
npm install
npm run serve
# 通常访问 http://localhost:5173 或控制台提示的地址
```

9. 启动自己安装的comfyui应用

## 常见问题与排查

- 如果前端无法调用后端：检查 CORS 设置（`app.py` 中已配置允许 `http://localhost:8080`），确认端口与地址匹配。
- ComfyUI 交互异常：确认 `comfyui` 服务已启动并且 `base_url` 可从浏览器或 `curl` 访问。

