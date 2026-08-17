import tkinter as tk
from tkinter import ttk, messagebox, font
import json
import hashlib
import os
import sys
import shutil
import subprocess
from datetime import datetime
import ctypes

# 启用高DPI缩放
try:
    ctypes.windll.shcore.SetProcessDpiAwareness(1)
except:
    pass

def get_app_dir():
    """可写目录：打包后为 exe 所在目录，开发时为脚本目录。"""
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))

def get_resource_dir():
    """只读资源目录：打包后为 PyInstaller 临时解压目录。"""
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return sys._MEIPASS
    return get_app_dir()

def ensure_bundled_file(filename, dest_dir=None):
    """
    把打进 exe 的附属文件释放到目标目录（默认与 exe 同目录）。
    已存在则跳过，避免每次启动都复制大文件。
    """
    dest_dir = dest_dir or get_app_dir()
    dest_path = os.path.join(dest_dir, filename)
    if os.path.exists(dest_path):
        return dest_path

    src_path = os.path.join(get_resource_dir(), filename)
    if os.path.exists(src_path):
        os.makedirs(dest_dir, exist_ok=True)
        shutil.copy2(src_path, dest_path)
        return dest_path

    # 开发/旧版：再到 dist 或当前目录找
    for candidate in (
        os.path.join(get_app_dir(), "dist", filename),
        os.path.join(os.getcwd(), filename),
        os.path.join(os.getcwd(), "dist", filename),
    ):
        if os.path.exists(candidate):
            if os.path.abspath(candidate) != os.path.abspath(dest_path):
                os.makedirs(dest_dir, exist_ok=True)
                shutil.copy2(candidate, dest_path)
            return dest_path
    return dest_path

# 语言配置
LANGUAGES = {
    "en": {
        "login_title": "Login System",
        "welcome": "Welcome",
        "username": "Username",
        "password": "Password",
        "login_button": "Login",
        "register_button": "Register",
        "register_title": "Register New Account",
        "confirm_password": "Confirm Password",
        "cancel": "Cancel",
        "admin_title": "User Management System",
        "refresh": "Refresh",
        "add_user": "Add User",
        "edit_user": "Edit User",
        "delete_user": "Delete User",
        "back": "Back",
        "admin_privilege": "Admin Privilege",
        "save": "Save",
        "yes": "Yes",
        "no": "No",
        "never_login": "Never logged in",
        "error": "Error",
        "empty_field": "Username and password cannot be empty",
        "password_mismatch": "Passwords do not match",
        "user_exists": "Username already exists",
        "register_success": "Registration successful",
        "login_success": "Login successful",
        "user_not_found": "User not found",
        "wrong_password": "Wrong password",
        "delete_confirm": "Are you sure you want to delete user {}?",
        "cannot_delete_admin": "Cannot delete admin account",
        "user_deleted": "User {} deleted",
        "update_success": "User information updated",
        "language": "Language",
        "current_language": "English"
    },
    "zh": {
        "login_title": "登录系统",
        "welcome": "欢迎登录",
        "username": "用户名",
        "password": "密码",
        "login_button": "登录",
        "register_button": "注册",
        "register_title": "注册新账户",
        "confirm_password": "确认密码",
        "cancel": "取消",
        "admin_title": "用户管理系统",
        "refresh": "刷新列表",
        "add_user": "添加用户",
        "edit_user": "编辑用户",
        "delete_user": "删除用户",
        "back": "返回",
        "admin_privilege": "管理员权限",
        "save": "保存",
        "yes": "是",
        "no": "否",
        "never_login": "从未登录",
        "error": "错误",
        "empty_field": "用户名和密码不能为空",
        "password_mismatch": "两次输入的密码不一致",
        "user_exists": "用户名已存在",
        "register_success": "注册成功",
        "login_success": "登录成功",
        "user_not_found": "用户不存在",
        "wrong_password": "密码错误",
        "delete_confirm": "确定要删除用户 {} 吗？",
        "cannot_delete_admin": "不能删除管理员账户",
        "user_deleted": "用户 {} 已删除",
        "update_success": "用户信息已更新",
        "language": "语言",
        "current_language": "中文"
    }
}

