"""Local UI preference. Never store credentials or game data here."""
import ctypes
import os
from pathlib import Path
import sys

_language = "zh"


def english():
    return _language == "en"


def _preference():
    return Path(os.environ["LOCALAPPDATA"]) / "CK3StrategicPacts" / "language.txt"


def initialize():
    global _language
    if sys.platform != "win32":
        return
    # LANG_CHINESE covers Simplified and Traditional Windows installations.
    _language = "zh" if ctypes.windll.kernel32.GetUserDefaultUILanguage() & 0x3ff == 4 else "en"
    try:
        saved = _preference().read_text(encoding="ascii").strip()
        if saved in ("zh", "en"):
            _language = saved
    except (KeyError, OSError, UnicodeError):
        pass


def toggle():
    global _language
    _language = "zh" if english() else "en"
    try:
        path = _preference()
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(_language, encoding="ascii")
    except (KeyError, OSError):
        pass  # Still usable for this session.


def tr(text):
    return EN.get(text, text) if english() else text


EN = {
    "无法读取密钥。请取消面谈，停止监听后重新设置。": "Key unavailable. Cancel the parley and stop listening to update your key.",
    "目录已更改，请核对「目录与启动」后手动开始监听。": "Folders changed. Check Paths and startup, then start listening.",
    "目录与启动": "Paths and startup",
    "请手动选择": "Choose a folder",
    "选择": "Browse",
    "CK3 用户目录": "CK3 user folder",
    "选择含 logs 和 pdx_settings.txt 等文件的目录。回信写到这里的 run。": "Choose the folder with logs and CK3 files such as pdx_settings.txt. Replies go in its run folder.",
    "CK3 安装目录": "CK3 installation",
    "选择原版 Crusader Kings III 安装目录或里面的 game 文件夹。": "Choose the Crusader Kings III installation or the game folder inside it.",
    "无法更改 Windows 启动项，请检查权限或启动应用设置。": "Cannot change startup. Check your permissions and Windows Startup Apps.",
    "启动项仍指向旧位置。请先移除，再重新勾选。": "Startup points to another copy. Remove the old entry, then enable it again.",
    "立即移除登录启动项": "Remove sign-in entry now",
    "点击「开始监听」保存目录和启动选项。登录监听需已保存的密钥、环境变量或离线模拟。": "Start listening saves your choices. Sign-in requires a saved key, an environment variable or the offline demo.",
    "返回设置": "Back to settings",
    "登录 Windows 时自动监听，发起面谈时显示面板": "Listen at Windows sign-in and show the panel during talks",
    "无法确定唯一位置，请在「目录与启动」中选择两个目录。": "Check both folders in Paths and startup. Automatic detection was inconclusive.",
    "请在「目录与启动」选择有效的 CK3 用户目录。请先运行一次游戏。": "Run CK3 once, then choose its user folder in Paths and startup.",
    "请在「目录与启动」选择包含原版头衔和地理区的安装目录。": "Choose your CK3 installation in Paths and startup. It must contain titles and regions.",
    "登录监听需要记住密钥或使用环境变量。仅用本次密钥请取消登录监听。": "For sign-in, remember your key or use an environment variable. For a session key, disable sign-in.",
    "无法设置启动项。请缩短路径并检查 pythonw.exe，或取消登录监听。": "Check pythonw.exe and shorten the installation path, or disable automatic sign-in listening.",
    "战略交涉": "Strategic Pacts",
    "战略交涉  ·  CK3": "Strategic Pacts  ·  CK3",
    "战略交涉 · 面谈": "Strategic Pacts · Parley",
    "展开面谈": "Open parley",
    "战略交涉   /   军事合约": "Strategic Pacts",
    "操作失败。请检查回信文件和本机凭据，必要时重启伴随程序。": "Check the reply files and your local credentials, then restart the companion if needed.",
    "选择本次服务。只有在面谈中点「发送」才会调用 API。": "Choose a provider. Only Send makes an API request.",
    "用 Windows 加密保存到此账户（不勾选仅本次）": "Remember the key for this Windows account (encrypted)",
    "无边框面谈面板（跟随 CK3，取消勾选使用独立窗口）": "Overlay on CK3 (uncheck for a separate window)",
    "开始后窗口最小化。右键统治者，选择「军事合约 · 选为执行人」。\n": "Right-click a ruler in CK3 and choose Military pact · Choose partner.\n",
    "发送局势摘要、草案、本次面谈的发言与最近三轮答复。面谈和收信会运行脚本，可能影响成就。": "Send shares game details, terms, your messages and the last three replies. Local scripts may affect achievements.",
    "固定西夏样例，不理解自由输入，不产生费用。": "Fixed Western Xia example. No network or charges.",
    "已加密保存，留空使用": "Leave blank to use saved key",
    "已检测到环境变量，留空使用": "Leave blank to use environment key",
    "请在下方粘贴 API Key": "Paste your API key below",
    "移除密钥": "Remove key",
    "移除本机保存的 ": "Remove the saved ",
    " 密钥？": " key from this computer?",
    "已移除本地密钥。环境变量不受影响。": "Saved key removed. Environment variables are unchanged.",
    "请粘贴所选服务的有效 API Key。": "Enter a valid API key for this provider.",
    "请选择 CK3 安装目录 Crusader Kings III 或其中的 game 文件夹": "Choose the Crusader Kings III installation or its game folder",
    "未找到原版头衔、地理区或本地化地名。请选择游戏安装目录。": "Choose the CK3 installation containing titles, regions and localized names.",
    "未能读取本地凭据或 CK3 日志。请检查目录权限。": "Cannot read credentials or the CK3 log. Check folder permissions.",
    "移除已存密钥": "Remove saved key",
    "开始监听": "Start listening",
    "正在监听 CK3": "Listening to CK3",
    "   ·   等待游戏中的面谈请求": "   ·   Waiting for a parley",
    "在游戏内右键统治者，点「军事合约 · 选为执行人」即可面谈。": "Right-click a ruler and choose Military pact · Choose partner.",
    "继续后台监听": "Continue in background",
    "停止监听并切换服务": "Stop and change settings",
    "退出": "Exit",
    "已清空本机面谈，请在 CK3 取消本次草案。": "Parley closed. Cancel the draft in CK3 as well.",
    "面谈进行中": "Parley in progress",
    "回到游戏会自动显示面板。若当前显示模式无法叠加，可在这里保留草案并切换窗口。": "Return to CK3 to see the panel. If it stays hidden, switch to a separate window without losing your draft.",
    "返回游戏面板": "Return to overlay",
    "本次改用独立窗口": "Use a separate window",
    "结束本次面谈": "End this parley",
    "◆   军  事  面  谈": "◆   PARLEY",
    "收起": "Fold",
    "换侧": "Swap side",
    "结束面谈": "End talks",
    "准备回信": "Prepare reply",
    "发送": "Send",
    "我希望你按这份提案行事，时机由你决定。你愿意接受这些条件吗？": "I leave the timing to you. Will you agree to these terms?",
    "点击下方输入，Ctrl + Enter 发送": "Type below. Ctrl + Enter to send.",
    "书记官": "Scribe",
    "请陈述你的意图。目标、军资和胜后报酬可以分开谈，议定后再核对上方草案。": "State your aim. You may negotiate funding and the victory bonus separately. Check the draft above before you seal it.",
    "复核": "Assessment",
    "本地模拟": "Offline demo",
    "固定示例，不分析发言，也不产生费用。": "This free demo uses a fixed reply regardless of your message.",
    "修订后": "Revised draft",
    "你": "You",
    "请输入 1 到 500 字的发言，请勿在此输入密钥。": "Enter 1–500 characters. Never put an API key here.",
    "静候答复…": "Awaiting a reply…",
    "我愿将兵锋对准夏主，军费至多六百金。": "I shall turn my arms against the ruler of Western Xia, with up to 600 gold for the campaign.",
    "本次调用失败，请检查设置。没有自动重试。": "Request failed. Check your settings. No automatic retry was made.",
    "正在核对军情、报酬和对方意愿…": "Reviewing the forces, payment and terms…",
    "敌情未明，暂无可比兵力": "Enemy strength unknown",
    "先将这些条件呈来，待我核清军情再作定夺。": "Send me the terms. I shall decide after I hear from my scouts.",
    "当前草案  ·  终身  ·  ": "Draft  ·  Lifetime  ·  ",
    "对方拒绝。你可以提出新条件，或将拒绝结果送回游戏。": "Declined. Offer new terms or send the refusal to CK3.",
    "请继续说明。": "Please clarify your proposal.",
    "准备回信后，在游戏中收取并查看。": "Prepare the reply, then collect and review it in CK3.",
    "尚未同意  ·  ": "Unconfirmed  ·  ",
    "请回应还价后重议。": "Respond to the counteroffer to continue.",
    "已到轮次上限，请重新面谈。": "Turn limit reached. Start a new parley.",
    "预估超时": "Assessment timed out",
    "尚待答复": "Pending",
    "还有未发送的发言。请先发送，或清空输入框后使用上轮草案。": "Send your message or clear it to use the last draft.",
    "回信未写入。检查 run 目录权限或重新发起谈判。": "Cannot save the reply. Check the run folder or start a new parley.",
    "回信已准备。在事件里选「收取回信」，再选「查看回信」。": "Reply ready. Select Collect reply, then Review reply in CK3.",
    "游戏已收到。请在游戏内复核，当前尚未签约。": "Received by CK3. Review the draft in game before signing.",
    "本次面谈已超时，请在 CK3 取消并重新议约。": "Parley expired. Cancel it in CK3 and reopen talks.",
    "响应超时，已丢弃晚到回复，服务端可能已经计费。": "Timed out. Late replies are ignored. You may still be charged.",
    "日志或回信目录不可用，本次监听已停止，请在游戏中取消面谈。": "Cannot access the log or reply folder. Listening stopped. Cancel in CK3.",
    "伴随程序已在运行，或无法获得单实例锁。请查看任务栏。": "The companion may already be running. Check the taskbar.",
    "请先启动过一次 CK3，再将伴随程序文件夹放在 CK3 用户目录中，与 logs 和 mod 并列。": "Launch CK3 once. Place the companion folder beside logs and mod in the CK3 user directory.",
    "无法初始化专用回信目录。请检查 run 文件夹，避免覆盖同名文件。": "Cannot prepare the reply folder. Check for conflicting files in run.",
    "尚未拟约  ·  终身合约（任一方去世即止）\n先说你的目标，军资与胜后报酬可以接着谈。": "Lifetime pact · Ends on either party’s death\nName your objective first. You can discuss payment later.",
    "待游戏核对": "To be checked in CK3",
    " · 定位 ": " · Near ",
    "地理区": "Region",
    "法理区": "De jure",
    "持有人": "Holder",
    "，回避": ", avoid ",
    "愿考虑参战": "May join",
    "未承诺参战": "No pledge",
    "Windows 凭据保护失败，请重新输入本账户的密钥。": "Windows could not protect or read this key. Enter it again.",
    "无效的服务商。": "Invalid provider.",
    "请检查 API 密钥是否完整。": "Check that the API key is complete.",
    "当前草案未通过复核，请继续协商。": "The draft did not pass review. Continue negotiating.",
    "对方需要澄清，请继续交谈。": "Your partner needs clarification. Continue the talks.",
    "请求编号异常，请重开谈判。": "Invalid request ID. Start a new parley.",
    "头衔键格式不安全。": "Invalid title identifier.",
    "地理区键格式不安全。": "Invalid region identifier.",
    "专用文件名被占用，已停止写入。请检查 run 文件夹。": "A reserved filename is in use. No file was overwritten. Check the run folder.",
    "预估缺少轮次。": "Missing assessment turn.",
    "略低于 0": "just below 0",
    "往日的旧账，我还记得。": "I have not forgotten what you did. ",
    "这般言辞，叫我如何信你？": "How can I trust one who speaks to me so? ",
    "算上能雇来的兵马，我方仍然势弱。": "Even with hired swords, we are outmatched. ",
    "眼下尚未看见合适的战机。": "I see no good opening for war. ",
    "你我之间，尚缺几分信任。": "There is little trust between us. ",
    "这桩差事对我所辖之地并不划算。": "Such a venture offers my lands little gain. ",
    "此事休要再提。": "Speak of this no more.",
    "照眼下的条件，我不接。": "I refuse these terms.",
    "单加尾款还不够。请增加可兑现的军资，或另选弱敌。": "A richer prize will not suffice. Send more coin for my troops or name a weaker foe.",
    "单加尾款还不够。请换个更有把握的目标再谈。": "A richer prize will not suffice. Name a more promising target.",
    "无法读取 CK3 原版头衔目录，请检查安装路径。": "Cannot read the CK3 titles. Check your game folder.",
    "地名有多个范围，请指定其中一个并重发。": "Ambiguous place. Specify a title or region and send again. ",
    "无法匹配目标。请说明是哪个头衔的持有人、法理区或游戏地理区，回避区需为公国。": "No match. Specify a title holder, de jure area or region. Only a duchy can be excluded.",
    "游戏条款无法识别，请重新议约。": "Unknown game terms. Start a new parley.",
    "请在游戏中重新选定执行人。": "Choose your partner again in CK3.",
    "未可靠识别目标，请重新选人面谈。": "The target is unclear. Choose your partner again in CK3.",
    "双方没有同盟，不能约定参战。请改为不承诺参战。": "Only allies can pledge support. Remove the pledge.",
    "目标尚未确定，请继续说明。": "Clarify the objective before proceeding.",
    "目标和回避公国重合，请重新商议。": "The target is also the excluded duchy. Revise the terms.",
    "回复为空、格式错误或超出可谈条款，已拦截。可以重新发言。": "Reply blocked. It was empty, malformed or outside the supported terms. Try rephrasing.",
    "请选择 DeepSeek 或 OpenAI。": "Choose DeepSeek or OpenAI.",
    "请填写 1 至 500 字的谈判内容。": "Enter a message of 1–500 characters.",
    "发言疑似含有密钥，请移除。": "Your message may contain an API key. Remove it first.",
    "请求超过 22 KB，已停止发送。": "The request exceeds 22 KB and was not sent.",
    "请检查当前服务的 API 密钥。": "Check the API key for the selected provider.",
    "参数或模型不受支持": "unsupported model or parameters",
    "密钥无效": "invalid API key",
    "账户余额不足": "insufficient balance",
    "权限或地区受限": "access or region restricted",
    "接口或模型不可用": "endpoint or model unavailable",
    "参数不受支持": "unsupported parameters",
    "限流或额度不足": "rate or quota limit reached",
    "服务暂不可用": "service unavailable",
    "返回数据过长，已拦截。": "The response exceeded the size limit.",
    "模型拒绝或回复被截断，没有可用条款。": "The model refused or its reply was truncated. No terms are available.",
    "连接失败或超时。请检查网络，服务端可能已经计费。": "Connection failed or timed out. Check your network. You may still be charged.",
    "服务响应格式异常，没有可用条款。": "Invalid provider response. No terms are available.",
    "本地模拟（不联网）": "Offline demo",
    "无尾款": "No bonus",
    "300 金，扣除累计资助": "300 gold less grants",
    "300 金固定尾款": "Fixed 300 gold",
    "接受": "Accepted",
    "拒绝": "Declined",
    "还价": "Counteroffer",
    "追问": "Clarification"
}
