import tkinter as tk
from tkinter import filedialog, messagebox, font
from tkinter import ttk
import os
from docx2pdf import convert as docx_to_pdf
from pdf2docx import Converter as PdfToDocxConverter
from PIL import Image
import fitz  # PyMuPDF
import ctypes

# === 高DPI设置 ===
try:
    ctypes.windll.shcore.SetProcessDpiAwareness(1)  # 启用高DPI支持
except:
    pass

# === 国际化支持 ===
LANGUAGES = {
    "zh": "中文",
    "en": "English"
}
current_lang = "zh"

TEXT = {
    "zh": {
        "title": "格式转换工具",
        "word2pdf": "Word → PDF",
        "pdf2word": "PDF → Word",
        "img2pdf": "图片 → PDF",
        "pdf2img": "PDF → 图片",
        "txt2pdf": "文本 → PDF",
        "pdf2txt": "PDF → 文本",
        "select_file": "选择文件进行转换",
        "converting": "正在转换中...",
        "success": "转换成功！",
        "error": "错误",
        "exit": "退出",
        "drag_hint": "或拖拽文件到此窗口",
        "language": "语言",
        "theme": "主题",
        "output_folder": "输出文件夹:",
        "browse": "浏览",
        "progress": "进度:",
        "word_pdf": "Word ↔ PDF",
        "img_pdf": "图片 ↔ PDF",
        "txt_pdf": "文本 ↔ PDF"
    },
    "en": {
        "title": "File Converter",
        "word2pdf": "Word → PDF",
        "pdf2word": "PDF → Word",
        "img2pdf": "Image → PDF",
        "pdf2img": "PDF → Image",
        "txt2pdf": "Text → PDF",
        "pdf2txt": "PDF → Text",
        "select_file": "Select file to convert",
        "converting": "Converting...",
        "success": "Converted successfully!",
        "error": "Error",
        "exit": "Exit",
        "drag_hint": "or drag files here",
        "language": "Language",
        "theme": "Theme",
        "output_folder": "Output folder:",
        "browse": "Browse",
        "progress": "Progress:",
        "word_pdf": "Word ↔ PDF",
        "img_pdf": "Image ↔ PDF",
        "txt_pdf": "Text ↔ PDF"
    }
}

def t(key):
    return TEXT[current_lang].get(key, key)

# === 主题颜色 ===
LIGHT_THEME = {
    "bg": "#f8f9fa",
    "fg": "#212529",
    "button_bg": "#4e73df",
    "button_fg": "#ffffff",
    "button_active": "#2e59d9",
    "highlight": "#e9ecef",
    "text": "#212529",
    "frame": "#dee2e6",
    "success": "#28a745",
    "error": "#dc3545"
}

DARK_THEME = {
    "bg": "#212529",
    "fg": "#f8f9fa",
    "button_bg": "#4e73df",
    "button_fg": "#ffffff",
    "button_active": "#2e59d9",
    "highlight": "#343a40",
    "text": "#f8f9fa",
    "frame": "#495057",
    "success": "#28a745",
    "error": "#dc3545"
}

current_theme = LIGHT_THEME

# === 字体设置 ===
def get_font(size=10, weight="normal"):
    return ("Segoe UI", size, weight) if os.name == "nt" else ("Helvetica", size, weight)

# === 转换函数 ===
def convert_file(conversion_type):
    filetypes = {
        "word2pdf": [("Word Files", "*.docx")],
        "pdf2word": [("PDF Files", "*.pdf")],
        "img2pdf": [("Image Files", "*.jpg;*.jpeg;*.png;*.gif")],
        "pdf2img": [("PDF Files", "*.pdf")],
        "txt2pdf": [("Text Files", "*.txt;*.rtf")],
        "pdf2txt": [("PDF Files", "*.pdf")]
    }

    filepath = filedialog.askopenfilename(filetypes=filetypes.get(conversion_type, [("All", "*.*")]))
    if filepath:
        start_conversion(filepath, conversion_type)

