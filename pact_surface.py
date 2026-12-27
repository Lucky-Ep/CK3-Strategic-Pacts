"""Position the borderless parley alongside a foreground CK3 client on Windows."""
from pact_language import tr, english
import ctypes as ct
from ctypes import wintypes as wt
import os
import tkinter as tk


class Foreground:
    """Observe only window ownership and client bounds. No keyboard hooks or game writes."""

    def __init__(self):
        user=ct.WinDLL("user32",use_last_error=True)
        kernel=ct.WinDLL("kernel32",use_last_error=True)

        def bind(lib,name,result,*args):
            fn=getattr(lib,name)
            fn.argtypes=args
            fn.restype=result
            return fn

        hwnd,boolean,dword=wt.HWND,wt.BOOL,wt.DWORD
        self.active=bind(user,"GetForegroundWindow",hwnd)
        self.top=bind(user,"GetAncestor",hwnd,hwnd,wt.UINT)
        self.owner=bind(user,"GetWindowThreadProcessId",dword,hwnd,ct.POINTER(dword))
        self.visible=bind(user,"IsWindowVisible",boolean,hwnd)
        self.iconic=bind(user,"IsIconic",boolean,hwnd)
        self.rect=bind(user,"GetClientRect",boolean,hwnd,ct.POINTER(wt.RECT))
        self.origin=bind(user,"ClientToScreen",boolean,hwnd,ct.POINTER(wt.POINT))
        self.arrange=bind(user,"SetWindowPos",boolean,hwnd,hwnd,ct.c_int,ct.c_int,ct.c_int,ct.c_int,wt.UINT)
        self.activate=bind(user,"SetForegroundWindow",boolean,hwnd)
        self.open=bind(kernel,"OpenProcess",wt.HANDLE,dword,boolean,dword)
        self.query=bind(kernel,"QueryFullProcessImageNameW",boolean,wt.HANDLE,dword,wt.LPWSTR,ct.POINTER(dword))
        self.close=bind(kernel,"CloseHandle",boolean,wt.HANDLE)
        self.game=None
        self.pid=None
        self.skipped=None

    def process(self,window):
        pid=wt.DWORD()
        if window:
            self.owner(window,ct.byref(pid))
        return pid.value

    def identify(self,window):
        pid=self.process(window)
        if not pid:
            return False
        if window==self.game and pid==self.pid:
            return True
        # After binding to CK3 there is no need to query other applications.
        if self.game and self.process(self.game)==self.pid:
            return False
        if (window,pid)==self.skipped:
            return False
        handle=self.open(0x1000,False,pid)  # PROCESS_QUERY_LIMITED_INFORMATION
        if not handle:
            return False
        try:
            size=wt.DWORD(32768)
            path=ct.create_unicode_buffer(size.value)
            if not self.query(handle,0,path,ct.byref(size)):
                return False
            if os.path.basename(path.value).casefold()!="ck3.exe":
                self.skipped=(window,pid)
                return False
            self.skipped=None
            self.game,self.pid=window,pid
            return True
        finally:
            self.close(handle)

    def bounds(self,panel):
        window=self.active()
        if not window:
            return None
        if window!=panel and not self.identify(window):
            return None
        game=self.game
        if not game or not self.visible(game) or self.iconic(game) or self.process(game)!=self.pid:
            return None
        rect=wt.RECT()
        origin=wt.POINT()
        if not self.rect(game,ct.byref(rect)) or not self.origin(game,ct.byref(origin)):
            return None
        if rect.right<420 or rect.bottom<440:
            return None
        return origin.x,origin.y,rect.right,rect.bottom

    def give_back(self,panel):
        if self.active()==panel and self.game and self.process(self.game)==self.pid and not self.iconic(self.game):
            self.activate(self.game)


class ParleySurface:
    """An independent Tk toplevel. The configuration window remains minimized."""

    def __init__(self,root,system):
        self.sys=system
        self.window=win=tk.Toplevel(root)
        win.withdraw()
        win.title(tr("战略交涉 · 面谈"))
        win.overrideredirect(True)
        win.attributes("-toolwindow",True)
        win.configure(bg="#9b8150",padx=1,pady=1)
        self.body=tk.Frame(win,bg="#131c24")
        self.body.pack(fill="both",expand=True)
        self.main=tk.Frame(self.body,bg="#131c24")
        self.main.pack(fill="both",expand=True,padx=16,pady=12)
        self.tab=tk.Button(self.body,text=tr("展开面谈"),command=self.toggle,bg="#192933",
                           fg="#edd097",activebackground="#35424b",activeforeground="#ffdf9c",
                           relief="flat",cursor="hand2",font=("Segoe UI" if english() else "Microsoft YaHei UI",10,"bold"))
        self.left=False
        self.folded=False
        self.last=None
        self.shown=False
        self.wrap=[]
        win.update_idletasks()
        self.hwnd=system.top(win.winfo_id(),2) or win.winfo_id()  # GA_ROOT
        win.bind("<Escape>",self.escape)
        win.protocol("WM_DELETE_WINDOW",self.escape)
        self.suspended=False

    def escape(self,event=None):
        if not self.folded:
            self.toggle()
        return "break"

    def toggle(self):
        self.folded=not self.folded
        if self.folded:
            self.sys.give_back(self.hwnd)
            self.main.pack_forget()
            self.tab.pack(fill="both",expand=True)
        else:
            self.tab.pack_forget()
            self.main.pack(fill="both",expand=True,padx=16,pady=12)
        self.last=None
        self.sync()

    def flip(self):
        self.left=not self.left
        self.sync()

    def recall(self):
        self.suspended=False
        self.last=None
        if self.folded:
            self.toggle()
        else:
            self.sync()

    def retire(self):
        self.suspended=True
        if self.hwnd:
            self.sys.give_back(self.hwnd)
            self.window.withdraw()
        self.last=None
        self.shown=False

    def sync(self):
        if not self.hwnd or self.suspended:
            return
        bounds=self.sys.bounds(self.hwnd)
        if not bounds:
            if self.shown:
                self.window.withdraw()
                self.shown=False
                self.last=None
            return
        x,y,w,h=bounds
        pad=min(28,max(8,round(w*.012)))
        width=min(w-pad*2,max(444,min(568,round(w*.30))))
        height=min(h-pad*2,max(614,min(784,round(h*.83))))
        if self.folded:
            width,height=120,42
        px=x+pad if self.left else x+w-width-pad
        py=y+(h-height)//2
        layout=(px,py,width,height)
        if layout==self.last and self.shown:
            return
        for item in self.wrap:
            if not self.folded:
                item.configure(wraplength=width-54)
        win=self.window
        win.geometry(f"{width}x{height}+{max(px,0)}+{max(py,0)}")
        win.update_idletasks()
        if not self.sys.bounds(self.hwnd):
            self.last=None
            return
        if not self.shown:
            win.deiconify()
            win.attributes("-topmost",True)
            self.shown=True
        # Screen coordinates may be negative on monitors to the left or above the primary.
        self.hwnd=self.sys.top(win.winfo_id(),2) or win.winfo_id()
        if not self.sys.arrange(self.hwnd,-1,px,py,width,height,0x0010):  # HWND_TOPMOST / SWP_NOACTIVATE
            raise OSError("Cannot position parley")
        self.last=layout

    def dispose(self):
        if self.hwnd:
            self.sys.give_back(self.hwnd)
            self.hwnd=None
            self.window.destroy()
