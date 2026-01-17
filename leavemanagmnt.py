#==================LEAVE MANAGEMENT SYSTEM=======================

import sqlite3
from datetime import date
from tabulate import tabulate

# to connect with db
conn = sqlite3.connect('leave.db')
cursor = conn.cursor()


#------------CREATE TABLES------------

# employee table
cursor.execute('''
    CREATE TABLE IF NOT EXISTS employee(
               emp_id INTEGER PRIMARY KEY AUTOINCREMENT,
               empname VARCHAR(20) NOT NULL,
               department VARCHAR(20),
               role VARCHAR(20),
               leave_balance INTEGER DEFAULT 30
)
''')


# users table
cursor.execute('''
    CREATE TABLE IF NOT EXISTS users(
               id INTEGER PRIMARY KEY AUTOINCREMENT,
               emp_id INTEGER UNIQUE,
               username VARCHAR(20) UNIQUE NOT NULL,
               password VARCHAR(20) NOT NULL,
               role varchar(15) CHECK (role IN ('employee','manager','admin')) NOT NULL,
               FOREIGN KEY(emp_id) REFERENCES employee(emp_id) ON DELETE CASCADE)
''')


# leave request table
cursor.execute('''
    CREATE TABLE IF NOT EXISTS leave_request(
               leave_id INTEGER PRIMARY KEY AUTOINCREMENT,
               emp_id INTEGER NOT NULL,
               days INTEGER NOT NULL,
               leave_type VARCHAR(20) CHECK(leave_type IN ('sick','casual','vacation')) NOT NULL,
               leave_status VARCHAR(20) CHECK(leave_status IN ('pending','approved','rejected')) DEFAULT 'pending',
               reason TEXT,
               FOREIGN KEY(emp_id) REFERENCES employee(emp_id) ON DELETE CASCADE) 
               ''')


# leave approval table
cursor.execute('''
    CREATE TABLE IF NOT EXISTS leave_approval(
               approval_id INTEGER PRIMARY KEY AUTOINCREMENT,
               leave_id INTEGER NOT NULL,
               approver_id INTEGER NOT NULL,
               action VARCHAR(15) CHECK(action IN ('approved','rejected')) NOT NULL,
               action_date DATE NOT NULL,
               FOREIGN KEY(leave_id) REFERENCES leave_request(leave_id) ON DELETE CASCADE,
               FOREIGN KEY(approver_id) REFERENCES employee(emp_id))
               ''')

conn.close()

#------------------------REGISTRATION------------------------------

# function to register
# register only if admin added your employee record
def register():
    print("\n--------------------\tREGISTRATION\t---------------------\n")
    conn = sqlite3.connect('leave.db')
    cursor = conn.cursor()
    try:
        username = input("Enter an username :").strip()
        password = input("Enter a password :").strip()
        if not username or not password:
            print("\nusername/password required⚠️\n")
            return
        role = input("Select Role (Admin/Manager/Employee) :").lower()

        if role != 'admin':
            emp_id = input("enter your employee id: ")
            # check whether employee exist in employee table or not, and not already a user
            cursor.execute('''select emp_id,role from employee WHERE emp_id = ? AND 
                        emp_id NOT IN(SELECT emp_id FROM users WHERE emp_id IS NOT NULL)''',(emp_id,))
            emp = cursor.fetchone()
            if not emp:
                print("\n❌Employee id not found.. contact admin!!\n")
                return
            else:
                cursor.execute('''
                INSERT INTO users(emp_id,username,password,role) values (?,?,?,?)''',(emp_id,username,password,role))
                print("\nuser registered successfully ✅\n")
        elif role == 'admin':
            cursor.execute('''
                INSERT INTO users(username,password,role) values (?,?,?)''',(username,password,role))
            print("user registered successfully ✅")
    except sqlite3.IntegrityError:
        print("\nusername already taken❗\n")
    except Exception as e:
        print("\nSomething went wrong⚠️ ",e)
    conn.commit()
    conn.close()

def login():
    conn = sqlite3.connect('leave.db')
    cursor = conn.cursor()
    print("\n-------------------\tLogin\t--------------------\n")
    try:
        username = input("username:")
        password = input("password:")
        if not username or not password:
            print("\nusername and password can not be empty⚠️\n")
        role = input("Enter role(admin/employee/manager):")
        if role == 'admin':
            cursor.execute('''
    SELECT id,username,role FROM users WHERE username = ? AND password =?''',(username,password))
            data = cursor.fetchone()
            if data:
                print(f'WELCOME, {data[1]}')
                return data
            else:
                print("\n❌Invalid username or password\n")
                return None
        else:
            cursor.execute('''
    SELECT id,emp_id,username,role FROM users WHERE username = ? AND password =?''',(username,password))
            data = cursor.fetchone()
            if data:
                print(f'WELCOME, {data[2]}')
                return data
            else:
                print("\n❌Invalid username or password\n")
                return None
    except:
        print("\n❌ Login Error ")

    conn.close()


