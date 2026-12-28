import tkinter as tk
from tkinter import ttk


def create_login_window():
    window = tk.Tk()
    window.title("用户登录")
    window.geometry("380x300")
    window.resizable(False, False)
    window.option_add("*Font", ("Microsoft YaHei UI", 10))

    form = ttk.Frame(window, padding=(30, 22))
    form.pack(fill="both", expand=True)
    ttk.Label(form, text="用户登录", font=("Microsoft YaHei UI", 18, "bold")).pack(
        anchor="w", pady=(0, 16)
    )

    ttk.Label(form, text="账号").pack(anchor="w")
    account = ttk.Entry(form)
    account.pack(fill="x", ipady=3, pady=(4, 10))

    ttk.Label(form, text="密码").pack(anchor="w")
    password = ttk.Entry(form, show="*")
    password.pack(fill="x", ipady=3, pady=(4, 12))

    status = ttk.Label(form, text="")

    def submit(event=None):
        if not account.get().strip():
            status.configure(text="请输入账号", foreground="#B42318")
            account.focus_set()
        elif not password.get():
            status.configure(text="请输入密码", foreground="#B42318")
            password.focus_set()
        else:
            status.configure(text="输入检查通过（界面演示）", foreground="#166534")

    ttk.Button(form, text="登 录", command=submit).pack(fill="x", ipady=2)
    status.pack(anchor="w", pady=(8, 0))
    window.bind("<Return>", submit)
    account.focus_set()
    return window


if __name__ == "__main__":
    create_login_window().mainloop()