def start_conversion(filepath, conversion_type):
    show_status(t("converting"), "info")
    progress_bar.start()
    try:
        output_folder = output_folder_var.get()
        if not os.path.exists(output_folder):
            os.makedirs(output_folder)
            
        filename = os.path.basename(filepath)
        output_path = os.path.join(output_folder, filename)

        if conversion_type == "word2pdf":
            output_path = output_path.replace(".docx", ".pdf")
            docx_to_pdf(filepath, output_path)
        elif conversion_type == "pdf2word":
            output_path = output_path.replace(".pdf", "_converted.docx")
            converter = PdfToDocxConverter(filepath)
            converter.convert(output_path, start=0, end=None)
            converter.close()
        elif conversion_type == "img2pdf":
            output_path = output_path + ".pdf" if not output_path.lower().endswith('.pdf') else output_path
            image = Image.open(filepath).convert("RGB")
            image.save(output_path)
        elif conversion_type == "pdf2img":
            doc = fitz.open(filepath)
            for i, page in enumerate(doc):
                pix = page.get_pixmap()
                output_path = os.path.join(output_folder, f"{os.path.splitext(filename)[0]}_page_{i+1}.png")
                pix.save(output_path)
        elif conversion_type == "txt2pdf":
            output_path = output_path + ".pdf"
            doc = fitz.open()
            with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                text = f.read()
            page = doc.new_page()
            page.insert_text((72, 72), text, fontsize=12)
            doc.save(output_path)
            doc.close()
        elif conversion_type == "pdf2txt":
            output_path = output_path.replace(".pdf", ".txt")
            doc = fitz.open(filepath)
            text = ""
            for page in doc:
                text += page.get_text()
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(text)
        else:
            messagebox.showerror(t("error"), "不支持的文件格式")
            return

        show_status(t("success"), "success")
        progress_bar.stop()
        progress_bar['value'] = 100
    except Exception as e:
        show_status(str(e), "error")
        progress_bar.stop()
        messagebox.showerror(t("error"), str(e))

# === 拖拽支持 ===
def drop(event):
    files = app.tk.splitlist(event.data)
    if files:
        filepath = files[0]
        # 根据文件扩展名自动判断转换类型
        ext = os.path.splitext(filepath)[1].lower()
        if ext == '.docx':
            start_conversion(filepath, "word2pdf")
        elif ext == '.pdf':
            # 让用户选择PDF转换类型
            choice = messagebox.askquestion(t("title"), 
                                          t("pdf2word") + " / " + t("pdf2img") + " / " + t("pdf2txt"),
                                          icon='question')
            if choice == 'yes':
                start_conversion(filepath, "pdf2word")
            else:
                start_conversion(filepath, "pdf2img")
        elif ext in ['.jpg', '.jpeg', '.png', '.gif']:
            start_conversion(filepath, "img2pdf")
        elif ext in ['.txt', '.rtf']:
            start_conversion(filepath, "txt2pdf")

# === 状态显示 ===
def show_status(msg, status_type="info"):
    status_label.config(text=msg)
    if status_type == "success":
        status_label.config(fg=current_theme["success"])
    elif status_type == "error":
        status_label.config(fg=current_theme["error"])
    else:
        status_label.config(fg=current_theme["fg"])
    app.update_idletasks()

# === 语言切换 ===
def switch_language():
    global current_lang
    current_lang = "en" if current_lang == "zh" else "zh"
    update_labels()

def update_labels():
    app.title(t("title"))
    label_title.config(text=t("title"))
    btn_word_pdf.config(text=t("word_pdf"))
    btn_img_pdf.config(text=t("img_pdf"))
    btn_txt_pdf.config(text=t("txt_pdf"))
    btn_exit.config(text=t("exit"))
    status_label.config(text=t("drag_hint"))
    lang_btn.config(text=LANGUAGES[current_lang])
    output_label.config(text=t("output_folder"))
    browse_btn.config(text=t("browse"))
    progress_label.config(text=t("progress"))

