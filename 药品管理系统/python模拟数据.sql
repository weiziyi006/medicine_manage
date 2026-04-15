create database medicine_manage
go
use medicine_manage
go
--药品信息
create table drug(
	drugID int primary key,
	drugName nvarchar(50) not null,
	drugType nvarchar(30) not null,
	price decimal(10,2) not null,
	productionDate datetime not null,
	drugPeriod int not null,
	supplier nvarchar(50)
)
--员工信息
create table employee(
	employeeID int primary key,
	employeeName nvarchar(20) not null,
	gender nvarchar(2),
	position nvarchar(30),
	phoneNumber varchar(20),
	employeeAddress nvarchar(100)
)
--客户信息
create table customer(
	customerID int primary key,
	customerName nvarchar(20) not null,
	customerGender nvarchar(2),
	phone varchar(20),
	customerAddress nvarchar(100)
)
--入库信息
create table putIn(
	putInID int primary key,
	drugID int not null foreign key (drugID) references drug (drugID),
	inNum int not null,
	inDate datetime default getdate(),
	employeeID int not null foreign key (employeeID) references employee(employeeID),
	supplier nvarchar(50),
)
--出库信息
create table getOut(
	getOutID int primary key,
	drugID int not null foreign key(drugID) references drug(drugID),
	outNum int not null,
	outDate datetime default getdate(),
	employeeID int not null foreign key(employeeID) references employee(employeeID),
	customerID int not null foreign key(customerID) references customer(customerID)
)
--库存信息
create table stock(
	stockID int primary key,
	drugID int not null foreign key(drugID) references drug(drugID) unique,
	stockNum int default 0,
	updateTime datetime default getdate()
)
go
--视图
create view v_drug_stock
as
	select d.drugID,d.drugName,d.drugType,d.price,stock.stockNum,stock.updateTime from drug d
	join stock on stock.drugID = d.drugID
go

create view v_getout
as
	select g.getOutID,d.drugName,g.outNum,g.outDate,e.employeeName,c.customerName from getOut g
	join drug d on d.drugID = g.drugID
	join employee e on e.employeeID = g.employeeID
	join customer  c on c.customerID = g.customerID
go

--索引
create nonclustered index inx_drugname on drug(drugName)
go

create nonclustered index inx_stock_drugID on stock(drugID)
go

create nonclustered index inx_getout_date on getOut(outDate)
go

create unique nonclustered index inx_employee_phone on employee(phoneNumber)
go

--触发器
create trigger putIn_update_stock on putIn after insert --入库触发器（入库时自动更新库存）
as 
	update s
	set s.stockNum = s.stockNum + i.inNum,
		s.updateTime = getdate()
	from stock s join inserted i on s.drugID = i.drugID
go

create trigger getOut_update_stock on getOut after insert --出库触发器（出库自动扣减库存）
as
	update s
	set s.stockNum = s.stockNum - i.outNum,
		s.updateTime = getdate()
	from stock s join inserted i on s.drugID = i.drugID
go

--增加数据
insert into drug (drugID,drugName,drugType,price,productionDate,drugPeriod,supplier)
values ('3031','感冒灵颗粒','感冒药','48.92','2025-12-20 23:45:56.000','60','北京同仁堂科技发展股份有限公司')
go

insert into employee (employeeID,employeeName,gender,position,phoneNumber,employeeAddress)
values ('1051','小明','男','销售员','13345678911','广东省广州市朝阳路a座 953701')
go

insert into customer (customerID,customerName,customerGender,phone,customerAddress)
values ('2101','小天','女','12375350000','北京市怀柔区玉川路b座 567843')
go

--删除数据
delete from drug where drugID = 3031
delete from employee where employeeName = '小明'
delete from customer where phone = '12375350000'

--修改数据
update drug set drugID = 3032 where drugID  = 3031
update employee set gender = '女' where phoneNumber = '13345678911'
update customer set customerName = '球球' where customerName = '小天'

--查询所有 姓王或姓张 的员工信息
select * from employee
where employeeName like '王%' or employeeName like '张%'

--查询所有感冒药的库存信息（含药品名称，库存数量，更新时间）
select drugName 药品名称,stockNum 库存数量,updateTime 更新时间 from stock 
join drug on drug.drugID = stock.drugID
where drug.drugType = '感冒药'
order by stockNum desc

--查询出库数量最高的前3的药品名称
select top 3 drugName 药品名称,sum(outNum) 出库数量 from getOut
join drug on drug.drugID = getOut.drugID
group by drugName
order by sum(outNum) desc

--查询每个供应商提供的药品种类数
select supplier 供应商,count(distinct drugID) 药品种类数 from drug
group by supplier
order by count(distinct drugID)

--通过视图查询库存不足20的药品信息
select drugID 药品编号,drugName 药品名称,stockNum 库存数量,updateTime 更新时间 from v_drug_stock
where stockNum < 10

--备份
backup database medicine_manage to disk = 'D:\SQL Server\medicine_manage_full.bak'
with
	name = 'medicine_manage 完整备份',
	description = '药品存销系统完整备份',
	init
go