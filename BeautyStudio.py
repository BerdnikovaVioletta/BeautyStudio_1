import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import json
import os

#файл с данными
DATA_FILE = "beauty_studio_data.json"

#работа с файлом
def load_data():
    """Загрузка данных из JSON файла"""
    if not os.path.exists(DATA_FILE):
        return {
            "users": [
                {
                    "id": 1,
                    "full_name": "Администратор",
                    "phone": "admin",
                    "password": "admin123",
                    "role": "admin"
                },
                {
                    "id": 2,
                    "full_name": "Анна Смирнова",
                    "phone": "+7(999)111-22-33",
                    "password": "master123",
                    "role": "master",
                    "specialization": "Маникюр"
                },
                {
                    "id": 3,
                    "full_name": "Елена Иванова",
                    "phone": "+7(999)444-55-66",
                    "password": "master123",
                    "role": "master",
                    "specialization": "Парикмахерские услуги"
                },
                {
                    "id": 4,
                    "full_name": "Мария Петрова",
                    "phone": "+7(999)777-88-99",
                    "password": "master123",
                    "role": "master",
                    "specialization": "Косметология"
                }
            ],
            "next_user_id": 5,
            "bookings": [],
            "next_booking_id": 1,
            "services": [
                {"id": 1, "name": "Маникюр", "category": "Ногтевой сервис", "duration": 60, "price": 1000},
                {"id": 2, "name": "Педикюр", "category": "Ногтевой сервис", "duration": 90, "price": 1500},
                {"id": 3, "name": "Стрижка", "category": "Парикмахерские услуги", "duration": 45, "price": 800},
                {"id": 4, "name": "Окрашивание", "category": "Парикмахерские услуги", "duration": 120, "price": 3000},
                {"id": 5, "name": "Чистка лица", "category": "Косметология", "duration": 60, "price": 2000}
            ],
            "master_services": [
                {"master_id": 2, "service_id": 1},  # Анна Смирнова-маникюр
                {"master_id": 2, "service_id": 2},  # Анна Смирнова-педикюр
                {"master_id": 3, "service_id": 3},  # Елена Иванова-стрижка
                {"master_id": 3, "service_id": 4},  # Елена Иванова-окрашивание
                {"master_id": 4, "service_id": 5}   # Мария Петрова-чистка лица
            ]
        }
    with open(DATA_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)

def save_data(data):
    """Сохранение данных в JSON файл"""
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

# Глобальная переменная для данных
data = load_data()

#функции для работы
#поиск по номеру телефона
def find_user_by_phone(phone):
    for user in data["users"]:
        if user["phone"] == phone:
            return user
    return None

#вход в систему
def login(phone, password):
    user = find_user_by_phone(phone)
    if not user:
        return {"success": False, "message": "Пользователь не найден"}
    if user["password"] != password:
        return {"success": False, "message": "Неверный пароль"}
    return {"success": True, "message": "Вход выполнен", "user": user}

#регистрация
def register_user(full_name, phone, password, role):
    if find_user_by_phone(phone):
        return {"success": False, "message": "Пользователь с таким номером уже зарегистрирован"}
    
    new_user = {
        "id": data["next_user_id"],
        "full_name": full_name,
        "phone": phone,
        "password": password,
        "role": role
    }
    
    if role == "master":
        new_user["specialization"] = ""

    #сохранение
    data["users"].append(new_user)
    data["next_user_id"] += 1
    save_data(data)
    return {"success": True, "message": "Регистрация успешна"}

#получение мастера
def get_masters():
    return [u for u in data["users"] if u["role"] == "master"]

#услуги мастера
def get_services_by_master(master_id):
    services = []
    for ms in data["master_services"]:
        if ms["master_id"] == master_id:
            for s in data["services"]:
                if s["id"] == ms["service_id"]:
                    services.append(s)
    return services

#писок всех услуг
def get_all_services():
    return data["services"]