# 配置（路径在运行时解析，保证与 exe 同目录）
ADMIN_USERNAME = "admin"
CONVERTER_APP_NAME = "converter_app.exe"
USERS_DB_NAME = "users.json"

def get_user_db_path():
    return os.path.join(get_app_dir(), USERS_DB_NAME)

def get_converter_app_path():
    # 优先直接使用打进主程序的转换器（在 _MEIPASS），避免再复制近百 MB
    bundled = os.path.join(get_resource_dir(), CONVERTER_APP_NAME)
    if os.path.exists(bundled):
        return bundled
    return ensure_bundled_file(CONVERTER_APP_NAME)

# 颜色方案
COLORS = {
    "background": "#f5f7fa",
    "primary": "#4e73df",
    "success": "#1cc88a",
    "danger": "#e74a3b",
    "warning": "#f6c23e",
    "text": "#5a5c69",
    "light": "#f8f9fc",
    "dark": "#5a5c69",
    "border": "#d1d3e2"
}

class LanguageManager:
    def __init__(self):
        self.current_lang = "zh"  # 默认中文
        
    def set_language(self, lang):
        self.current_lang = lang
        
    def t(self, key):
        return LANGUAGES[self.current_lang].get(key, key)

language_manager = LanguageManager()

class StyledButton(tk.Button):
    def __init__(self, master=None, **kwargs):
        super().__init__(master, **kwargs)
        self.config(
            bg=COLORS["primary"],
            fg="white",
            activebackground=COLORS["primary"],
            activeforeground="white",
            relief=tk.FLAT,
            bd=0,
            padx=15,
            pady=8,
            font=("Segoe UI", 10, "bold")
        )
        self.bind("<Enter>", self.on_enter)
        self.bind("<Leave>", self.on_leave)
    
    def on_enter(self, e):
        self.config(bg="#3a56c7")
    
    def on_leave(self, e):
        self.config(bg=COLORS["primary"])

