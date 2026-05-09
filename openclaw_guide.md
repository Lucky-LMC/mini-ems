# Mini-EMS 接入指南 (给小龙虾看的技能说明书)

## 背景信息
当前有一套基于 FastAPI 运行的工厂设备与能耗管理系统 (Mini-EMS)。
系统运行在 `http://localhost:8000`。

## API 接口文档

你的 `web_fetch` 工具可以调用以下 REST API 来实现真正的系统控制：

### 1. 添加新员工 (新增人员)
- **Method:** POST
- **URL:** `http://localhost:8000/api/employees`
- **Body (JSON):**
  ```json
  {
    "name": "姓名",
    "emp_no": "工号(随机)",
    "department_id": 1,
    "position": "职位",
    "phone": "电话",
    "join_date": "日期"
  }
  ```

### 2. 查阅员工列表
- **Method:** GET
- **URL:** `http://localhost:8000/api/employees`

### 3. 创建报修工单 (设备报修)
- **Method:** POST
- **URL:** `http://localhost:8000/api/repairs`
- **Body (JSON):**
  ```json
  {
    "equipment_id": 1,
    "description": "故障描述",
    "reporter": "你的名字/用户名字",
    "priority": "高/中/低"
  }
  ```

### 4. 查阅总览数据
- **Method:** GET
- **URL:** `http://localhost:8000/api/dashboard`

---
## 如何在飞书里演示给老师看？

建议的话术流程如下：

1. **你对小龙虾说：** "帮我查一下咱们公司现在有多少人和多少台设备。"
   **小龙虾的行为：** 它会通过 `web_fetch` 抓取 `/api/dashboard`，然后回答你。

2. **你对小龙虾说：** "帮我添加一个新员工，名字叫刘梦畅，工号是EMP999，部门是1，职位是高级研究员。"
   **小龙虾的行为：** 它会给 `/api/employees` 发送 POST 请求。随后，**你网页前端的人员列表会自动刷新，出现刘梦畅！**

3. **你对小龙虾说：** "一号空调发出异响，帮我下一个高优先级的报修单，报修人写老刘。"
   **小龙虾的行为：** 它会给 `/api/repairs` 发送 POST 请求。网页前端的报修列表里会立刻弹出一张新工单。
