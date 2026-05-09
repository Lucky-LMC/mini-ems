from database import engine, SessionLocal
from main import Base, Department, Employee, Equipment, Repair, EnergyRecord, MaintenanceLog, Alert, InspectionRecord
import random
from datetime import datetime, timedelta

def init_db():
    print("开始清空旧数据...")
    Base.metadata.drop_all(bind=engine)
    print("重新创建数据表...")
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()

    # 1. 创建部门
    depts = ["生产部", "研发部", "质检部", "维护部", "仓储部", "行政部"]
    db_depts = []
    for d in depts:
        dept = Department(name=d, headcount=random.randint(5, 20), manager=f"经理-{d[:2]}")
        db.add(dept)
        db_depts.append(dept)
    db.commit()

    # 2. 创建人员
    first_names = ["赵", "钱", "孙", "李", "周", "吴", "郑", "王", "冯", "陈", "沈", "韩", "杨", "张"]
    last_names = ["伟", "芳", "娜", "敏", "静", "强", "磊", "军", "洋", "勇", "艳", "杰", "娟", "涛"]
    
    positions = ["工程师", "技术员", "普通员工", "组长"]
    for i in range(25):
        name = random.choice(first_names) + random.choice(last_names)
        emp = Employee(
            name=name,
            emp_no=f"EMP2026{i:03d}",
            department_id=random.choice(db_depts).id,
            position=random.choice(positions),
            phone=f"1380000{i:04d}",
            join_date="2026-01-01"
        )
        db.add(emp)
    db.commit()

    # 3. 创建设备
    eq_names = ["离心式空压机", "冷却水塔", "冷水机组", "变压器A相", "成型压机", "配电柜", "数控机床", "自动封箱机"]
    db_eqs = []
    for i in range(20):
        name = random.choice(eq_names) + f" #{i+1}"
        eq = Equipment(
            name=name,
            code=f"EQ-2026-{i:03d}",
            model="X-Type" if i % 2 == 0 else "Y-Type",
            location=f"{random.randint(1,5)}号车间",
            status=random.choices(["正常", "故障", "维保中"], weights=[80, 10, 10])[0],
            manager=random.choice(first_names) + "经理"
        )
        db.add(eq)
        db_eqs.append(eq)
    db.commit()

    # 4. 报修工单
    for i in range(15):
        broken_eq = random.choice(db_eqs)
        if i < 5: broken_eq.status = "故障"
        rep = Repair(
            equipment_id=broken_eq.id,
            description=random.choice(["发出异响", "温度过高", "无法开机", "漏水漏电"]),
            reporter=random.choice(first_names) + "工",
            status=random.choice(["待处理", "处理中", "已完成"]),
            priority=random.choice(["高", "中", "低"])
        )
        db.add(rep)

    # 5. 能耗记录
    areas = ["1号车间", "2号车间", "3号车间", "办公楼", "研发中心"]
    from datetime import datetime, timedelta
    start_date = datetime.now() - timedelta(days=30)
    for i in range(60):
        record_date = start_date + timedelta(days=i//2)
        area = random.choice(areas)
        er = EnergyRecord(
            area=area,
            date=record_date.strftime("%Y-%m-%d"),
            electricity_kwh=round(random.uniform(100.0, 900.0), 2),
            water_ton=round(random.uniform(10.0, 50.0), 2),
            gas_m3=round(random.uniform(5.0, 20.0), 2)
        )
        db.add(er)

    db.commit()
    print("已成功插入模拟数据！")
    db.close()

if __name__ == "__main__":
    init_db()