class UserManager:
    def __init__(self):
        self.db_path = get_user_db_path()
        # 若 exe 内附带了默认 users.json，首次启动释放到同目录
        if not os.path.exists(self.db_path):
            ensure_bundled_file(USERS_DB_NAME)
        self.users = self.load_users()

    def load_users(self):
        if os.path.exists(self.db_path):
            try:
                with open(self.db_path, 'r', encoding='utf-8') as f:
                    if os.path.getsize(self.db_path) == 0:
                        return self.create_default_admin()
                    return json.load(f)
            except json.JSONDecodeError:
                return self.create_default_admin()
        return self.create_default_admin()

    def create_default_admin(self):
        admin_data = {
            ADMIN_USERNAME: {
                "password": self.hash_password("admin123"),
                "register_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "last_login": None,
                "is_admin": True
            }
        }
        self.save_users(admin_data)
        return admin_data

    def save_users(self, data=None):
        os.makedirs(os.path.dirname(self.db_path) or ".", exist_ok=True)
        with open(self.db_path, 'w', encoding='utf-8') as f:
            json.dump(data if data else self.users, f, indent=4)

    def hash_password(self, password):
        return hashlib.sha256(password.encode()).hexdigest()

    def register(self, username, password, is_admin=False):
        if username in self.users:
            return False, language_manager.t("user_exists")
        if not username or not password:
            return False, language_manager.t("empty_field")

        self.users[username] = {
            "password": self.hash_password(password),
            "register_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "last_login": None,
            "is_admin": is_admin
        }
        self.save_users()
        return True, language_manager.t("register_success")

    def login(self, username, password):
        if username not in self.users:
            return False, language_manager.t("user_not_found"), None
        if self.users[username]["password"] != self.hash_password(password):
            return False, language_manager.t("wrong_password"), None

        self.users[username]["last_login"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.save_users()
        return True, language_manager.t("login_success"), self.users[username].get("is_admin", False)

    def delete_user(self, username):
        if username == ADMIN_USERNAME:
            return False, language_manager.t("cannot_delete_admin")
        if username in self.users:
            del self.users[username]
            self.save_users()
            return True, language_manager.t("user_deleted").format(username)
        return False, language_manager.t("user_not_found")

    def update_user(self, username, new_username=None, new_password=None):
        if username not in self.users:
            return False, language_manager.t("user_not_found")

        if new_username and new_username != username:
            if new_username in self.users:
                return False, language_manager.t("user_exists")
            self.users[new_username] = self.users.pop(username)
            username = new_username

        if new_password:
            self.users[username]["password"] = self.hash_password(new_password)

        self.save_users()
        return True, language_manager.t("update_success")

    def get_all_users(self):
        return list(self.users.keys())

class StyledEntry(tk.Entry):
    def __init__(self, master=None, **kwargs):
        super().__init__(master, **kwargs)
        self.config(
            relief=tk.FLAT,
            bd=1,
            highlightthickness=1,
            highlightcolor=COLORS["primary"],
            highlightbackground=COLORS["border"],
            font=("Segoe UI", 10),
            bg="white"
        )

class RegisterDialog(tk.Toplevel):
    def __init__(self, parent, user_manager):
        super().__init__(parent)
        self.user_manager = user_manager
        self.title(language_manager.t("register_title"))
        self.geometry("400x300")
        self.resizable(False, False)
        self.configure(bg=COLORS["background"])
        
        self.create_widgets()

    def create_widgets(self):
        main_frame = tk.Frame(self, bg=COLORS["background"], padx=20, pady=20)
        main_frame.pack(expand=True, fill=tk.BOTH)

        tk.Label(main_frame, text=language_manager.t("register_title"), 
                font=("Segoe UI", 16, "bold"), 
                bg=COLORS["background"], fg=COLORS["dark"]).pack(pady=(0, 20))

        form_frame = tk.Frame(main_frame, bg=COLORS["background"])
        form_frame.pack(pady=10)

        tk.Label(form_frame, text=language_manager.t("username")+":", bg=COLORS["background"], 
                fg=COLORS["dark"], font=("Segoe UI", 10)).grid(row=0, column=0, sticky='e', pady=5)
        self.username_entry = StyledEntry(form_frame)
        self.username_entry.grid(row=0, column=1, pady=5, padx=5, sticky='ew')

        tk.Label(form_frame, text=language_manager.t("password")+":", bg=COLORS["background"], 
                fg=COLORS["dark"], font=("Segoe UI", 10)).grid(row=1, column=0, sticky='e', pady=5)
        self.password_entry = StyledEntry(form_frame, show="*")
        self.password_entry.grid(row=1, column=1, pady=5, padx=5, sticky='ew')

        tk.Label(form_frame, text=language_manager.t("confirm_password")+":", bg=COLORS["background"], 
                fg=COLORS["dark"], font=("Segoe UI", 10)).grid(row=2, column=0, sticky='e', pady=5)
        self.confirm_entry = StyledEntry(form_frame, show="*")
        self.confirm_entry.grid(row=2, column=1, pady=5, padx=5, sticky='ew')

        button_frame = tk.Frame(main_frame, bg=COLORS["background"])
        button_frame.pack(pady=20)

        StyledButton(button_frame, text=language_manager.t("register_button"), command=self.register).pack(side=tk.LEFT, padx=10)
        StyledButton(button_frame, text=language_manager.t("cancel"), command=self.destroy, 
                   bg=COLORS["danger"]).pack(side=tk.RIGHT, padx=10)

    def register(self):
        username = self.username_entry.get()
        password = self.password_entry.get()
        confirm = self.confirm_entry.get()

        if not username or not password:
            messagebox.showerror(language_manager.t("error"), language_manager.t("empty_field"), parent=self)
            return
        if password != confirm:
            messagebox.showerror(language_manager.t("error"), language_manager.t("password_mismatch"), parent=self)
            return

        success, msg = self.user_manager.register(username, password)
        messagebox.showinfo(language_manager.t("register_title"), msg, parent=self)
        if success:
            self.destroy()

class AdminApp:
    def __init__(self, root, user_manager, on_back):
        self.root = root
        self.user_manager = user_manager
        self.on_back = on_back
        
        self.setup_ui()
        self.load_users()

    def setup_ui(self):
        self.root.title(language_manager.t("admin_title"))
        self.root.geometry("1000x700")
        self.root.configure(bg=COLORS["background"])
        
        # 自定义样式
        style = ttk.Style()
        style.theme_use('clam')
        style.configure("Treeview", 
                       background=COLORS["light"],
                       fieldbackground=COLORS["light"],
                       foreground=COLORS["dark"],
                       rowheight=25,
                       font=("Segoe UI", 10))
        style.configure("Treeview.Heading", 
                       background=COLORS["primary"],
                       foreground="white",
                       font=("Segoe UI", 10, "bold"))
        style.map("Treeview", background=[('selected', COLORS["primary"])])

        # 主框架
        main_frame = tk.Frame(self.root, bg=COLORS["background"], padx=20, pady=20)
        main_frame.pack(expand=True, fill=tk.BOTH)

        # 标题
        tk.Label(main_frame, text=language_manager.t("admin_title"), 
                font=("Segoe UI", 16, "bold"), 
                bg=COLORS["background"], fg=COLORS["dark"]).pack(pady=(0, 20))

        # 用户列表
        tree_frame = tk.Frame(main_frame, bg=COLORS["background"])
        tree_frame.pack(fill=tk.BOTH, expand=True)

        self.tree = ttk.Treeview(tree_frame, columns=("username", "register_date", "last_login", "is_admin"), 
                               show="headings", selectmode="browse")
        self.tree.heading("username", text=language_manager.t("username"))
        self.tree.heading("register_date", text=language_manager.t("register_date"))
        self.tree.heading("last_login", text=language_manager.t("last_login"))
        self.tree.heading("is_admin", text=language_manager.t("admin_privilege"))
        self.tree.column("username", width=200, anchor='w')
        self.tree.column("register_date", width=200, anchor='center')
        self.tree.column("last_login", width=200, anchor='center')
        self.tree.column("is_admin", width=100, anchor='center')
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree.configure(yscrollcommand=scrollbar.set)

        # 按钮区域
        button_frame = tk.Frame(main_frame, bg=COLORS["background"])
        button_frame.pack(pady=20)

        StyledButton(button_frame, text=language_manager.t("refresh"), command=self.load_users).pack(side=tk.LEFT, padx=10)
        StyledButton(button_frame, text=language_manager.t("add_user"), command=self.add_user).pack(side=tk.LEFT, padx=10)
        StyledButton(button_frame, text=language_manager.t("edit_user"), command=self.edit_user).pack(side=tk.LEFT, padx=10)
        StyledButton(button_frame, text=language_manager.t("delete_user"), command=self.delete_user, 
                   bg=COLORS["danger"]).pack(side=tk.LEFT, padx=10)
        StyledButton(button_frame, text=language_manager.t("back"), command=self.on_back, 
                   bg=COLORS["warning"]).pack(side=tk.RIGHT, padx=10)

    def load_users(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for username in self.user_manager.get_all_users():
            user_data = self.user_manager.users[username]
            self.tree.insert("", "end", values=(
                username,
                user_data["register_date"],
                user_data["last_login"] or language_manager.t("never_login"),
                language_manager.t("yes") if user_data.get("is_admin") else language_manager.t("no")
            ))

    def add_user(self):
        AddUserDialog(self.root, self.user_manager, self.load_users)

    def edit_user(self):
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning(language_manager.t("error"), language_manager.t("select_user"), parent=self.root)
            return
        username = self.tree.item(selection[0])["values"][0]
        EditUserDialog(self.root, self.user_manager, username, self.load_users)

    def delete_user(self):
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning(language_manager.t("error"), language_manager.t("select_user"), parent=self.root)
            return
        username = self.tree.item(selection[0])["values"][0]
        if username == ADMIN_USERNAME:
            messagebox.showerror(language_manager.t("error"), language_manager.t("cannot_delete_admin"), parent=self.root)
            return
        if messagebox.askyesno(language_manager.t("confirm"), language_manager.t("delete_confirm").format(username), parent=self.root):
            success, msg = self.user_manager.delete_user(username)
            messagebox.showinfo(language_manager.t("result"), msg, parent=self.root)
            self.load_users()

class AddUserDialog(tk.Toplevel):
    def __init__(self, parent, user_manager, callback):
        super().__init__(parent)
        self.user_manager = user_manager
        self.callback = callback
        
        self.title(language_manager.t("add_user"))
        self.geometry("400x350")
        self.resizable(False, False)
        self.configure(bg=COLORS["background"])
        
        self.create_widgets()

    def create_widgets(self):
        main_frame = tk.Frame(self, bg=COLORS["background"], padx=20, pady=20)
        main_frame.pack(expand=True, fill=tk.BOTH)

        tk.Label(main_frame, text=language_manager.t("add_user"), 
                font=("Segoe UI", 16, "bold"), 
                bg=COLORS["background"], fg=COLORS["dark"]).pack(pady=(0, 20))

        form_frame = tk.Frame(main_frame, bg=COLORS["background"])
        form_frame.pack(pady=10)

        tk.Label(form_frame, text=language_manager.t("username")+":", bg=COLORS["background"], 
                fg=COLORS["dark"], font=("Segoe UI", 10)).grid(row=0, column=0, sticky='e', pady=5)
        self.username_entry = StyledEntry(form_frame)
        self.username_entry.grid(row=0, column=1, pady=5, padx=5, sticky='ew')

        tk.Label(form_frame, text=language_manager.t("password")+":", bg=COLORS["background"], 
                fg=COLORS["dark"], font=("Segoe UI", 10)).grid(row=1, column=0, sticky='e', pady=5)
        self.password_entry = StyledEntry(form_frame, show="*")
        self.password_entry.grid(row=1, column=1, pady=5, padx=5, sticky='ew')

        tk.Label(form_frame, text=language_manager.t("confirm_password")+":", bg=COLORS["background"], 
                fg=COLORS["dark"], font=("Segoe UI", 10)).grid(row=2, column=0, sticky='e', pady=5)
        self.confirm_entry = StyledEntry(form_frame, show="*")
        self.confirm_entry.grid(row=2, column=1, pady=5, padx=5, sticky='ew')

        self.is_admin_var = tk.BooleanVar()
        tk.Checkbutton(form_frame, text=language_manager.t("admin_privilege"), variable=self.is_admin_var,
                      bg=COLORS["background"], fg=COLORS["dark"], font=("Segoe UI", 10),
                      selectcolor=COLORS["light"]).grid(row=3, column=1, sticky='w', pady=5)

        button_frame = tk.Frame(main_frame, bg=COLORS["background"])
        button_frame.pack(pady=20)

        StyledButton(button_frame, text=language_manager.t("save"), command=self.save).pack(side=tk.LEFT, padx=10)
        StyledButton(button_frame, text=language_manager.t("cancel"), command=self.destroy, 
                   bg=COLORS["danger"]).pack(side=tk.RIGHT, padx=10)

    def save(self):
        username = self.username_entry.get()
        password = self.password_entry.get()
        confirm = self.confirm_entry.get()
        is_admin = self.is_admin_var.get()

        if not username or not password:
            messagebox.showerror(language_manager.t("error"), language_manager.t("empty_field"), parent=self)
            return
        if password != confirm:
            messagebox.showerror(language_manager.t("error"), language_manager.t("password_mismatch"), parent=self)
            return

        success, msg = self.user_manager.register(username, password, is_admin)
        messagebox.showinfo(language_manager.t("result"), msg, parent=self)
        if success:
            self.callback()
            self.destroy()

class EditUserDialog(tk.Toplevel):
    def __init__(self, parent, user_manager, username, callback):
        super().__init__(parent)
        self.user_manager = user_manager
        self.username = username
        self.callback = callback
        self.user_data = user_manager.users[username]
        
        self.title(f"{language_manager.t('edit_user')} - {username}")
        self.geometry("400x300")
        self.resizable(False, False)
        self.configure(bg=COLORS["background"])
        
        self.create_widgets()

    def create_widgets(self):
        main_frame = tk.Frame(self, bg=COLORS["background"], padx=20, pady=20)
        main_frame.pack(expand=True, fill=tk.BOTH)

        tk.Label(main_frame, text=f"{language_manager.t('edit_user')} - {self.username}", 
                font=("Segoe UI", 16, "bold"), 
                bg=COLORS["background"], fg=COLORS["dark"]).pack(pady=(0, 20))

        form_frame = tk.Frame(main_frame, bg=COLORS["background"])
        form_frame.pack(pady=10)

        tk.Label(form_frame, text=language_manager.t("new_username")+":", bg=COLORS["background"], 
                fg=COLORS["dark"], font=("Segoe UI", 10)).grid(row=0, column=0, sticky='e', pady=5)
        self.username_entry = StyledEntry(form_frame)
        self.username_entry.insert(0, self.username)
        self.username_entry.grid(row=0, column=1, pady=5, padx=5, sticky='ew')

        tk.Label(form_frame, text=language_manager.t("new_password")+":", bg=COLORS["background"], 
                fg=COLORS["dark"], font=("Segoe UI", 10)).grid(row=1, column=0, sticky='e', pady=5)
        self.password_entry = StyledEntry(form_frame, show="*")
        self.password_entry.grid(row=1, column=1, pady=5, padx=5, sticky='ew')

        self.is_admin_var = tk.BooleanVar(value=self.user_data.get("is_admin", False))
        tk.Checkbutton(form_frame, text=language_manager.t("admin_privilege"), variable=self.is_admin_var,
                      bg=COLORS["background"], fg=COLORS["dark"], font=("Segoe UI", 10),
                      selectcolor=COLORS["light"]).grid(row=2, column=1, sticky='w', pady=5)

        button_frame = tk.Frame(main_frame, bg=COLORS["background"])
        button_frame.pack(pady=20)

        StyledButton(button_frame, text=language_manager.t("save"), command=self.save).pack(side=tk.LEFT, padx=10)
        StyledButton(button_frame, text=language_manager.t("cancel"), command=self.destroy, 
                   bg=COLORS["danger"]).pack(side=tk.RIGHT, padx=10)

    def save(self):
        new_username = self.username_entry.get()
        new_password = self.password_entry.get()
        is_admin = self.is_admin_var.get()

        if not new_username:
            messagebox.showerror(language_manager.t("error"), language_manager.t("empty_username"), parent=self)
            return

        # 只有在密码框有输入时才更新密码
        password = new_password if new_password else None
        
        # 更新管理员状态
        self.user_manager.users[self.username]["is_admin"] = is_admin
        self.user_manager.save_users()

        success, msg = self.user_manager.update_user(self.username, new_username, password)
        messagebox.showinfo(language_manager.t("result"), msg, parent=self)
        if success:
            self.callback()
            self.destroy()

class LoginApp:
    def __init__(self, root, user_manager):
        self.root = root
        self.user_manager = user_manager
        
        self.setup_ui()
        self.center_window()

    def center_window(self):
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'+{x}+{y}')

    def setup_ui(self):
        self.root.title(language_manager.t("login_title"))
        self.root.geometry("450x400")
        self.root.resizable(False, False)
        self.root.configure(bg=COLORS["background"])
        
        # 主框架
        main_frame = tk.Frame(self.root, bg=COLORS["background"], padx=30, pady=40)
        main_frame.pack(expand=True, fill=tk.BOTH)

        # 标题
        tk.Label(main_frame, text=language_manager.t("welcome"), 
                font=("Segoe UI", 16, "bold"), 
                bg=COLORS["background"], fg=COLORS["dark"]).pack(pady=(0, 30))

        # 表单框架
        form_frame = tk.Frame(main_frame, bg=COLORS["background"])
        form_frame.pack(pady=10)

        tk.Label(form_frame, text=language_manager.t("username")+":", bg=COLORS["background"], 
                fg=COLORS["dark"], font=("Segoe UI", 12)).grid(row=0, column=0, sticky='e', pady=10)
        self.username_entry = StyledEntry(form_frame)
        self.username_entry.grid(row=0, column=1, pady=10, padx=10, sticky='ew')

        tk.Label(form_frame, text=language_manager.t("password")+":", bg=COLORS["background"], 
                fg=COLORS["dark"], font=("Segoe UI", 12)).grid(row=1, column=0, sticky='e', pady=10)
        self.password_entry = StyledEntry(form_frame, show="*")
        self.password_entry.grid(row=1, column=1, pady=10, padx=10, sticky='ew')

        # 语言切换
        lang_frame = tk.Frame(main_frame, bg=COLORS["background"])
        lang_frame.pack(pady=10)
        
        tk.Label(lang_frame, text=f"{language_manager.t('language')}:", 
                bg=COLORS["background"], fg=COLORS["dark"], 
                font=("Segoe UI", 10)).pack(side=tk.LEFT, padx=5)
        
        self.lang_var = tk.StringVar(value=language_manager.current_lang)
        lang_menu = ttk.Combobox(lang_frame, textvariable=self.lang_var, 
                               values=["zh", "en"], state="readonly",
                               font=("Segoe UI", 10), width=5)
        lang_menu.pack(side=tk.LEFT)
        lang_menu.bind("<<ComboboxSelected>>", self.change_language)

        # 按钮框架
        button_frame = tk.Frame(main_frame, bg=COLORS["background"])
        button_frame.pack(pady=30)

        StyledButton(button_frame, text=language_manager.t("login_button"), command=self.login).pack(side=tk.LEFT, padx=15)
        StyledButton(button_frame, text=language_manager.t("register_button"), command=self.show_register, 
                   bg=COLORS["success"]).pack(side=tk.RIGHT, padx=15)

    def change_language(self, event=None):
        lang = self.lang_var.get()
        language_manager.set_language(lang)
        
        # 更新当前窗口的文本
        self.root.title(language_manager.t("login_title"))
        self.children_widgets(self.root)
        
        # 显示语言切换成功的消息
        messagebox.showinfo(
            language_manager.t("language"), 
            f"{language_manager.t('current_language')}: {LANGUAGES[lang]['current_language']}"
        )
    
    def children_widgets(self, widget):
        """递归更新所有子控件的文本"""
        for child in widget.winfo_children():
            if isinstance(child, (tk.Label, tk.Button, tk.Checkbutton)):
                if 'text' in child.keys():
                    text = child.cget('text')
                    if text in LANGUAGES['en'].values() or text in LANGUAGES['zh'].values():
                        for key, value in LANGUAGES[language_manager.current_lang].items():
                            if value == text:
                                child.config(text=value)
                                break
            self.children_widgets(child)

    def login(self):
        username = self.username_entry.get()
        password = self.password_entry.get()

        if not username or not password:
            messagebox.showerror(language_manager.t("error"), language_manager.t("empty_field"), parent=self.root)
            return

        success, msg, is_admin = self.user_manager.login(username, password)
        if success:
            messagebox.showinfo(language_manager.t("login_title"), msg, parent=self.root)
            self.root.destroy()
            
            if is_admin:
                admin_root = tk.Tk()
                AdminApp(admin_root, self.user_manager, lambda: [admin_root.destroy(), show_login_screen()])
                admin_root.mainloop()
            else:
                try:
                    converter_path = get_converter_app_path()
                    if not os.path.exists(converter_path):
                        raise FileNotFoundError(
                            f"未找到 {CONVERTER_APP_NAME}，请重新打包或将其与主程序放在同一目录。"
                        )
                    subprocess.Popen(
                        [converter_path],
                        cwd=get_app_dir(),
                    )
                except Exception as e:
                    messagebox.showerror(language_manager.t("error"), f"Failed to start converter app: {e}")
                    show_login_screen()
        else:
            messagebox.showerror(language_manager.t("error"), msg, parent=self.root)

    def show_register(self):
        RegisterDialog(self.root, self.user_manager)

def show_login_screen():
    root = tk.Tk()
    LoginApp(root, UserManager())
    root.mainloop()
    
if __name__ == "__main__":
    show_login_screen()