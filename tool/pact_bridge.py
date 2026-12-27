"""Local credential store and a validated CK3 reply message."""
from pact_language import tr
import ctypes as ct
from ctypes import wintypes as wt
import os
import re
from pathlib import Path
from tempfile import NamedTemporaryFile
from pact_models import PactError, PROVIDERS, validate, dumps, ETIQUETTE

FILENAME = "sc_pact_reply_v3.txt"
QUOTE = "sc_pact_quote_v1.txt"
SIGNATURE = "# CK3 Strategic Pacts v3\n"
IDLE = SIGNATURE + "# No pending response\n"


def atomic(path, content):
    tmp = None
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with NamedTemporaryFile(dir=path.parent, delete=False) as stream:
            tmp = Path(stream.name)
            stream.write(content)
        os.replace(tmp, path)
    finally:
        if tmp is not None:
            tmp.unlink(missing_ok=True)


def protect(raw, decrypt=False):
    # Windows DPAPI, bound to the current user. Never put keys on the command line.
    class Blob(ct.Structure):
        _fields_ = [("size",wt.DWORD),("value",ct.c_void_p)]
    mem = ct.create_string_buffer(raw)
    source, result = Blob(len(raw),ct.addressof(mem)), Blob()
    dll = ct.windll.crypt32
    func = dll.CryptUnprotectData if decrypt else dll.CryptProtectData
    if not func(ct.byref(source),None,None,None,None,1,ct.byref(result)):
        raise PactError(tr("Windows 凭据保护失败，请重新输入本账户的密钥。"))
    try:
        return ct.string_at(result.value,result.size)
    finally:
        ct.memset(result.value,0,result.size)
        ct.windll.kernel32.LocalFree(ct.c_void_p(result.value))


def secret_path(provider):
    if provider not in PROVIDERS:
        raise PactError(tr("无效的服务商。"))
    return Path(os.environ["LOCALAPPDATA"])/"CK3StrategicPacts"/(provider+".dpapi")


def credential(provider):
    path=secret_path(provider)
    if path.exists():
        return protect(path.read_bytes(),True).decode("utf-8")
    return os.getenv(PROVIDERS[provider][3],"").strip()


def save_secret(provider, key):
    if not (12<=len(key)<=512 and key.isascii() and key.isprintable() and ' ' not in key):
        raise PactError(tr("请检查 API 密钥是否完整。"))
    atomic(secret_path(provider),protect(key.encode()))


def render(data, answer, turn=0):
    if type(turn) is not int or not 0<=turn<=6 or answer.blocked:
        raise PactError(tr("当前草案未通过复核，请继续协商。"))
    # Revalidate even if called by another frontend. Never interpolate response text.
    candidate=validate(dumps(answer.fields()),data)
    choice={"accept":1,"reject":2,"counter":3}.get(candidate.decision)
    if turn and candidate.decision=="clarify" and candidate.target:
        choice=3  # A question can request a quote, never a final reply.
    if choice is None or (turn and choice==2):
        raise PactError(tr("对方需要澄清，请继续交谈。"))
    ticket,stamp,code = data["ticket"],data["stamp"],data["assessment"]["code"]
    if not all(type(n) is int and 100000<=n<=999999 for n in (ticket,stamp)) or type(code) is not int or not 1<=code<100000000:
        raise PactError(tr("请求编号异常，请重开谈判。"))
    mode={"unset":0,"area":1,"holder":2,"region":3}[candidate.mode]
    # Only local catalog IDs survive validate. Validate token syntax again before templating.
    def title(key):
        if not re.fullmatch(r"[cdkeh]_[A-Za-z0-9_-]+",key):
            raise PactError(tr("头衔键格式不安全。"))
        return "title:"+key
    place=title(candidate.target) if mode in (1,2) else "root.capital_county"
    skip=title(candidate.avoid) if candidate.avoid else "root.capital_county"
    geo=candidate.target if mode==3 else "world_asia"
    if not re.fullmatch(r"world_[a-z0-9_]+",geo):
        raise PactError(tr("地理区键格式不安全。"))
    return (SIGNATURE+f"sc_ai_receive = {{ TICKET = {ticket} STAMP = {stamp} CODE = {code} CHOICE = {choice} "
            f"MODE = {mode} PLACE = {place} GEO = {geo} AVOID = {int(bool(candidate.avoid))} SKIP = {skip} "
            f"BUDGET = {candidate.budget} REWARD = {candidate.reward} CREDIT = {int(candidate.terms=='net')} "
            f"INTENT = {int(candidate.intent)} ROUND = {turn} MANNERS = {ETIQUETTE[candidate.etiquette]} }}\n")


class Mailbox:
    def __init__(self, userdir):
        self.path=Path(userdir)/"run"/FILENAME
        self.quote_path=self.path.with_name(QUOTE)
        self.reset()

    @staticmethod
    def put(path,text):
        if path.is_symlink() or (path.exists() and
                (path.stat().st_size>768 or not path.read_bytes().startswith(SIGNATURE.encode("utf-8-sig")))):
            raise PactError(tr("专用文件名被占用，已停止写入。请检查 run 文件夹。"))
        atomic(path,text.encode("utf-8-sig"))

    def reset(self):
        if self.path.exists():
            self.put(self.path, IDLE)
        self.clear_quote()

    def clear_quote(self):
        self.put(self.quote_path, IDLE)

    def preview(self,data,answer,turn):
        if not turn:
            raise PactError(tr("预估缺少轮次。"))
        self.put(self.quote_path, render(data,answer,turn))

    def publish(self,data,answer):
        self.put(self.path,render(data,answer))
