# Strategic Pacts · 战略交涉

[简体中文](#简体中文) · [English](#english)

**Crusader Kings III 1.21.2** · Windows · Single player · Python 3.10+

## 简体中文

这是《十字军之王 III》模组 **战略交涉** 的可选面谈程序。你可以在游戏画面上与封臣、亲族或境外领主谈判，把战略目标、军资和胜后酬金逐条谈妥。

> “我希望你专心对付西夏。我可以分次拨给你六百金军资。首战告捷，再赏两百金，之前的拨款不抵扣。”

对方可能接受、拒绝或还价。即使签约，何时开战、如何花钱仍由对方决定。只想手动议约的玩家，启用模组本体即可。

### 第一次使用

1. 在 CK3 启动器中启用同版本的 **战略交涉** 模组，至少运行一次游戏。
2. 在本仓库的 **Releases → Assets** 中下载对应版本的 **Companion** 压缩包。完整解压到固定目录，让 `Start-Diplomacy.cmd` 和 `tools` 文件夹保持并列。
3. 安装 [Windows 版 Python](https://www.python.org/downloads/windows/) 3.10 或以上版本，保留 Tk 和 `pythonw.exe`，确保系统能找到 `py` 或 `python`。无需额外安装 Python 库。
4. 双击 `Start-Diplomacy.cmd`，点击 **目录与启动**，核对下表中的两个位置。需要切换语言时，在开始监听前点击右上角的语言按钮。
5. 首次建议选 **本地模拟（不联网）**，点击 **开始监听**。程序会最小化到任务栏。模拟使用固定的西夏提案，无需密钥，也不会根据输入修改条件。

| 目录 | 如何辨认 | 用途 |
| --- | --- | --- |
| CK3 用户目录 | 通常在 `文档\Paradox Interactive\Crusader Kings III`，含 `logs` 和 `pdx_settings.txt` | 读取新面谈消息，写入回信 |
| CK3 安装目录 | 原版 `Crusader Kings III` 或其中的 `game`，可找到 `common`、`map_data` 和 `localization` | 识别头衔、地区与地名 |

### 谈一份合约

1. 在游戏中右键符合条件的统治者，选择 **军事合约 · 选为执行人**。建议使用无边框全屏，面谈期间保持暂停。
2. 输入提案，按 **Ctrl + Enter** 或点击 **发送**。自由谈判需要在设置中选择 DeepSeek 或 OpenAI，并在密钥框填写自己的 API Key。
3. 核对目标、回避地区、军资上限、尾款与参战承诺。军资上限是日后可拨付的额度，签约时不会一次扣除。
4. 谈妥后点 **准备回信**，回到 CK3 收取并复核。**最后在游戏中确认才会签约。**

### 常见问题

- **选人后没看到面板？** 确认监听已开启。如果刚选完人才启动程序，在首次发言前点 **唤回面谈面板**。也可从任务栏切换为独立窗口。重启程序后无法恢复之前的对话，请取消并重新选人。
- **想在登录 Windows 后自动监听？** 在设置中勾选登录监听，再点 **开始监听**。此项默认关闭。可用本地模拟、已保存的密钥或用户环境变量。订阅模组不会自动启动程序。
- **准备移动或卸载？** 先停止监听，在 **目录与启动** 中点 **立即移除登录启动项**。如需清除密钥，分别选择对应服务并点 **移除已存密钥**。

### 数据与费用

程序增量读取 `logs/debug.log` ，并在本地查询地名，无需导出存档。使用在线服务时，点击 **发送** 才会向所选服务商提交局势与角色摘要、相关经历、候选地名、谈判规则、草案、复核摘要、本次面谈中你的全部发言和最近三轮回复。不会上传整份日志或存档。每次面谈限 15 分钟，最多发送 6 次，每次最多 500 字。失败或超时的请求也可能计费。

密钥默认仅本次使用。选择记住后，Windows 会通过 DPAPI 为当前账户加密保存。也可设置 `DEEPSEEK_API_KEY` 或 `OPENAI_API_KEY`。请勿把密钥写进对话、问题反馈或仓库。

游戏会执行伴随程序在用户目录生成的 `run/sc_pact_quote_v1.txt` 和 `run/sc_pact_reply_v3.txt`，可能影响成就。请勿使用他人提供的替代脚本。

---

## English

This optional Windows companion lets you negotiate military contracts in **Strategic Pacts** for Crusader Kings III. Discuss a campaign with a vassal, a relative or a foreign ruler while the game stays paused.

> “Focus on the King of France. I can provide up to 600 gold in grants. Win your first war and I’ll pay another 200 gold, with no deduction for earlier grants.”

The ruler can accept, refuse or make a counteroffer. Even after signing, they decide when to fight and how to spend the money. The base mod also supports manual negotiations without the companion.

### Quick start

1. Enable the matching **Strategic Pacts** mod in the CK3 launcher and run the game at least once.
2. Open **Releases → Assets** in this repository and download the matching **Companion** ZIP. Extract the entire archive to a stable folder. Keep `Start-Diplomacy.cmd` beside the `tools` folder.
3. Install [Python for Windows](https://www.python.org/downloads/windows/) 3.10 or later with Tk and `pythonw.exe`. Make sure Windows can find `py` or `python`. No extra Python packages are needed.
4. Open `Start-Diplomacy.cmd` and check **Paths and startup** against the table below. Use the language button in the top right before listening if needed.
5. Choose **Offline demo** and click **Start listening**. The program minimizes to the taskbar. The demo uses a fixed Western Xia proposal. It needs no key and does not interpret your text.

| Folder | What to look for | Purpose |
| --- | --- | --- |
| CK3 user folder | Usually `Documents\Paradox Interactive\Crusader Kings III`, containing `logs` and `pdx_settings.txt` | Read new parley messages and write replies |
| CK3 installation | The original `Crusader Kings III` folder or its `game` folder with `common`, `map_data` and `localization` | Identify titles, regions and place names |

### Negotiate a pact

1. Right-click an eligible ruler and choose **Military pact · Choose partner**. Borderless fullscreen works best. Stay paused during the parley.
2. Enter your proposal and press **Ctrl + Enter** or click **Send**. For free-form negotiations, select DeepSeek or OpenAI in Settings and enter your own API key in the masked field.
3. Review the target, exclusions, grant limit, victory bonus and pledge to join. The grant limit caps future payments. Signing does not transfer the full amount.
4. Click **Prepare reply**, then collect and review the reply in CK3. **Only your final in-game confirmation signs the pact.**

### Troubleshooting

- **No panel?** Check that the companion is listening. If you started it after choosing a ruler, click **Show the parley panel** before the first round. You can also switch to a separate window from the taskbar. Restarting the companion clears the conversation, so cancel and reopen any talks already in progress.
- **Want automatic listening?** Enable listening at Windows sign-in and click **Start listening**. This is off by default. Use the offline demo, a saved key or a user environment variable. A Workshop subscription alone does not launch the companion.
- **Moving or uninstalling?** Stop listening, then choose **Paths and startup → Remove sign-in entry now**. To delete stored keys, select each provider and click **Remove saved key**.

### Data and costs

The companion reads new entries in `logs/debug.log` and local place names. No save export is needed. With an online provider, only **Send** submits selected game and character facts, relevant past events, candidate places, negotiation rules, the draft, a review summary, your messages in this parley and the last three replies. It does not upload your save or the full log. Each parley allows six sends of up to 500 characters within 15 minutes. Failed or timed-out requests may still incur charges.

Keys are session-only by default. If you choose to remember a key, Windows encrypts it for your account using DPAPI. You can also set `DEEPSEEK_API_KEY` or `OPENAI_API_KEY`. Keep keys out of dialogue, issue reports and the repository.

CK3 runs two local scripts created by the companion in your user folder, `run/sc_pact_quote_v1.txt` and `run/sc_pact_reply_v3.txt`. This may affect achievements. Never use replacement scripts supplied by others.
