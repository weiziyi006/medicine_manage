import random
from xmlrpc.client import Server
from faker import Faker
import pyodbc

fake = Faker('zh_CN')
conn = pyodbc.connect(
    r'Driver={ODBC Driver 17 for SQL Server};'
    r'SERVER=localhost;'
    r'DATABASE=medicine_manage;'
    r'Trusted_Connection=yes;' #用Windows身份验证连接
    # r'UID = ;' #用户名
    # r'PWD = ;' #密码
)
cursor = conn.cursor()  #创建游标

drug_name = {
    '感冒药':['感冒灵','板蓝根','氨酚黄那敏','维C银翘','连花清瘟','复方氨酚黄那敏'],
    '退烧药':['布洛芬','阿司匹林','柴胡','安乃近','对乙酰氨基酚','萘普生'],
    '消炎药':['阿莫西林','头孢克肟','阿奇霉素','罗红霉素','甲硝锉','左氧氟沙星'],
    '止咳药':['咳特灵','川贝枇杷','急支糖浆','氨溴索','右美沙芬','复方甘草'],
    '肠胃药':['奥美拉磋','多潘立酮','铝碳酸镁','蒙脱石散','健胃消食','颠茄片'],
    '抗过敏药':['氯雷他定','扑尔敏','孟鲁司特','酮替芬','伊巴斯汀']
}
suppliers = ['扬子江药业集团有限公司','北京同仁堂科技发展股份有限公司','云南白药集团股份有限公司','哈药集团股份有限公司',
             '华润三九医药股份有限公司','修正药业集团股份有限公司']
drugFormulations = ['片','胶囊','颗粒','糖浆','口服液','滴丸','缓释片','分散片']
genders = ['男','女']
positions = ['采购员','仓库员','销售员','财务专员','部门主管','总经理']
periods = [30,60,90,120,180,360,720]  #保质期 单位（天）

drugs = [] ; employees = [] ; customers = [] # 存储药品,员工,客户 的数据
putIn = [] ; getOut = [] ; stock = []  # 入库,出库,库存 的数据

# 生成30个药品数据
def generate_drug_data():
    for i in range(1,31):
        drugID = 3000 + i
        drugType = random.choice(list(drug_name.keys()))
        generic_name = random.choice(drug_name[drugType])
        formulation = random.choice(drugFormulations)
        drugName = f'{generic_name}{formulation}'
        price = round(random.uniform(5.0,120.0),2)
        productionDate = fake.date_between(start_date = '-180d',end_date = 'today')
        drugPeriod = random.choice(periods)
        supplier = random.choice(suppliers)
        drugs.append((drugID,drugName,drugType,price,productionDate,drugPeriod,supplier))
    return drugs
# 生成50个员工数据
def generate_employee_data():
    for i in range(1,51):
        employeeID = 1000 + i
        employeeName = fake.name()
        gender = random.choice(genders)
        position = random.choice(positions)
        phoneNumber = fake.phone_number()
        employeeAddress = fake.address()
        employees.append((employeeID,employeeName,gender,position,phoneNumber,employeeAddress))
    return employees
# 生成100个客户数据
def generate_customer_data():
    for i in range(1,101):
        customerID = 2000 + i
        customerName = fake.name()
        customerGender = random.choice(genders)
        phone = fake.phone_number()
        employeeAddress = fake.address()
        customers.append((customerID,customerName,customerGender,phone,employeeAddress))
    return customers
#生成入库数据(30种药，每种药随机3-5个入库信息)
def generate_putin_data():
    putInID = 4001
    for i in range(30):
        drugID = drugs[i][0]
        for _ in range(random.randint(1,5)):
            inNum = random.randint(30,50)
            inDate = fake.date_between(start_date = '-20d',end_date = '-10d')
            employeeID = random.randint(1001,1050)
            supplier = random.choice(suppliers)
            putIn.append((putInID,drugID,inNum,inDate,employeeID,supplier))
            putInID += 1
    return putIn