#проверка слота
def check_slot_available(master_id, date, time):
    for booking in data["bookings"]:
        if (booking["master_id"] == master_id and 
            booking["date"] == date and 
            booking["time"] == time and
            booking["status"] not in ["Отменена", "Отклонена"]):
            return False
    return True

#создание записи
def create_booking(client_user_id, master_id, service_id, date, time, status="Не подтверждена"):
    # Проверка доступности слота
    if not check_slot_available(master_id, date, time):
        return {"success": False, "message": "Выбранное время занято"}
    
    new_booking = {
        "id": data["next_booking_id"],
        "client_id": client_user_id,
        "master_id": master_id,
        "service_id": service_id,
        "date": date,
        "time": time,
        "status": status
    }
    data["bookings"].append(new_booking)
    data["next_booking_id"] += 1
    save_data(data)
    return {"success": True, "message": "Запись создана", "booking": new_booking}

#получение записей
def get_bookings_by_client(client_user_id):
    result = []
    for booking in data["bookings"]:
        if booking["client_id"] == client_user_id:
            # поиск названия услуги и мастера
            service_name = "Неизвестно"
            for s in data["services"]:
                if s["id"] == booking["service_id"]:
                    service_name = s["name"]
                    break
            
            master_name = "Неизвестно"
            for m in data["users"]:
                if m["id"] == booking["master_id"]:
                    master_name = m["full_name"]
                    break
            
            result.append({
                "id": booking["id"],
                "date": booking["date"],
                "time": booking["time"],
                "status": booking["status"],
                "service_name": service_name,
                "master_name": master_name
            })
    return result

def get_all_bookings():
    result = []
    for booking in data["bookings"]:
        # Находим клиента
        client_name = "Неизвестно"
        client_phone = "Неизвестно"
        for u in data["users"]:
            if u["id"] == booking["client_id"]:
                client_name = u["full_name"]
                client_phone = u["phone"]
                break
        
        # Находим мастера
        master_name = "Неизвестно"
        for u in data["users"]:
            if u["id"] == booking["master_id"]:
                master_name = u["full_name"]
                break
        
        # Находим услугу
        service_name = "Неизвестно"
        for s in data["services"]:
            if s["id"] == booking["service_id"]:
                service_name = s["name"]
                break
        
        result.append({
            "id": booking["id"],
            "date": booking["date"],
            "time": booking["time"],
            "status": booking["status"],
            "client_name": client_name,
            "client_phone": client_phone,
            "master_name": master_name,
            "service_name": service_name
        })
    return result

#отмена записи
def cancel_booking(booking_id):
    for booking in data["bookings"]:
        if booking["id"] == booking_id:
            booking["status"] = "Отменена"
            save_data(data)
            return {"success": True, "message": "Запись отменена"}
    return {"success": False, "message": "Запись не найдена"}

#подтверждение записи
def confirm_booking(booking_id):
    for booking in data["bookings"]:
        if booking["id"] == booking_id:
            booking["status"] = "Подтверждена"
            save_data(data)
            return {"success": True, "message": "Запись подтверждена"}
    return {"success": False, "message": "Запись не найдена"}

#удаление записи
def delete_booking(booking_id):
    for i, booking in enumerate(data["bookings"]):
        if booking["id"] == booking_id:
            del data["bookings"][i]
            save_data(data)
            return {"success": True, "message": "Запись удалена"}
    return {"success": False, "message": "Запись не найдена"}


#ОКНО КЛИЕНТА

