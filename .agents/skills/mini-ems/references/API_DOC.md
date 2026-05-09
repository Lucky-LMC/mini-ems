# Mini-EMS 写操作接口参考

- 基础地址：`http://127.0.0.1:8000/api`
- 工具：`curl.exe`
- 数据格式：JSON

> 规则：本文件只用于新增、修改、删除操作。
> 查询、统计、分析任务不要走 GET API，统一转到数据库只读查询。

## 员工

- `POST /employees`
- `PATCH /employees/{id}`
- `DELETE /employees/{id}`

示例：

```powershell
curl.exe -X POST "http://127.0.0.1:8000/api/employees" `
  -H "Content-Type: application/json" `
  -d "{\"name\":\"张三\",\"emp_no\":\"EMP001\",\"department_id\":2,\"position\":\"运维工程师\",\"phone\":\"13800000000\"}"
```

## 设备

- `POST /equipment`
- `PATCH /equipment/{id}`
- `DELETE /equipment/{id}`

## 报修

- `POST /repairs`
- `PATCH /repairs/{id}`
- `DELETE /repairs/{id}`

示例：

```powershell
curl.exe -X POST "http://127.0.0.1:8000/api/repairs" `
  -H "Content-Type: application/json" `
  -d "{\"equipment_id\":5,\"description\":\"主轴电机过热保护\",\"reporter\":\"张三\",\"priority\":\"high\"}"
```

## 能耗

- `POST /energy`
- `DELETE /energy/{id}`

示例：

```powershell
curl.exe -X POST "http://127.0.0.1:8000/api/energy" `
  -H "Content-Type: application/json" `
  -d "{\"area\":\"生产A区\",\"date\":\"2026-04-22\",\"electricity_kwh\":450.2,\"water_ton\":15.0,\"gas_m3\":0.0}"
```