# === 主题切换 ===
def toggle_theme():
    global current_theme
    if current_theme == LIGHT_THEME:
        current_theme = DARK_THEME
        theme_btn.config(text="☀")
    else:
        current_theme = LIGHT_THEME
        theme_btn.config(text="🌙")
    apply_theme()

def apply_theme():
    theme = current_theme
    app.config(bg=theme["bg"])
    main_frame.config(bg=theme["bg"])
    button_frame.config(bg=theme["bg"])
    bottom_frame.config(bg=theme["bg"])
    output_frame.config(bg=theme["bg"])
    control_frame.config(bg=theme["bg"])
    progress_frame.config(bg=theme["bg"])
    
    label_title.config(bg=theme["bg"], fg=theme["button_bg"])
    status_label.config(bg=theme["bg"], fg=theme["fg"])
    output_label.config(bg=theme["bg"], fg=theme["fg"])
    progress_label.config(bg=theme["bg"], fg=theme["fg"])
    
    for btn in [btn_word_pdf, btn_img_pdf, btn_txt_pdf, btn_exit, lang_btn, browse_btn]:
        btn.config(
            bg=theme["button_bg"], 
            fg=theme["button_fg"],
            activebackground=theme["button_active"],
            activeforeground=theme["button_fg"],
            relief=tk.RAISED,
            borderwidth=0,
            highlightthickness=0
        )
    
    theme_btn.config(
        bg=theme["highlight"],
        fg=theme["fg"],
        activebackground=theme["button_active"],
        activeforeground=theme["button_fg"],
        borderwidth=0
    )
    
    output_entry.config(
        bg="white",
        fg="black",
        insertbackground="black",
        highlightbackground=theme["frame"],
        highlightcolor=theme["button_bg"],
        highlightthickness=1
    )
    
    # 配置进度条样式
    style = ttk.Style()
    style.theme_use('clam')
    style.configure("Horizontal.TProgressbar",
                   background=theme["button_bg"],
                   troughcolor=theme["highlight"],
                   bordercolor=theme["frame"],
                   lightcolor=theme["button_bg"],
                   darkcolor=theme["button_bg"])

def browse_output_folder():
    folder = filedialog.askdirectory()
    if folder:
        output_folder_var.set(folder)

# === 创建子菜单 ===
def create_conversion_menu(parent, text, options):
    menubutton = tk.Menubutton(parent, text=text, relief=tk.RAISED,
                              font=get_font(12), bg=current_theme["button_bg"], fg=current_theme["button_fg"])
    menu = tk.Menu(menubutton, tearoff=0)
    
    for option in options:
        menu.add_command(label=option["text"], 
                        command=lambda opt=option["type"]: convert_file(opt))
    
    menubutton.config(menu=menu)
    return menubutton

# === UI 初始化 ===
app = tk.Tk()
app.title(t("title"))
app.geometry("650x700")

# 设置窗口图标
try:
    app.iconbitmap(default='icon.ico')  # 如果有图标文件
except:
    pass

# 拖拽支持 (Windows only)
try:
    import tkinterdnd2 as tkdnd
    app = tkdnd.TkinterDnD.Tk()
    app.drop_target_register(tkdnd.DND_FILES)
    app.dnd_bind('<<Drop>>', drop)
except:
    pass

# 主框架
main_frame = tk.Frame(app, bg=current_theme["bg"])
main_frame.pack(pady=20, padx=30, fill=tk.BOTH, expand=True)

# 标题
label_title = tk.Label(main_frame, 
                      text=t("title"), 
                      font=get_font(24, "bold"), 
                      bg=current_theme["bg"], 
                      fg=current_theme["button_bg"])
label_title.pack(pady=(0, 20))

# 输出文件夹设置
output_frame = tk.Frame(main_frame, bg=current_theme["bg"])
output_frame.pack(fill=tk.X, pady=(0, 20))

output_label = tk.Label(output_frame, 
                       text=t("output_folder"), 
                       font=get_font(10), 
                       bg=current_theme["bg"], 
                       fg=current_theme["fg"])
output_label.pack(side=tk.LEFT, padx=(0, 10))

