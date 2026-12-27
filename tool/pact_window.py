"""Windows companion for an opt-in CK3 military negotiation."""
import pact_language
from pact_language import tr, english
from dataclasses import replace
import ctypes
import queue
import re
import sys
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import pact_models
import time
import json
import os
from pathlib import Path
import pact_paths as paths
from pact_feed import Tail
from pact_surface import Foreground, ParleySurface
from pact_bridge import atomic, credential, save_secret, secret_path, Mailbox
from pact_models import PROVIDERS, DECISIONS, TERMS, PactError, request, context, offer, validate, dumps, draft_text, place_label, Answer, matches_quote, reviewed

MOCK = "本地模拟（不联网）"
BG = "#131c24"
PANEL = "#203141"
INK = "#f2ebda"
GOLD = "#e6c384"
MUTED = "#b4c7cf"


def valid_key(key):
    return 12<=len(key)<=512 and key.isascii() and key.isprintable() and " " not in key


def label(parent, text="", size=10, color=INK, **kw):
    return tk.Label(parent,text=text,font=("Segoe UI" if english() else "Microsoft YaHei UI",size),fg=color,bg=parent["bg"],
                    justify="left",anchor="w",**kw)


def button(parent,text,action,accent=False):
    return tk.Button(parent,text=text,command=action,bg=GOLD if accent else PANEL,
                     fg=BG if accent else INK,activebackground="#b9d7d7",activeforeground=BG,
                     font=("Segoe UI" if english() else "Microsoft YaHei UI",10,"bold"),padx=12,pady=5,relief="flat",
                     disabledforeground="#768695",cursor="hand2",bd=0)


def speaker(data):
    person=data["agent"]
    name=person["name"].split(" of ")[0]
    # Some Han names use a transcription and the character's Unicode code point in the log.
    def glyph(m):
        code=int(m[1],16)
        if english() and 0x3400<=code<=0x9fff:
            return m[0].split("_")[0]
        return chr(code) if 0x3400<=code<=0x9fff else m[0]
    name=re.sub(r"\b[A-Za-z]+_([0-9a-fA-F]{4})\b",glyph,name)
    title=person.get("title",{}).get("name")
    return ((title+"   ·   ") if title else "")+name[:34]


def display_place(item):
    # Localize static map names when the game and companion languages differ.
    if english() and item.get("id"):
        try:
            return place_label(item["id"])
        except (KeyError, PactError):
            pass
    return item.get("name") or tr("待游戏核对")


def summarize(data):
    if data["phase"]=="compose":
        return tr("尚未拟约  ·  终身合约（任一方去世即止）\n先说你的目标，军资与胜后报酬可以接着谈。")
    t = data["target"]
    place = display_place(t)
    if t["mode"]=="region":
        try:
            region = place if english() else place_label(t["id"])
        except (KeyError, PactError):
            region = tr("待游戏核对")
        place = (t["id"] if data.get("debug_ui") else region) + tr(" · 定位 ") + display_place(t["anchor"])
    if t["mode"]=="holder":
        place += " · "+t["holder"]["name"]
    title = {"region":tr("地理区"),"area":tr("法理区"),"holder":tr("持有人")}[t["mode"]]
    a = data["assessment"]
    avoid = tr("，回避")+display_place(data["avoid"]) if data.get("avoid") else ""
    preview=(f"\nCandidates {a['options']} · Troops {a['solo']} · Expected aid {a['help']}" if english()
             else f"\n可见候选 {a['options']}  ·  本部兵力 {a['solo']}  ·  预计援军 {a['help']}")
    return (f"{title}  {place}{avoid}\n" + ("Lifetime" if english() else "终身") + f"  ·  {tr(TERMS[offer(data)])}  ·  "
            + (tr("愿考虑参战") if a["intent"] else tr("未承诺参战"))
            + (preview if data.get("debug_ui") else ""))