class ClientWindow:
    def __init__(self, user):
        self.user = user
        self.root = tk.Tk()
        self.root.title(f"Личный кабинет - {user['full_name']}")
        self.root.geometry("650x600")
        self.root.configure(bg='#f0f0f0')
        self.center_window()
        self.create_widgets()
    
    def center_window(self):
        w, h = 650, 600
        x = (self.root.winfo_screenwidth() // 2) - (w // 2)
        y = (self.root.winfo_screenheight() // 2) - (h // 2)
        self.root.geometry(f'{w}x{h}+{x}+{y}')
    
    def create_widgets(self):
        tk.Label(self.root, text=f"Добро пожаловать, {self.user['full_name']}!", font=("Arial", 16, "bold"), bg='#f0f0f0').pack(pady=20)
        
        # Форма записи
        frame = tk.LabelFrame(self.root, text="Новая запись", font=("Arial", 12, "bold"), bg='#f0f0f0', padx=20, pady=20)
        frame.pack(padx=20, pady=10, fill='both')
        
        tk.Label(frame, text="Мастер:", bg='#f0f0f0').grid(row=0, column=0, padx=10, pady=10, sticky='w')
        self.master_combo = ttk.Combobox(frame, width=40, state='readonly')
        self.master_combo.grid(row=0, column=1, padx=10, pady=10)
        self.master_combo.bind('<<ComboboxSelected>>', self.on_master_selected)
        
        tk.Label(frame, text="Услуга:", bg='#f0f0f0').grid(row=1, column=0, padx=10, pady=10, sticky='w')
        self.service_combo = ttk.Combobox(frame, width=40, state='readonly')
        self.service_combo.grid(row=1, column=1, padx=10, pady=10)
        
        tk.Label(frame, text="Дата (ГГГГ-ММ-ДД):", bg='#f0f0f0').grid(row=2, column=0, padx=10, pady=10, sticky='w')
        self.date_entry = tk.Entry(frame, width=42)
        self.date_entry.grid(row=2, column=1, padx=10, pady=10)
        self.date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        
        tk.Label(frame, text="Время:", bg='#f0f0f0').grid(row=3, column=0, padx=10, pady=10, sticky='w')
        self.time_combo = ttk.Combobox(frame, values=["09:00","10:00","11:00","12:00","13:00","14:00","15:00","16:00","17:00"], width=40, state='readonly')
        self.time_combo.grid(row=3, column=1, padx=10, pady=10)
        self.time_combo.current(0)
        
        tk.Button(frame, text="ЗАПИСАТЬСЯ", bg='#4CAF50', fg='white', width=20, command=self.create_booking).grid(row=4, column=0, columnspan=2, pady=20)
        
        # Загрузка мастеров
        self.load_masters()
        
        ttk.Separator(self.root, orient='horizontal').pack(fill='x', padx=20, pady=10)
        
        tk.Label(self.root, text="Мои записи", font=("Arial", 14, "bold"), bg='#f0f0f0').pack(pady=10)
        
        self.bookings_listbox = tk.Listbox(self.root, width=80, height=10, font=("Arial", 10))
        self.bookings_listbox.pack(padx=20, pady=5)
        
        tk.Button(self.root, text="✖ ОТМЕНИТЬ ВЫБРАННУЮ ЗАПИСЬ ✖", bg='#f44336', fg='white', width=30, command=self.cancel_booking).pack(pady=10)
        tk.Button(self.root, text="Выйти из аккаунта", bg='#999999', fg='white', width=15, command=self.logout).pack(pady=5)
        
        self.status_label = tk.Label(self.root, text="Готово", bg='#f0f0f0', fg='#999999')
        self.status_label.pack(side=tk.BOTTOM, pady=10)
        
        self.refresh_bookings()
    
    def load_masters(self):
        masters = get_masters()
        self.master_list = masters
        self.master_combo['values'] = [f"{m['full_name']} ({m.get('specialization', '')})" for m in masters]
        if masters:
            self.master_combo.current(0)
            self.on_master_selected(None)
    
    def on_master_selected(self, event):
        idx = self.master_combo.current()
        if idx >= 0 and self.master_list:
            master_id = self.master_list[idx]['id']
            services = get_services_by_master(master_id)
            self.service_list = services
            self.service_combo['values'] = [f"{s['name']} - {s['price']} руб. ({s['duration']} мин)" for s in services]
            if services:
                self.service_combo.current(0)
    
    def create_booking(self):
        master_idx = self.master_combo.current()
        if master_idx < 0 or not self.master_list:
            messagebox.showerror("Ошибка", "Нет доступных мастеров")
            return
        
        service_idx = self.service_combo.current()
        if service_idx < 0 or not hasattr(self, 'service_list') or not self.service_list:
            messagebox.showerror("Ошибка", "Выберите услугу")
            return
        
        master = self.master_list[master_idx]
        service = self.service_list[service_idx]
        date = self.date_entry.get().strip()
        time = self.time_combo.get()
        
        if not date:
            messagebox.showerror("Ошибка", "Введите дату")
            return
        
        result = create_booking(self.user["id"], master["id"], service["id"], date, time)
        if result["success"]:
            messagebox.showinfo("Успех", "Запись создана!")
            self.refresh_bookings()
        else:
            messagebox.showerror("Ошибка", result["message"])
    
    def refresh_bookings(self):
        self.bookings_listbox.delete(0, tk.END)
        bookings = get_bookings_by_client(self.user["id"])
        for b in bookings:
            self.bookings_listbox.insert(tk.END, f"#{b['id']} | {b['date']} {b['time']} | {b['service_name']} | Мастер: {b['master_name']} | {b['status']}")
        if not bookings:
            self.bookings_listbox.insert(tk.END, "  У вас пока нет записей")
    
    def cancel_booking(self):
        sel = self.bookings_listbox.curselection()
        if not sel:
            messagebox.showerror("Ошибка", "Выберите запись")
            return
        txt = self.bookings_listbox.get(sel[0])
        if "У вас пока нет записей" in txt:
            return
        booking_id = int(txt.split("|")[0].replace("#", "").strip())
        if messagebox.askyesno("Подтверждение", f"Отменить запись #{booking_id}?"):
            cancel_booking(booking_id)
            messagebox.showinfo("Успех", "Запись отменена")
            self.refresh_bookings()
    
    def logout(self):
        self.root.destroy()
        AuthWindow().run()
    
    def run(self):
        self.root.mainloop()


#ОКНО АДМИНИСТРАТОРА

class AdminWindow:
    def __init__(self, user):
        self.user = user
        self.root = tk.Tk()
        self.root.title(f"Панель администратора - {user['full_name']}")
        self.root.geometry("950x600")
        self.root.configure(bg='#f0f0f0')
        self.center_window()
        self.create_widgets()
    
    def center_window(self):
        w, h = 950, 600
        x = (self.root.winfo_screenwidth() // 2) - (w // 2)
        y = (self.root.winfo_screenheight() // 2) - (h // 2)
        self.root.geometry(f'{w}x{h}+{x}+{y}')
    
    def create_widgets(self):
        tk.Label(self.root, text="Панель администратора", font=("Arial", 18, "bold"), bg='#f0f0f0').pack(pady=10)
        tk.Label(self.root, text=f"Добро пожаловать, {self.user['full_name']}!", font=("Arial", 12), bg='#f0f0f0').pack(pady=5)
        
        # Таблица с записями
        columns = ("ID", "Дата", "Время", "Клиент", "Телефон", "Мастер", "Услуга", "Статус")
        self.tree = ttk.Treeview(self.root, columns=columns, show="headings", height=20)
        
        for col in columns:
            self.tree.heading(col, text=col)
            width = 80 if col == "ID" else 130
            self.tree.column(col, width=width)
        
        self.tree.pack(padx=20, pady=10, fill='both', expand=True)
        
        # Кнопки
        btn_frame = tk.Frame(self.root, bg='#f0f0f0')
        btn_frame.pack(pady=10)
        
        tk.Button(btn_frame, text="✅ Подтвердить запись", bg='#4CAF50', fg='white', command=self.confirm_booking).pack(side=tk.LEFT, padx=10)
        tk.Button(btn_frame, text="✖ Отменить запись", bg='#f44336', fg='white', command=self.cancel_booking).pack(side=tk.LEFT, padx=10)
        tk.Button(btn_frame, text="🗑 Удалить запись", bg='#FF9800', fg='white', command=self.delete_booking).pack(side=tk.LEFT, padx=10)
        tk.Button(btn_frame, text="🔄 Обновить", bg='#2196F3', fg='white', command=self.refresh_bookings).pack(side=tk.LEFT, padx=10)
        tk.Button(btn_frame, text="Выйти", bg='#999999', fg='white', command=self.logout).pack(side=tk.LEFT, padx=10)
        
        self.refresh_bookings()
    
    def refresh_bookings(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        bookings = get_all_bookings()
        for b in bookings:
            self.tree.insert("", tk.END, values=(
                b['id'], b['date'], b['time'], b['client_name'], b['client_phone'], 
                b['master_name'], b['service_name'], b['status']
            ))
    
    def get_selected_booking(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showerror("Ошибка", "Выберите запись")
            return None
        item = self.tree.item(selected[0])
        booking_id = item['values'][0]
        return booking_id
    
    def confirm_booking(self):
        booking_id = self.get_selected_booking()
        if booking_id:
            confirm_booking(booking_id)
            messagebox.showinfo("Успех", "Запись подтверждена")
            self.refresh_bookings()
    
    def cancel_booking(self):
        booking_id = self.get_selected_booking()
        if booking_id and messagebox.askyesno("Подтверждение", f"Отменить запись #{booking_id}?"):
            cancel_booking(booking_id)
            messagebox.showinfo("Успех", "Запись отменена")
            self.refresh_bookings()
    
    def delete_booking(self):
        booking_id = self.get_selected_booking()
        if booking_id and messagebox.askyesno("Подтверждение", f"Удалить запись #{booking_id}?"):
            delete_booking(booking_id)
            messagebox.showinfo("Успех", "Запись удалена")
            self.refresh_bookings()
    
    def logout(self):
        self.root.destroy()
        AuthWindow().run()
    
    def run(self):
        self.root.mainloop()


#ОКНО АВТОРИЗАЦИИ

class AuthWindow:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("BeautyStudio - Вход в систему")
        self.root.geometry("400x450")
        self.root.resizable(False, False)
        self.root.configure(bg='#f0f0f0')
        self.center_window()
        self.create_widgets()
    
    def center_window(self):
        x = (self.root.winfo_screenwidth() // 2) - 200
        y = (self.root.winfo_screenheight() // 2) - 225
        self.root.geometry(f'400x450+{x}+{y}')
    
    def create_widgets(self):
        tk.Label(self.root, text="BeautyStudio", font=("Arial", 20, "bold"), bg='#f0f0f0').pack(pady=20)
        
        self.tab_control = ttk.Notebook(self.root)
        self.login_tab = ttk.Frame(self.tab_control)
        self.register_tab = ttk.Frame(self.tab_control)
        self.tab_control.add(self.login_tab, text="Авторизация")
        self.tab_control.add(self.register_tab, text="Регистрация")
        self.tab_control.pack(expand=1, fill='both', padx=20, pady=10)
        
        self.create_login_tab()
        self.create_register_tab()
        
        self.status_label = tk.Label(self.root, text="Готово", bg='#f0f0f0', fg='#999999')
        self.status_label.pack(side=tk.BOTTOM, pady=10)
    
    def create_login_tab(self):
        frame = tk.Frame(self.login_tab, bg='#f0f0f0')
        frame.pack(pady=30)
        
        tk.Label(frame, text="Телефон:", bg='#f0f0f0').grid(row=0, column=0, padx=10, pady=10)
        self.login_phone = tk.Entry(frame, width=25)
        self.login_phone.grid(row=0, column=1, padx=10, pady=10)
        
        tk.Label(frame, text="Пароль:", bg='#f0f0f0').grid(row=1, column=0, padx=10, pady=10)
        self.login_password = tk.Entry(frame, width=25, show="*")
        self.login_password.grid(row=1, column=1, padx=10, pady=10)
        
        tk.Button(self.login_tab, text="ВОЙТИ", bg='#4CAF50', fg='white', width=20, command=self.on_login).pack(pady=20)
    
    def create_register_tab(self):
        frame = tk.Frame(self.register_tab, bg='#f0f0f0')
        frame.pack(pady=20)
        
        tk.Label(frame, text="ФИО:", bg='#f0f0f0').grid(row=0, column=0, padx=10, pady=10)
        self.reg_name = tk.Entry(frame, width=25)
        self.reg_name.grid(row=0, column=1, padx=10, pady=10)
        
        tk.Label(frame, text="Телефон:", bg='#f0f0f0').grid(row=1, column=0, padx=10, pady=10)
        self.reg_phone = tk.Entry(frame, width=25)
        self.reg_phone.grid(row=1, column=1, padx=10, pady=10)
        
        tk.Label(frame, text="Пароль:", bg='#f0f0f0').grid(row=2, column=0, padx=10, pady=10)
        self.reg_pass = tk.Entry(frame, width=25, show="*")
        self.reg_pass.grid(row=2, column=1, padx=10, pady=10)
        
        tk.Label(frame, text="Подтвердите:", bg='#f0f0f0').grid(row=3, column=0, padx=10, pady=10)
        self.reg_confirm = tk.Entry(frame, width=25, show="*")
        self.reg_confirm.grid(row=3, column=1, padx=10, pady=10)
        
        tk.Label(frame, text="Роль:", bg='#f0f0f0').grid(row=4, column=0, padx=10, pady=10)
        self.reg_role = ttk.Combobox(frame, values=["client", "master"], width=23, state='readonly')
        self.reg_role.grid(row=4, column=1, padx=10, pady=10)
        self.reg_role.current(0)
        
        tk.Button(self.register_tab, text="ЗАРЕГИСТРИРОВАТЬСЯ", bg='#2196F3', fg='white', width=20, command=self.on_register).pack(pady=20)
    
    def on_login(self):
        phone = self.login_phone.get().strip()
        pwd = self.login_password.get()
        
        if not phone or not pwd:
            messagebox.showerror("Ошибка", "Введите данные")
            return
        
        result = login(phone, pwd)
        if result["success"]:
            user = result["user"]
            messagebox.showinfo("Успех", f"Добро пожаловать, {user['full_name']}!")
            self.root.destroy()
            if user["role"] == "admin":
                AdminWindow(user).run()
            else:
                ClientWindow(user).run()
        else:
            messagebox.showerror("Ошибка", result["message"])
    
    def on_register(self):
        name = self.reg_name.get().strip()
        phone = self.reg_phone.get().strip()
        pwd = self.reg_pass.get()
        confirm = self.reg_confirm.get()
        role = self.reg_role.get()
        
        if not name or not phone or not pwd:
            messagebox.showerror("Ошибка", "Заполните все поля")
            return
        if pwd != confirm:
            messagebox.showerror("Ошибка", "Пароли не совпадают")
            return
        
        result = register_user(name, phone, pwd, role)
        if result["success"]:
            messagebox.showinfo("Успех", "Регистрация успешна! Войдите в систему.")
            self.tab_control.select(0)
            self.reg_name.delete(0, tk.END)
            self.reg_phone.delete(0, tk.END)
            self.reg_pass.delete(0, tk.END)
            self.reg_confirm.delete(0, tk.END)
        else:
            messagebox.showerror("Ошибка", result["message"])
    
    def run(self):
        self.root.mainloop()

if __name__ == "__main__":
    app = AuthWindow()
    app.run()