#-----------------------ADMIN FUNCTIONS---------------------------

# 1.to add an employee/manager
def add_employee():
    conn = sqlite3.connect('leave.db')
    cursor = conn.cursor()

    print("\n----------Add employee / manager------------\n")
    try:
        name = input("Enter name :").strip()
        dpt = input("Enter department name :").strip()
        role = input("Enter role (Manager/Employee) :").strip().lower()
        if role not in('manager','employee'):
            print("\ninvalid role!!\n")
            return
        cursor.execute('''
    INSERT INTO employee(empname,department,role) VALUES (?,?,?)''',(name,dpt,role))
        print("\nEmployee details added successfully✅\n")
    except Exception as e:
        print("\nSomething wrong⚠️ ",e)
    conn.commit()
    conn.close()

# 2. to delete an employee
def delete_emp():
    conn = sqlite3.connect('leave.db')
    cursor = conn.cursor()
    try:
        empid = int(input("Enter employee id to delete:"))
        ch = input("Are you sure you want to delete(y/n)⚠️ :")
        if ch == 'y':
            cursor.execute('''SELECT * FROM employee WHERE emp_id = ?''',(empid,))
            data = cursor.fetchone()
            if not data:
                print("\n❌ Employee not found!!\n")
            else:
                cursor.execute('''DELETE FROM employee WHERE emp_id = ?''',(empid,))
                print(f'employee with emp id {empid} is deleted successfully✔️')
        else:
            print("\nNot deleted.\n")
    except Exception as e:
        print("\nDeletion Failed!! ",e)
    conn.commit()
    conn.close()


# 3. view all employee details
def show_emp():
    conn = sqlite3.connect('leave.db')
    cursor = conn.cursor()
    try:
        cursor.execute('''
SELECT * FROM employee
''')
        emp = cursor.fetchall()
        print("\n--------------- EMPLOYEE LIST -------------------\n")
        print(tabulate(emp,headers=["Employee_id","Emp_name","Department","Role","Leave_balance"],tablefmt="grid"))
    except Exception as e:
        print("\n❌ Failed to display..",e)
        conn.close()

# update employee details
def update_emp():
    conn = sqlite3.connect('leave.db')
    cursor = conn.cursor()
    #try:

    emp_id = int(input("Enter id of the employee: "))
    ch = int(input("What you want to update\n1. Employee name\n2. Department\n3. Role\n4. Leave balance\n Select an option :"))
    if ch == 1:
        emp_name = input("Enter new employee name: ")
        cursor.execute('''
UPDATE employee set empname = ? WHERE emp_id = ?''',(emp_name,emp_id))
        print("\nName updated✅\n")
    elif ch == 2:
        dpt = input("Enter new department name: ")
        cursor.execute('''
UPDATE employee set department = ? WHERE emp_id = ?''',(dpt,emp_id))
        print("\nDepartment updated✅\n")
    elif ch == 3:
        role = input("Enter new role: ")
        cursor.execute('''
UPDATE employee set role = ? WHERE emp_id = ?''',(role,emp_id))
        print("\nRole updated✅\n")
    elif ch == 4:
        balance = input("Enter new leave balance: ")
        cursor.execute('''
UPDATE employee set leave_balance = ? WHERE emp_id = ?''',(balance,emp_id))
        print("\nLeave balance updated✅\n")
    else:
        print("\nEnter valid an option⚠️\n")

    conn.commit()
    conn.close()


#------------------------------ ADMIN MENU ---------------------------------

def admin_menu():
    while True:
        print("\n=============\tADMIN MENU\t================\n")
        print("\n1. Add employee/manager\n2. View all employees\n3. Delete employee\n4. Update employee details\n5. Exit\n")
        ch = int(input("Select an option:"))
        if ch ==1:
            add_employee()
        elif ch == 2:
            show_emp()
        elif ch == 3:
            delete_emp()
        elif ch == 4:
            update_emp()
        elif ch == 5:
            break
        else :
            print("\ninvalid choice!!\n")


#---------------------------EMPLOYEE FUNCTIONS----------------------------

# 1. to request for leave
def leave_request(emp_id):
    conn = sqlite3.connect('leave.db')
    cursor = conn.cursor()
    print("\n------------------Leave Request-----------------\n")
    try:
        lvtype = input("Enter leave type(sick/casual/vacation):").strip().lower()
        days = int(input("How many days :"))
        reason = input("Reason:").strip()
        cursor.execute('''
    SELECT leave_balance FROM employee WHERE emp_id = ?''',(emp_id,))
        lv_balance = cursor.fetchone()
        if lv_balance[0] < days:
            print("\nSorry..No sufficient leave⚠️\n")
        else:
            cursor.execute('''INSERT INTO leave_request(emp_id,days,leave_type,reason) VALUES (?,?,?,?)''',(emp_id,days,lvtype,reason))
            print("\n✅Leave request submitted..\n")
            conn.commit()
    except Exception as e:
       print("\nSubmission failed⚠️ ",e)
    conn.close()