output_folder_var = tk.StringVar(value=os.path.expanduser("~/Downloads"))
output_entry = tk.Entry(output_frame, 
                       textvariable=output_folder_var, 
                       font=get_font(10), 
                       width=40,
                       relief=tk.SOLID,
                       borderwidth=1)
output_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=3)

browse_btn = tk.Button(output_frame, 
                      text=t("browse"), 
                      command=browse_output_folder, 
                      font=get_font(10),
                      padx=15)
browse_btn.pack(side=tk.RIGHT, padx=(10, 0))

# 按钮框架
button_frame = tk.Frame(main_frame, bg=current_theme["bg"])
button_frame.pack(fill=tk.BOTH, expand=True, pady=(10, 0))

# 按钮样式
btn_style = {
    'font': get_font(12), 
    'bd': 0,
    'relief': tk.RAISED,
    'padx': 20,
    'pady': 10
}

# 创建下拉菜单按钮
btn_word_pdf = create_conversion_menu(button_frame, t("word_pdf"), [
    {"text": t("word2pdf"), "type": "word2pdf"},
    {"text": t("pdf2word"), "type": "pdf2word"}
])

btn_img_pdf = create_conversion_menu(button_frame, t("img_pdf"), [
    {"text": t("img2pdf"), "type": "img2pdf"},
    {"text": t("pdf2img"), "type": "pdf2img"}
])

btn_txt_pdf = create_conversion_menu(button_frame, t("txt_pdf"), [
    {"text": t("txt2pdf"), "type": "txt2pdf"},
    {"text": t("pdf2txt"), "type": "pdf2txt"}
])

btn_word_pdf.pack(pady=8, fill=tk.X)
btn_img_pdf.pack(pady=8, fill=tk.X)
btn_txt_pdf.pack(pady=8, fill=tk.X)

# 进度条
progress_frame = tk.Frame(main_frame, bg=current_theme["bg"])
progress_frame.pack(fill=tk.X, pady=(20, 10))

progress_label = tk.Label(progress_frame, 
                         text=t("progress"), 
                         font=get_font(10), 
                         bg=current_theme["bg"], 
                         fg=current_theme["fg"])
progress_label.pack(anchor=tk.W)

progress_bar = ttk.Progressbar(progress_frame, 
                              orient=tk.HORIZONTAL, 
                              length=100, 
                              mode='determinate',
                              style="Horizontal.TProgressbar")
progress_bar.pack(fill=tk.X, pady=(5, 0))

# 状态标签
status_label = tk.Label(main_frame, 
                       text=t("drag_hint"), 
                       font=get_font(10, "italic"), 
                       fg=current_theme["fg"], 
                       bg=current_theme["bg"])
status_label.pack(pady=(15, 0))

# 底部框架
bottom_frame = tk.Frame(app, bg=current_theme["bg"])
bottom_frame.pack(side=tk.BOTTOM, fill=tk.X, pady=(0, 20), padx=30)

btn_exit = tk.Button(bottom_frame, 
                    text=t("exit"), 
                    command=app.quit, 
                    font=get_font(10),
                    padx=20)
btn_exit.pack(side=tk.RIGHT)

# 语言和主题按钮
control_frame = tk.Frame(bottom_frame, bg=current_theme["bg"])
control_frame.pack(side=tk.LEFT)

lang_btn = tk.Button(control_frame, 
                    text=LANGUAGES[current_lang], 
                    command=switch_language, 
                    font=get_font(10),
                    padx=15)
lang_btn.pack(side=tk.LEFT, padx=5)

theme_btn = tk.Button(control_frame, 
                     text="🌙", 
                     command=toggle_theme, 
                     font=get_font(12),
                     padx=15)
theme_btn.pack(side=tk.LEFT, padx=5)

# 应用主题和更新标签
apply_theme()
update_labels()

# 窗口居中
app.update_idletasks()
width = app.winfo_width()
height = app.winfo_height()
x = (app.winfo_screenwidth() // 2) - (width // 2)
y = (app.winfo_screenheight() // 2) - (height // 2)
app.geometry(f'{width}x{height}+{x}+{y}')

app.mainloop()