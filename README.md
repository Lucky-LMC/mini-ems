# mini-ems

`mini-ems` 是一个轻量级的设备/能源管理演示系统，用于配合 OpenClaw 接入流程进行快速原型验证。

## 技术栈

- Python
- FastAPI
- SQLAlchemy
- MySQL
- 原生静态前端页面

## 目录说明

- `main.py`：应用入口
- `database.py`：数据库连接与会话配置
- `init_data.py`：初始化示例数据
- `static/`：前端静态页面与样式
- `requirements.txt`：依赖列表

## 运行方式

```bash
pip install -r requirements.txt
python init_data.py
python main.py
```

## 说明

- 公开仓库默认不提交本地虚拟环境和缓存文件。
- 数据库连接建议通过环境变量覆盖本地默认值。