class Companion:
    def __init__(self,root,userdir=None,auto=False):
        self.root=root
        self.surface=None
        self.system=None
        self.left=False
        self.isolated=userdir is not None
        saved={} if self.isolated else paths.preferences()
        self.userdir=userdir if self.isolated else paths.user_folder(saved)
        self.game=pact_models.GAME_DIR
        if not self.isolated:
            candidates=list(dict.fromkeys(paths.installations(saved,self.game)))
            games={g.resolve() for folder in candidates if (g:=pact_models.game_folder(folder))}
            self.game=next(iter(games)) if len(games)==1 else (candidates[0] if len(candidates)==1 else None)
        self.immersive=tk.BooleanVar(root,value=sys.platform=="win32" and not self.isolated and saved.get("overlay")!="off")
        self.login=tk.BooleanVar(root,value=not self.isolated and paths.login_state()=="on")
        # Keep the fixed-size compact panel usable with enlarged Windows fonts.
        scale=float(root.tk.call("tk","scaling"))
        if scale>1.42:
            root.tk.call("tk","scaling",1.42)
        root.configure(bg=BG)
        root.title(tr("战略交涉  ·  CK3"))
        root.geometry("530x460+48+54")
        root.minsize(460,405)
        root.report_callback_exception=self.on_error
        root.protocol("WM_DELETE_WINDOW",self.close)
        self.box=None
        self.log=None
        self.feed=None
        self.session=None
        self.log_retries=0
        provider=saved.get("provider")
        self.vendor=tk.StringVar(value=provider if provider in PROVIDERS else tr(MOCK) if provider=="offline" else "DeepSeek")
        self.epoch=0
        self.data=None
        self.results=queue.Queue()
        self.busy=False
        self.pending_quote=None
        self.listening=False
        self.sent=False
        resume=auto and self.login.get() and (provider in PROVIDERS or provider=="offline") and all(
            saved.get(k) for k in ("user_dir","game_dir"))
        # A login run must never silently migrate the mailbox to another profile.
        changed=resume and (self.userdir!=Path(saved["user_dir"]) or self.game!=Path(saved["game_dir"]))
        self.settings(note=tr("目录已更改，请核对「目录与启动」后手动开始监听。") if changed else "",
                      auto=resume and not changed)
        root.after(150,self.poll)
        root.after(100,self.track_game)

    def on_error(self,*_):
        messagebox.showerror(tr("战略交涉"),tr("操作失败。请检查回信文件和本机凭据，必要时重启伴随程序。"),parent=self.root)

    def page(self,height,show=True):
        for w in self.root.winfo_children():
            w.destroy()
        self.root.geometry(f"530x{min(height,self.root.winfo_screenheight()-108)}")
        if show:
            self.root.deiconify()
            self.root.attributes("-topmost",True)
            self.root.lift()
        frame=tk.Frame(self.root,bg=BG)
        frame.pack(fill="both",expand=True,padx=22,pady=15)
        return frame

    def directories(self):
        dialog=tk.Toplevel(self.root,bg=BG)
        dialog.title(tr("目录与启动"))
        dialog.transient(self.root)
        dialog.attributes("-topmost",True)
        dialog.resizable(False,False)
        content=tk.Frame(dialog,bg=BG,padx=18,pady=15)
        content.pack()
        def row(attr,title,help_text,valid):
            label(content,tr(title),12,GOLD).pack(fill="x")
            label(content,tr(help_text),color=MUTED,wraplength=465).pack(fill="x")
            line=tk.Frame(content,bg=BG)
            line.pack(fill="x",pady=(6,16))
            current=tk.StringVar(value=str(getattr(self,attr) or tr("请手动选择")))
            def choose():
                picked=filedialog.askdirectory(parent=dialog,mustexist=True,title=tr(title))
                if not picked:
                    return
                folder=Path(picked)
                if not valid(folder):
                    messagebox.showwarning(tr(title),tr(help_text),parent=dialog)
                    return
                setattr(self,attr,folder)
                current.set(str(folder))
            button(line,tr("选择"),choose).pack(side="right",padx=(8,0))
            tk.Entry(line,textvariable=current,state="readonly",width=61,readonlybackground=PANEL,
                     fg=INK,relief="flat").pack(side="left",fill="x",expand=True,ipady=6)
        row("userdir","CK3 用户目录","选择含 logs 和 pdx_settings.txt 等文件的目录。回信写到这里的 run。",paths.user_valid)
        row("game","CK3 安装目录","选择原版 Crusader Kings III 安装目录或里面的 game 文件夹。",pact_models.game_folder)
        state=paths.login_state()
        def disable():
            try:
                paths.set_login(False)
                self.login.set(False)
                dialog.destroy()
            except OSError:
                messagebox.showerror(tr("战略交涉"),tr("无法更改 Windows 启动项，请检查权限或启动应用设置。"),parent=dialog)
        if state in ("on","moved"):
            if state=="moved":
                label(content,tr("启动项仍指向旧位置。请先移除，再重新勾选。"),color=GOLD).pack(fill="x")
            button(content,tr("立即移除登录启动项"),disable).pack(fill="x",pady=5)
        label(content,tr("点击「开始监听」保存目录和启动选项。登录监听需已保存的密钥、环境变量或离线模拟。"),
              wraplength=470,color=MUTED).pack(fill="x",pady=8)
        button(content,tr("返回设置"),dialog.destroy,True).pack(fill="x")
        dialog.grab_set()

    def settings(self,note="",pending="",save=False,auto=False):
        self.root.title(tr("战略交涉  ·  CK3"))
        main=self.page(620,show=not auto)
        header=tk.Frame(main,bg=BG)
        header.pack(fill="x")
        def switch_language():
            mock=self.vendor.get()==tr(MOCK)
            pact_language.toggle()
            if mock:
                self.vendor.set(tr(MOCK))
            self.settings(pending=secret.get(),save=remember.get())
        button(header,"简体中文" if english() else "English",switch_language).pack(side="right")
        label(header,tr("战略交涉   /   军事合约"),17,GOLD).pack(side="left")
        label(main,tr("选择本次服务。只有在面谈中点「发送」才会调用 API。"),10,MUTED).pack(fill="x",pady=(1,13))
        menu=ttk.Combobox(main,state="readonly",values=[*PROVIDERS,tr(MOCK)],textvariable=self.vendor,
                          font=("Segoe UI" if english() else "Microsoft YaHei UI",11))
        menu.pack(fill="x")
        model=label(main,color=GOLD)
        model.pack(fill="x",pady=6)
        secret=tk.Entry(main,show="●",font=("Segoe UI",12),bg=PANEL,fg=INK,insertbackground=INK,relief="flat")
        secret.pack(fill="x",ipady=6)
        remember=tk.BooleanVar(value=False)
        check=tk.Checkbutton(main,text=tr("用 Windows 加密保存到此账户（不勾选仅本次）"),bg=BG,fg=MUTED,
            activebackground=BG,activeforeground=INK,selectcolor=PANEL,variable=remember,font=("Segoe UI" if english() else "Microsoft YaHei UI",10))
        check.pack(anchor="w",pady=6)
        tk.Checkbutton(main,text=tr("无边框面谈面板（跟随 CK3，取消勾选使用独立窗口）"),
            bg=BG,fg=GOLD,activebackground=BG,activeforeground=INK,selectcolor=PANEL,
            variable=self.immersive,font=("Segoe UI" if english() else "Microsoft YaHei UI",10)).pack(anchor="w",pady=(0,5))
        state="off" if self.isolated else paths.login_state()
        tk.Checkbutton(main,text=tr("登录 Windows 时自动监听，发起面谈时显示面板"),bg=BG,
            fg=GOLD,activebackground=BG,activeforeground=INK,selectcolor=PANEL,
            variable=self.login,state="disabled" if self.isolated or state=="unavailable" else "normal",
            font=("Segoe UI" if english() else "Microsoft YaHei UI",10)).pack(anchor="w",pady=(0,5))
        if not note and state=="moved":
            note=tr("启动项仍指向旧位置。请先移除，再重新勾选。")
        if not note and not self.isolated and (not paths.user_valid(self.userdir) or not pact_models.game_folder(self.game)):
            note=tr("无法确定唯一位置，请在「目录与启动」中选择两个目录。")
        status=label(main,note,10,GOLD,wraplength=465)
        status.pack(fill="x")
        label(main,tr("开始后窗口最小化。右键统治者，选择「军事合约 · 选为执行人」。\n") +
                   tr("发送局势摘要、草案、本次面谈的发言与最近三轮答复。面谈和收信会运行脚本，可能影响成就。"),10,MUTED,
              wraplength=470).pack(fill="x",pady=10)
        bar=tk.Frame(main,bg=BG)
        bar.pack(fill="x",side="bottom",pady=6)

        def refresh(event=None):
            secret.configure(state="normal")
            secret.delete(0,"end")
            v=self.vendor.get()
            remember.set(False)
            if v==tr(MOCK):
                model.configure(text=tr("固定西夏样例，不理解自由输入，不产生费用。"))
                secret.configure(state="disabled")
            else:
                src = (tr("已加密保存，留空使用") if secret_path(v).exists() else
                       tr("已检测到环境变量，留空使用") if os.getenv(PROVIDERS[v][3]) else tr("请在下方粘贴 API Key"))
                model.configure(text=PROVIDERS[v][2]+"   ·   "+src)
            if event:
                status.configure(text="")

        def forget():
            v=self.vendor.get()
            if v!=tr(MOCK) and secret_path(v).exists() and messagebox.askyesno(tr("移除密钥"),tr("移除本机保存的 ")+v+tr(" 密钥？"),parent=self.root):
                secret_path(v).unlink()
                refresh()
                status.configure(text=tr("已移除本地密钥。环境变量不受影响。"))

        def start():
            v=self.vendor.get()
            try:
                typed=secret.get().strip()
                key=""
                if v!=tr(MOCK):
                    if auto:
                        # Keep encrypted credentials sealed while waiting for a parley.
                        if not secret_path(v).is_file() and not os.getenv(PROVIDERS[v][3]):
                            raise PactError(tr("请粘贴所选服务的有效 API Key。"))
                        key=None
                    else:
                        key=typed or credential(v)
                        if not valid_key(key):
                            raise PactError(tr("请粘贴所选服务的有效 API Key。"))
                if not self.isolated and not paths.user_valid(self.userdir):
                    raise PactError(tr("请在「目录与启动」选择有效的 CK3 用户目录。请先运行一次游戏。"))
                if not pact_models.use_game_folder(self.game):
                    raise PactError(tr("请在「目录与启动」选择包含原版头衔和地理区的安装目录。"))
                if not self.isolated and self.login.get() and v!=tr(MOCK) and typed and not remember.get() and typed!=credential(v):
                    raise PactError(tr("登录监听需要记住密钥或使用环境变量。仅用本次密钥请取消登录监听。"))
                self.log=self.userdir/"logs/debug.log"
                feed=Tail(self.log,controls=True)
                self.box=Mailbox(self.userdir)
                if typed and remember.get() and v!=tr(MOCK):
                    save_secret(v,key)
                if not self.isolated and not auto:
                    profile=dict(user_dir=str(self.userdir),game_dir=str(pact_models.GAME_DIR),
                                 provider="offline" if v==tr(MOCK) else v,
                                 overlay="on" if self.immersive.get() else "off")
                    atomic(paths.settings_file(),json.dumps(profile,ensure_ascii=False).encode("utf-8"))
                    current=paths.login_state()
                    if self.login.get() and current=="moved":
                        raise PactError(tr("启动项仍指向旧位置。请先移除，再重新勾选。"))
                    if (self.login.get() and current!="on") or (not self.login.get() and current=="on"):
                        try:
                            paths.set_login(self.login.get())
                        except OSError:
                            raise PactError(tr("无法设置启动项。请缩短路径并检查 pythonw.exe，或取消登录监听。"))
                self.log_retries=0
                self.feed=feed
                self.session=self.feed.session
                self.provider,self.key=v,key
                self.listening=True
                secret.delete(0,"end")
                self.standby()
            except PactError as e:
                status.configure(text=str(e))
            except (OSError,ValueError):
                status.configure(text=tr("未能读取本地凭据或 CK3 日志。请检查目录权限。"))

        button(bar,tr("移除已存密钥"),forget).pack(side="left")
        button(bar,tr("目录与启动"),self.directories).pack(side="left",padx=5)
        button(bar,tr("开始监听"),start,True).pack(side="right")
        menu.bind("<<ComboboxSelected>>",refresh)
        refresh()
        if self.vendor.get()!=tr(MOCK):
            secret.insert(0,pending)
            remember.set(save)
        if auto:
            start()
            if not self.listening:
                # Leave the failed startup in editable, non-automatic mode.
                self.settings(note=status.cget("text"))

    def hide(self):
        self.root.attributes("-topmost",False)
        self.root.iconify()

    def standby(self,notice=""):
        # Don't flash or activate the settings window on a CK3 cancellation/receipt.
        show=bool(notice) and not self.immersive.get()
        ui=self.page(494,show=show)
        label(ui,tr("正在监听 CK3"),16,GOLD).pack(fill="x",pady=8)
        label(ui,self.provider+tr("   ·   等待游戏中的面谈请求"),11).pack(fill="x")
        label(ui,notice or tr("在游戏内右键统治者，点「军事合约 · 选为执行人」即可面谈。"),
              color=MUTED,wraplength=460).pack(fill="x",pady=18)
        label(ui,str(self.log),9,MUTED,wraplength=465).pack(fill="x",pady=(0,8))
        button(ui,tr("继续后台监听"),self.hide,True).pack(fill="x",pady=5)
        button(ui,tr("停止监听并切换服务"),self.stop).pack(fill="x",pady=5)
        button(ui,tr("退出"),self.close).pack(fill="x",pady=5)
        if not show and self.root.state()!="iconic":
            self.hide()

    def stop(self):
        self.listening=False
        self.key=""
        self.feed=None
        self.settings()

    def release_surface(self):
        if self.surface is not None:
            surf,self.surface=self.surface,None
            self.left=surf.left
            surf.dispose()

    def track_game(self):
        try:
            if self.surface is not None:
                self.surface.sync()
        except (OSError,tk.TclError):
            self.desktop_fallback()
        finally:
            self.root.after(95 if self.surface else 450,self.track_game)

    def desktop_fallback(self):
        # Keep the conversation, request counter and any pending reply intact.
        if self.surface is None or self.data is None:
            return
        line=self.entry.get("1.0","end-1c")
        text=self.chat.get("1.0","end-1c")
        draft=self.draft.cget("text")
        info=self.info.cget("text")
        self.release_surface()
        self.draw_dialogue(False)
        self.draft.configure(text=draft)
        self.chat.configure(state="normal")
        self.chat.delete("1.0","end")
        self.chat.insert("end",text)
        self.chat.configure(state="disabled")
        self.chat.see("end")
        self.entry.delete("1.0","end")
        self.entry.insert("1.0",line)
        self.info.configure(text=info)
        if self.sent or self.busy or self.calls>=6:
            self.entry.configure(state="disabled")
            self.send_btn.configure(state="disabled")
        if self.answer and self.answer.decision!="clarify" and not self.answer.blocked and not self.busy and not self.sent:
            self.publish.configure(state="normal")

    def invalidate(self):
        self.release_surface()
        self.epoch+=1
        self.data=None
        self.pending_quote=None
        self.busy=self.sent=False
        self.answer=None
        self.history=[]
        self.box.reset()

    def close(self):
        if self.data is not None:
            self.hide()
            return
        self.root.destroy()

    def cancel(self):
        self.invalidate()
        self.standby(tr("已清空本机面谈，请在 CK3 取消本次草案。"))

    def open_dialogue(self,data):
        # Recall may repeat the opening frame for a listener that joined late.
        # Never restart a live discussion or reset its request budget.
        if self.data and all(self.data[k]==data[k] for k in ("ticket","stamp")) and (
                self.data["owner"]["id"]==data["owner"]["id"] and
                self.data["agent"]["id"]==data["agent"]["id"] and
                self.data["assessment"]["code"]==data["assessment"]["code"]):
            return
        self.invalidate()
        try:
            context(data)
        except PactError as e:
            self.standby(str(e))
            return
        self.data=data
        self.started=time.monotonic()
        self.calls=0
        self.tokens=0
        self.last_request=0
        self.draw_dialogue(self.immersive.get())

    def draw_dialogue(self,immersive):
        data=self.data
        if immersive:
            try:
                if not self.system:
                    self.system=Foreground()
                self.surface=ParleySurface(self.root,self.system)
                self.surface.left=self.left
            except (OSError,AttributeError,tk.TclError):
                self.release_surface()
        surf=self.surface
        if surf:
            # The taskbar still gives access to a manual fallback if a compositor hides the panel.
            home=next(w for w in self.root.winfo_children() if isinstance(w,tk.Frame))
            for child in home.winfo_children():
                child.destroy()
            label(home,tr("面谈进行中"),16,GOLD).pack(fill="x",pady=10)
            label(home,tr("回到游戏会自动显示面板。若当前显示模式无法叠加，可在这里保留草案并切换窗口。"),
                  color=MUTED,wraplength=460).pack(fill="x",pady=14)
            button(home,tr("返回游戏面板"),self.hide,True).pack(fill="x",pady=6)
            button(home,tr("本次改用独立窗口"),self.desktop_fallback).pack(fill="x",pady=6)
            button(home,tr("结束本次面谈"),self.cancel).pack(fill="x",pady=6)
            if self.root.state()!="iconic":
                self.hide()
            main=surf.main
        else:
            main=self.page(668)

        title=tk.Frame(main,bg=BG)
        title.pack(fill="x")
        label(title,tr("◆   军  事  面  谈"),10,GOLD).pack(side="left")
        if surf:
            button(title,tr("收起"),surf.toggle).pack(side="right")
            button(title,tr("换侧"),surf.flip).pack(side="right",padx=6)
        name=label(main,speaker(data),15,INK,wraplength=406)
        name.configure(font=("Segoe UI" if english() else "Microsoft YaHei UI",15,"bold"))
        name.pack(fill="x",pady=(4,8))
        line=tk.Frame(main,bg="#826b43",height=1)
        line.pack(fill="x")
        self.draft=label(main,summarize(data),10,GOLD,wraplength=404,padx=9,pady=8)
        self.draft.configure(bg="#292923")
        self.draft.pack(fill="x",pady=(0,9))

        # Reserve the controls before allowing the history to consume any spare height.
        bar=tk.Frame(main,bg=BG)
        bar.pack(fill="x",side="bottom",pady=(9,0))
        button(bar,tr("结束面谈"),self.cancel).pack(side="left")
        self.publish=button(bar,tr("准备回信"),self.prepare)
        self.publish.pack(side="right")
        self.publish.configure(state="disabled")
        self.send_btn=button(bar,tr("发送"),self.send,True)
        self.send_btn.pack(side="right",padx=7)
        self.entry=tk.Text(main,height=3,bg="#20323e",fg=INK,insertbackground=INK,relief="flat",
                           highlightthickness=1,highlightbackground="#435564",highlightcolor=GOLD,
                           padx=10,pady=7,font=("Segoe UI" if english() else "Microsoft YaHei UI",11),wrap="word" if english() else "char",undo=True)
        self.entry.pack(fill="x",side="bottom")
        if data["phase"]!="compose":
            self.entry.insert("1.0",tr("我希望你按这份提案行事，时机由你决定。你愿意接受这些条件吗？"))
        self.entry.bind("<Control-Return>",lambda e:self.send())
        if surf:
            # A borderless window has no titlebar for keyboard activation. Only focus on a click.
            self.entry.bind("<Button-1>",lambda e:self.entry.focus_force())
        else:
            self.entry.focus_set()

        prefix=self.provider+"   ·   " if data.get("debug_ui") or self.provider==tr(MOCK) else ""
        self.info=label(main,prefix+tr("点击下方输入，Ctrl + Enter 发送"),10,MUTED,wraplength=402)
        self.info.pack(fill="x",side="bottom",pady=7)
        scroll=tk.Frame(main,bg=BG)
        scroll.pack(fill="both",expand=True)
        self.chat=tk.Text(scroll,bg="#17242d",fg=INK,font=("Segoe UI" if english() else "Microsoft YaHei UI",11),wrap="word" if english() else "char",
                          state="disabled",relief="flat",height=2,width=1,padx=12,pady=9,spacing2=5)
        rail=tk.Canvas(scroll,width=7,bg="#17242d",highlightthickness=0,bd=0)
        rail.pack(side="right",fill="y")
        chat=self.chat
        thumb=rail.create_rectangle(0,0,0,0,outline="",fill="#887653",activefill=GOLD)
        def paint(start,end):
            height=rail.winfo_height()
            a,b=float(start),float(end)
            if b-a>=.999:
                rail.coords(thumb,0,0,0,0)
            else:
                rail.coords(thumb,1,a*height,6,b*height)
        def browse(event):
            a,b=chat.yview()
            chat.yview_moveto(max(0,event.y/max(1,rail.winfo_height())-(b-a)/2))
        rail.bind("<Configure>",lambda e:paint(*chat.yview()))
        rail.bind("<Button-1>",browse)
        rail.bind("<B1-Motion>",browse)
        chat.configure(yscrollcommand=paint)
        self.chat.pack(side="left",fill="both",expand=True)
        for tag,color in (("label",GOLD),("player","#94c4d9"),("note",MUTED)):
            self.chat.tag_configure(tag,foreground=color,font=("Segoe UI" if english() else "Microsoft YaHei UI",10,"bold"),spacing3=3)
        self.chat.tag_configure("aside",foreground=MUTED,font=("Segoe UI" if english() else "Microsoft YaHei UI",10))
        self.add(tr("书记官"),tr("请陈述你的意图。目标、军资和胜后报酬可以分开谈，议定后再核对上方草案。"))
        if data.get("debug_ui"):
            p=data["profile"]
            self.add(tr("复核"),(f"Opinion {p['opinion']} · Fear {p['fear']} · Boldness {p['boldness']} · Rationality {p['rationality']}\n"
                     f"Greed {p['greed']} · Honor {p['honor']} · Troops {p['agent_army']} · Gold {p['agent_gold']}")
                     if english() else f"好感 {p['opinion']} · 畏惧 {p['fear']} · 胆量 {p['boldness']} · 理性 {p['rationality']}\n"
                     f"贪婪 {p['greed']} · 荣誉 {p['honor']} · 兵力 {p['agent_army']} · 金币 {p['agent_gold']}")
        if self.provider==tr(MOCK):
            self.add(tr("本地模拟"),tr("固定示例，不分析发言，也不产生费用。"))
        if surf:
            surf.wrap=[name,self.draft,self.info]
            # Paint immediately on receipt instead of waiting for the idle tracking interval.
            try:
                surf.sync()
            except (OSError,tk.TclError):
                self.desktop_fallback()

    def add(self,title,body):
        self.chat.configure(state="normal")
        note=title in (tr("书记官"),tr("本地模拟"),tr("修订后"),tr("复核"))
        self.chat.insert("end",title+"\n","note" if note else "player" if title==tr("你") else "label")
        self.chat.insert("end",body+"\n\n","aside" if note else "normal")
        self.chat.configure(state="disabled")
        self.chat.see("end")

    def send(self):
        if self.busy or self.sent or self.calls>=6 or not self.data or time.monotonic()-self.started>900:
            return "break"
        line=self.entry.get("1.0","end-1c").strip()
        provider,key=self.provider,self.key
        if key is None:
            try:
                key=credential(provider)
                if not valid_key(key):
                    raise PactError(tr("请粘贴所选服务的有效 API Key。"))
            except (PactError,OSError,ValueError):
                self.info.configure(text=tr("无法读取密钥。请取消面谈，停止监听后重新设置。"))
                return "break"
        if not 1<=len(line)<=500 or (key and key in line) or "sk-" in line.lower():
            self.info.configure(text=tr("请输入 1 到 500 字的发言，请勿在此输入密钥。"))
            return "break"
        self.entry.delete("1.0","end")
        self.entry.configure(state="disabled")
        self.send_btn.configure(state="disabled")
        self.publish.configure(state="disabled")
        self.answer=None
        self.calls+=1
        self.busy=True
        self.last_request+=1
        self.add(tr("你"),line)
        waiting=tr("静候答复…")
        if self.data.get("debug_ui"):
            waiting=(f"{self.provider} · Awaiting reply {self.calls}…" if english()
                     else f"{self.provider}   ·   正在等待第 {self.calls} 次答复…")
        self.info.configure(text=waiting)
        epoch,seq,data,history=self.epoch,self.last_request,self.data,list(self.history)
        self.request_time=time.monotonic()

        def worker():
            try:
                if provider==tr(MOCK):
                    demo=Answer("accept","none",tr("我愿将兵锋对准夏主，军费至多六百金。"),mode="holder",target="k_xia",budget=600)
                    result=validate(dumps(demo.fields()),data)
                else:
                    result=request(provider,key,data,history,line)
            except PactError as exc:
                result=str(exc)
            except Exception:
                result=tr("本次调用失败，请检查设置。没有自动重试。")
            self.results.put((epoch,seq,line,result))
        threading.Thread(target=worker,daemon=True).start()
        return "break"

    def assess(self,line,result):
        if isinstance(result,str) or not result.target or "income" not in self.data["profile"]:
            self.finish(line,result)
            return
        self.box.preview(self.data,result,self.calls)
        self.pending_quote=(line,result,time.monotonic()+5)
        self.info.configure(text=tr("正在核对军情、报酬和对方意愿…"))

    def finish_quote(self,frame=None):
        line,result,_=self.pending_quote
        if frame is not None:
            if not matches_quote(self.data,result,self.calls,frame):
                return
            result=reviewed(result,frame)
            if self.data.get("debug_ui") and frame.get("debug_ui"):
                a=frame["assessment"]
                if english():
                    military=(f"Enemy {a['enemy_power']} · Needed {a['needed']} · Aid {a['help']} · Hires {a['hired']}"
                              if a["known"] else tr("敌情未明，暂无可比兵力"))
                    detail=(f"Standing {frame['profile'].get('identity','?')} · Opinion {a['affinity']} · Leverage {a['leverage']} · Temper {a['temper']} · Interest {a['interest']}"
                            f"\n{result.target} · Candidates {a['options']} · Troops {a['solo']}\n{military}"
                            f"\nExpected grant {a['funding']} · Net bonus {a['net_fee']} · Effective force {a['effective']}")
                else:
                    military=(f"敌方 {a['enemy_power']} · 建议 {a['needed']} · 援军 {a['help']} · 预计雇兵 {a['hired']}"
                              if a["known"] else tr("敌情未明，暂无可比兵力"))
                    detail=(f"身份 {frame['profile'].get('identity','未知')} · 好感 {a['affinity']} · 威慑 {a['leverage']} · 性格 {a['temper']} · 利益 {a['interest']}"
                            f"\n{result.target} · 候选 {a['options']} · 本部 {a['solo']}\n{military}"
                            f"\n预计军资 {a['funding']} · 净尾款 {a['net_fee']} · 折算后兵力 {a['effective']}")
                result=replace(result,breakdown=result.breakdown+"\n"+detail)
        elif result.decision!="clarify":
            # A missed preview cannot imply consent. The event still evaluates
            # the same terms on receipt, then once more before signing.
            result=replace(result,decision="counter",reply=tr("先将这些条件呈来，待我核清军情再作定夺。"),
                           review={"意愿":"待游戏复核"})
        self.pending_quote=None
        self.box.clear_quote()
        self.finish(line,result)

    def finish(self,line,result):
        self.busy=False
        if self.calls<6:
            self.send_btn.configure(state="normal")
            self.entry.configure(state="normal")
        if isinstance(result,str):
            self.info.configure(text=result)
            if self.calls<6:
                self.entry.insert("1.0",line)
            return
        self.answer=result
        self.history.append((line,result))
        self.add(speaker(self.data)+"   ·   "+tr(DECISIONS[result.decision]),result.reply)
        if result.decision!="reject":
            summary=draft_text(result)
            self.draft.configure(text=tr("当前草案  ·  终身  ·  ")+summary,fg=INK)
            if len(self.history)>1:
                prior=self.history[-2][1]
                if prior.decision!="reject" and draft_text(prior)!=summary:
                    self.add(tr("修订后"),summary)
        else:
            self.draft.configure(text=tr("对方拒绝。你可以提出新条件，或将拒绝结果送回游戏。"),fg=MUTED)
        if result.tokens is not None:
            self.tokens+=result.tokens
        debug=self.data.get("debug_ui",False)
        used=(f" · {self.tokens} tokens total" if english() else f" · 累计 {self.tokens} tokens") if debug and self.tokens else ""
        if debug and result.breakdown:
            self.add(tr("复核"),result.breakdown)
        terms=tr(DECISIONS[result.decision])
        hint = tr("请继续说明。") if result.decision=="clarify" else tr("准备回信后，在游戏中收取并查看。")
        elapsed=(f" · {result.seconds:.1f} s" if english() else f" · {result.seconds:.1f} 秒") if debug else ""
        self.info.configure(text=f"{terms} · {self.calls}/6{elapsed}{used}\n{hint}")
        if result.blocked:
            self.draft.configure(text=tr("尚未同意  ·  ")+summary,fg=GOLD)
            hint=tr("请回应还价后重议。") if self.calls<6 else tr("已到轮次上限，请重新面谈。")
            self.info.configure(text=f"{terms} · {self.calls}/6{used}\n{hint}")
        elif result.decision!="clarify":
            if result.review and result.review["意愿"]=="待游戏复核":
                state=tr("预估超时") if debug else tr("尚待答复")
                hint="Prepare the reply for CK3 to review. No agreement yet." if english() else "准备回信后由游戏复核，尚未同意。"
                self.info.configure(text=f"{state} · {self.calls}/6{used}\n{hint}")
            self.publish.configure(state="normal")

    def prepare(self):
        if not self.answer or self.answer.blocked or self.busy or self.sent or not self.data or time.monotonic()-self.started>900:
            return
        if self.entry.get("1.0","end-1c").strip():
            self.info.configure(text=tr("还有未发送的发言。请先发送，或清空输入框后使用上轮草案。"))
            return
        try:
            self.box.publish(self.data,self.answer)
        except (PactError,OSError):
            self.info.configure(text=tr("回信未写入。检查 run 目录权限或重新发起谈判。"))
            return
        self.sent=True
        self.entry.configure(state="disabled")
        self.send_btn.configure(state="disabled")
        self.publish.configure(state="disabled")
        self.info.configure(text=tr("回信已准备。在事件里选「收取回信」，再选「查看回信」。"))
        if self.surface:
            self.surface.retire()
        else:
            self.hide()

    def poll(self):
        try:
            if self.listening:
                # Catch up after game startup without blocking Tk for an entire large log.
                frames=[]
                for _ in range(8):
                    before,previous=self.feed.offset,self.feed.session
                    try:
                        batch=self.feed.poll()
                        self.log_retries=0
                    except PermissionError as exc:
                        # CK3 can briefly lock the log while rotating it on startup.
                        if self.data or getattr(exc,"winerror",None) not in (32,33) or self.log_retries>=12:
                            raise
                        self.log_retries+=1
                        break
                    if previous!=self.feed.session:
                        frames.clear()
                    frames.extend(batch)
                    if self.feed.offset-before<65536:
                        break
                if self.session!=self.feed.session:
                    self.session=self.feed.session
                    frames=[{"phase":"reset"}]+frames
                for msg in frames:
                    phase=msg["phase"]
                    if phase in ("negotiate","compose"):
                        self.open_dialogue(msg)
                    elif self.data and phase=="quote" and self.pending_quote:
                        self.finish_quote(msg)
                    elif self.data and phase in ("closed","reset","partner","terms","support","verify"):
                        self.invalidate()
                        self.standby()
                    elif self.data and phase=="recall":
                        if self.surface:
                            try:
                                self.surface.recall()
                            except (OSError,tk.TclError):
                                self.desktop_fallback()
                        else:
                            self.root.deiconify()
                            self.root.lift()
                    elif self.data and phase=="received" and self.sent:
                        self.box.reset()
                        self.info.configure(text=tr("游戏已收到。请在游戏内复核，当前尚未签约。"))
                if self.data and time.monotonic()-self.started>900:
                    self.invalidate()
                    self.standby(tr("本次面谈已超时，请在 CK3 取消并重新议约。"))
                if self.pending_quote:
                    if time.monotonic()>self.pending_quote[2]:
                        self.finish_quote()
                elif self.busy and time.monotonic()-self.request_time>50:
                    self.last_request+=1
                    self.finish("",tr("响应超时，已丢弃晚到回复，服务端可能已经计费。"))
            while not self.results.empty():
                epoch,seq,line,result=self.results.get_nowait()
                if self.data and epoch==self.epoch and seq==self.last_request and self.busy:
                    self.assess(line,result)
        except (OSError, PactError):
            self.release_surface()
            self.listening=False
            self.data=None
            self.epoch+=1
            self.key=""
            self.settings(tr("日志或回信目录不可用，本次监听已停止，请在游戏中取消面谈。"))
        finally:
            self.root.after(180 if self.data else 750,self.poll)


def main():
    pact_language.initialize()
    kernel=ctypes.WinDLL("kernel32",use_last_error=True)
    kernel.CreateMutexW.restype=ctypes.c_void_p
    handle=kernel.CreateMutexW(None,False,"Local\\CK3StrategicPactsCompanionV1")
    if not handle or ctypes.get_last_error()==183:
        messagebox.showinfo(tr("战略交涉"),tr("伴随程序已在运行，或无法获得单实例锁。请查看任务栏。"))
        return
    try:
        root=tk.Tk()
        root.withdraw()
        app=Companion(root,auto=sys.argv[1:]==["--listen"])
        root.mainloop()
    except (OSError,PactError):
        messagebox.showerror(tr("战略交涉"),tr("无法初始化专用回信目录。请检查 run 文件夹，避免覆盖同名文件。"))
    finally:
        kernel.CloseHandle(ctypes.c_void_p(handle))


if __name__=="__main__":
    main()
