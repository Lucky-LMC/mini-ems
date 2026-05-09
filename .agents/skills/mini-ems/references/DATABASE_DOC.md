# Mini-EMS 数据库参考

- Host：`127.0.0.1`
- Port：`3306`
- Database：`gc_ems_dngl`
- Username：`openclaw_read`
- Password：`openclaw_read`

示例：

```powershell
docker exec -i mysql-container mysql -uopenclaw_read -p"$env:OPENCLAW_READ_PASSWORD" mini_ems -e "SELECT 1;"
```

查询任务统一使用 `openclaw_read`。

## 核心表

- `employees`
  - `id`, `name`, `emp_no`, `department_id`, `position`, `phone`
- `equipment`
  - `id`, `name`, `code`, `model`, `location`, `status`, `manager`
- `repairs`
  - `id`, `equipment_id`, `description`, `reporter`, `status`, `priority`
- `energy_records`
  - `id`, `area`, `date`, `electricity_kwh`, `water_ton`, `gas_m3`

## SQL 模板

### 查询某区域故障设备

```sql
SELECT id, name, manager
FROM equipment
WHERE location = '4号车间'
  AND status = '故障';
```

### 统计某月总电量

```sql
SELECT SUM(electricity_kwh) AS total_elec
FROM energy_records
WHERE date LIKE '2026-04%';
```