# 2.to view leave request and status
def view_approval(emp_id):
    conn = sqlite3.connect('leave.db')
    cursor = conn.cursor()
    try:
        cursor.execute(''' 
    SELECT l.leave_id,l.days,e.leave_balance,l.leave_type,la.approver_id,la.action,la.action_date
                    FROM leave_approval la JOIN leave_request l on l.leave_id = la.leave_id  JOIN employee e on l.emp_id = e. emp_id WHERE l.emp_id = ?''',(emp_id,))
        data = cursor.fetchall()
        if not data:
            print("\nStill Pending ⌛\n")
        else:
            print(tabulate(data,headers=["Leave id","Days","Leave balance","Leave type","Approver id","Action","Action date"],tablefmt="grid"))
    except Exception as e:
        print("\nSomething wrong⚠️ ",e)
    conn.close()


#-------------------------------- EMPLOYEE MENU --------------------------------
def employee_menu(emp_id):
    while True:
        print("\n====================\tEMPLOYEE MENU\t=============================\n")
        print("1. Request for leave\n2. view Leave status\n3. Exit\n")
        ch = int(input("Select an option:"))
        if ch == 1:
            leave_request(emp_id)
        elif ch == 2:
            view_approval(emp_id)
        elif ch == 3:
            break
        else:
            print("\nchoose a valid option⚠️\n")


# -------------------------------- MANAGER FUNCTIONS-----------------------

# 1. view pending requests
def view_pending():
    conn = sqlite3.connect('leave.db')
    cursor = conn.cursor()
    print("\n-------------------Pending Requests--------------------\n")
    cursor.execute('''
SELECT * FROM leave_request WHERE leave_status = 'pending'
''')
    request = cursor.fetchall()
    if not request:
        print("\nNo Pending Requests❗\n")
        return
    print(tabulate(request,headers=["Leave_id","Emp_id","Days","Leave type","Leave status","Reason"],tablefmt="grid"))
    
    conn.close()

# 2. approve / reject requests
def action(manager_id):
    conn = sqlite3.connect('leave.db')
    cursor = conn.cursor()
    try:
        leave_id = int(input("Enter leave ID:"))
        action = input("Approve or Reject ? (select a/r):").strip()
        cursor.execute('''SELECT emp_id,days FROM leave_request WHERE leave_id = ?''',(leave_id,) )
        lv = cursor.fetchone()
        emp_id = lv[0]
        cursor.execute('''SELECT leave_balance FROM employee WHERE emp_id = ?''',(emp_id,) )
        data = cursor.fetchone()
        balance = data[0] - lv[1]
        if action == 'a':
            status = 'Approved'
            cursor.execute('''UPDATE employee SET leave_balance =  ? WHERE emp_id = ?''',(balance,emp_id))

        else:
            status = 'Rejected'
        cursor.execute('''
    UPDATE leave_request SET leave_status = ? WHERE leave_id =?''',(status.lower(),leave_id))
        cursor.execute('''
    INSERT INTO leave_approval(leave_id,approver_id,action,action_date) VALUES (?,?,?,?)''',(leave_id,manager_id,status.lower(),date.today()))
        print(f'\n {status} ✅\n')
    except Exception as e:
        print("\nsomething wrong⚠️",e)
    conn.commit()
    conn.close()


#============================MANAGER MENU===========================

def manager_menu(manager_id):
    while True:
        print("\n=======================\tMANAGER MENU\t===========================\n")
        print("1. view pending requests\n2. approve/reject requests\n3. Exit\n")
        ch = int(input("Select an option:"))
        if ch == 1:
            view_pending()
        elif ch == 2:
            action(manager_id)
        elif ch == 3:
            break
        else:
            print("\nchoose a valid option!!\n")


# main
def main():
    while True:
        try:
            print("\n================  LEAVE MANAGEMENT SYSTEM  ===================\n")
            print("1. Register\n2. Login\n3. Logout\n")
            ch = int(input("Select an option:"))
            if ch == 1:
                register()
            elif ch == 2:
                user = login()
                if user[2] == 'admin':
                    admin_menu()
                elif user[3] == 'employee':
                    employee_menu(user[1])
                elif user[3] == 'manager':
                    manager_menu(user[1])
            elif ch ==3:
                break
            else:
                print("select valid option number!!")
        
        except Exception as e:
            print("\nSomething went wrong!! enter valid details⚠️ ,",e)

main()
