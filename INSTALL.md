# 企业知识图谱管理系统 - 安装部署文档

## 一、系统要求

### 1.1 硬件要求
- CPU: 2 核以上
- 内存: 4GB 以上
- 磁盘: 20GB 以上

### 1.2 软件要求
- **后端**: Python 3.11+, PostgreSQL 15+
- **前端**: Node.js 18+, npm 9+
- **操作系统**: Windows 10/11, Linux, macOS

---

## 二、环境准备

### 2.1 安装 Python

下载 Python 3.11 或更高版本：https://www.python.org/downloads/

安装时勾选 `Add Python to PATH`

验证安装：
```bash
python --version
```

### 2.2 安装 Node.js

下载 Node.js 18 或更高版本：https://nodejs.org/

验证安装：
```bash
node --version
npm --version
```

### 2.3 安装 PostgreSQL

#### Windows:
1. 下载 PostgreSQL：https://www.postgresql.org/download/windows/
2. 安装时设置端口为 5432
3. 设置超级用户密码

#### Linux (Ubuntu):
```bash
sudo apt update
sudo apt install postgresql postgresql-contrib
sudo systemctl start postgresql
sudo systemctl enable postgresql
```

#### 创建数据库：
```bash
psql -U postgres
CREATE DATABASE knowledge_graph;
\q
```

---

## 三、后端部署

### 3.1 安装依赖

```bash
cd backend
pip install -r requirements.txt
```

**注意**: 如果安装失败，尝试分别安装：
```bash
pip install asyncpg sqlalchemy pydantic pydantic-settings
pip install python-jose passlib python-multipart aiofiles
pip install email-validator bcrypt
```

### 3.2 配置环境变量

在 `backend` 目录下创建 `.env` 文件：

```env
# 应用设置
APP_NAME=企业知识图谱管理系统
APP_VERSION=1.0.0
DEBUG=True

# 数据库配置
POSTGRES_SERVER=localhost
POSTGRES_PORT=5432
POSTGRES_USER=postgres
POSTGRES_PASSWORD=your_password
POSTGRES_DB=knowledge_graph

# JWT 配置 (请修改为随机字符串)
SECRET_KEY=your-secret-key-change-in-production-use-openssl-rand-hex-32

# JWT 过期时间（分钟）
ACCESS_TOKEN_EXPIRE_MINUTES=30

# CORS 配置
BACKEND_CORS_ORIGINS=["http://localhost:5173","http://localhost:3000"]
```

**⚠️ 注意事项**:
- `SECRET_KEY` 必须修改为随机字符串
- `POSTGRES_PASSWORD` 改为您的 PostgreSQL 密码

### 3.3 启动后端

```bash
cd backend
python -m uvicorn main:app --reload --port 8000
```

或使用后台运行：
```bash
nohup python -m uvicorn main:app --host 0.0.0.0 --port 8000 > server.log 2>&1 &
```

验证启动：
```bash
curl http://localhost:8000/
# 返回: {"name":"企业知识图谱管理系统","version":"1.0.0","status":"running"}
```

访问 API 文档：http://localhost:8000/docs

---

## 四、前端部署

### 4.1 安装依赖

```bash
cd frontend
npm install
```

### 4.2 启动开发服务器

```bash
npm run dev
```

访问：http://localhost:5173

### 4.3 生产构建

```bash
npm run build
```

构建产物在 `dist` 目录，可部署到 Nginx 或其他 Web 服务器。

---

## 五、Nginx 部署（生产环境）

### 5.1 后端反向代理

```nginx
server {
    listen 8000;
    server_name your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

### 5.2 前端静态文件

```nginx
server {
    listen 80;
    server_name your-domain.com;
    root /var/www/knowledge-graph/dist;
    index index.html;

    location / {
        try_files $uri $uri/ /index.html;
    }
    
    location /api {
        proxy_pass http://127.0.0.1:8000;
    }
}
```

---

## 六、注意事项

### 6.1 安全注意事项

1. **修改默认密码**: 部署前务必修改 `.env` 中的 `SECRET_KEY` 和数据库密码

2. **使用 HTTPS**: 生产环境必须启用 HTTPS

3. **限制 CORS**: 生产环境修改 `BACKEND_CORS_ORIGINS` 为实际域名

4. **定期备份**: 定期备份 PostgreSQL 数据库

### 6.2 常见问题

#### Q1: 启动报错 "ModuleNotFoundError"
A: 运行 `pip install -r requirements.txt` 安装所有依赖

#### Q2: 数据库连接失败
A: 
- 检查 PostgreSQL 是否启动
- 检查 `.env` 配置是否正确
- 检查用户名和密码

#### Q3: 前端无法连接后端
A: 
- 检查后端是否在 8000 端口运行
- 检查 `vite.config.ts` 中的代理配置

#### Q4: 端口被占用
A: 
```bash
# Windows
netstat -ano | findstr 8000
taskkill /PID <pid> /F

# Linux
lsof -i:8000
kill -9 <pid>
```

### 6.3 性能优化

1. **数据库连接池**: 在 `.env` 中调整连接池大小
2. **缓存**: 可配置 Redis 缓存
3. **Gzip 压缩**: Nginx 启用 gzip 压缩

---

## 七、升级与维护

### 7.1 代码更新
```bash
git pull
cd backend && pip install -r requirements.txt
# 重启服务
```

### 7.2 数据库迁移
```bash
cd backend
alembic upgrade head
```

---

## 八、技术支持

如有问题，请检查：
1. API 文档：http://localhost:8000/docs
2. 日志输出：查看 uvicorn 控制台输出
3. 错误日志：后端运行目录下的 `server.log`

---

**文档版本**: v1.0  
**更新时间**: 2026-04-18