# 生成出库数据(30种药，每种药随机0-3个出库信息)
def generate_getout_data():
    getOutID = 5001
    for i in range(30):
        drugID = drugs[i][0]
        for _ in range(random.randint(0,3)):
            outNum = random.randint(10,30)
            outDate = fake.date_between(start_date = '-10d',end_date = 'today')
            employeeID = random.randint(1001, 1050)
            customerID = random.choice([c[0] for c in customers])
            getOut.append((getOutID,drugID,outNum,outDate,employeeID,customerID))
            getOutID += 1
    return getOut
# 库存信息
def generate_stock_data():
    stock.clear()
    for i in range(30):
        stockID = 6001 + i
        drugID = drugs[i][0]
        # 联动入库出库计算库存数量
        total_in = sum([p[2] for p in putIn if p[1] == drugID])
        total_out = sum([g[2] for g in getOut if g[1] == drugID])
        stockNum = max(total_in - total_out,0)
        # 联动入库出库日期计算最新变动日期s
        operation_dates = []
        operation_dates += [p[3] for p in putIn if p[1] == drugID]
        operation_dates += [g[3] for g in getOut if g[1] == drugID]
        updateTime = max(operation_dates)

        stock.append((stockID,drugID,stockNum,updateTime))
    return stock
# 向数据库中插入数据
def insert_data_to_sql():
    try:
        # 插入数据
        cursor.executemany('''
            insert into drug (drugID,drugName,drugType,price,productionDate,drugPeriod,supplier)
            values (?,?,?,?,?,?,?)
            ''',drugs)
        cursor.executemany('''
            insert into employee (employeeID,employeeName,gender,position,phoneNumber,employeeAddress)
            values (?,?,?,?,?,?)
            ''',employees)
        cursor.executemany('''
            insert into customer (customerID,customerName,customerGender,phone,customerAddress)
            values (?,?,?,?,?)
            ''',customers)
        cursor.executemany('''
            insert into putIn (putInId,drugID,inNum,inDate,employeeID,supplier)
            values (?,?,?,?,?,?)
            ''',putIn)
        cursor.executemany('''
            insert into getOut (getOutID,drugID,outNum,outDate,employeeID,customerID)
            values (?,?,?,?,?,?)
            ''', getOut)
        cursor.executemany('''
            insert into stock (stockID,drugID,stockNum,updateTime)
            values (?,?,?,?)
            ''',stock)
        conn.commit()  # 操作成功，提交事务
        print('成功插入所有数据！')
    except Exception as e:
        conn.rollback()  # 操作失败，回滚
        print(f'插入数据失败:{e}')

if __name__ == '__main__':
    try:
        # 临时禁用外键约束
        cursor.execute("""alter table putIn nocheck constraint all""")
        cursor.execute("""alter table getOut nocheck constraint all""")
        cursor.execute("""alter table stock nocheck constraint all""")
        # 插入前清空表数据
        cursor.execute("""delete from stock""")
        cursor.execute("""delete from getOut""")
        cursor.execute("""delete from putIn""")
        cursor.execute("""delete from employee""")
        cursor.execute("""delete from customer""")
        cursor.execute("""delete from drug""")
        # 重启外键约束
        cursor.execute("""alter table putIn check constraint all""")
        cursor.execute("""alter table getOut check constraint all""")
        cursor.execute("""alter table stock check constraint all""")
        conn.commit()
        print('数据库清空成功！')

        generate_drug_data()
        generate_employee_data()
        generate_customer_data()
        generate_putin_data()
        generate_getout_data()
        generate_stock_data()
        print('模拟数据生成成功！')

        insert_data_to_sql()

    except Exception as e:
        conn.rollback()
        print(f'操作失败{e}')
    finally:
        cursor.close()
        conn.close() # 关闭连接