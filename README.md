# Strategic Pacts · 战略交涉

[简体中文](#简体中文) · [English](#english)

**Crusader Kings III 1.21.2** · Windows · Single player · Python 3.10+

## 简体中文

这是《十字军之王 III》模组 **战略交涉** 的可选面谈程序。你可以在游戏画面上与封臣、亲族或境外领主谈判，把战略目标、军资和胜后酬金逐条谈妥。

> “我希望你专心对付西夏。我可以分次拨给你六百金军资。首战告捷，再赏两百金，之前的拨款不抵扣。”

对方可能接受、拒绝或还价。即使签约，何时开战、如何花钱仍由对方决定。只想手动议约的玩家，启用模组本体即可。

### 第一次使用

**面谈程序推荐放在 Windows 的「文档」里。** 在 Steam 订阅模组后，模组文件交给 Steam 管理。你只需要另外下载面谈程序，无需打开创意工坊文件夹。

#### 1. 先在游戏里启用模组

在 Steam 创意工坊订阅 **战略交涉 · Strategic Pacts**，等下载完成。打开 CK3 启动器，进入本次游玩使用的 **播放集**，添加并启用这个模组。启动游戏，等主菜单出现后退出一次，让游戏创建用户文件夹。已经手动安装同版本模组的玩家无需重复订阅。

<details>
<summary>Steam 把模组下载到哪里了？（了解即可）</summary>

以 Steam 安装在 C 盘的默认位置为例，CK3 的创意工坊文件夹通常是

```text
C:\Program Files (x86)\Steam\steamapps\workshop\content\1158310\
```

`1158310` 是 CK3 的游戏编号。打开它会看到一排数字文件夹，每个文件夹对应一个订阅的模组。游戏装在其他 Steam 库时，前面的盘符和路径可能不同。

这些文件由 Steam 更新。**不用把面谈程序放进去，也不用在后面的两个设置里选择这些数字文件夹。**

</details>

#### 2. 下载面谈程序，放进「文档」

1. 在本 GitHub 仓库首页右侧点 **Releases**，打开与模组版本相同的发行版，展开 **Assets**。
2. 下载文件名中带 **Companion**、以 `.zip` 结尾的附件。跳过 GitHub 自动生成的 `Source code`。
3. 按 `Win + E` 打开文件资源管理器，点左侧的 **下载**。右键刚下载的压缩包，选 **全部解压缩**，再点 **解压缩**。
4. 打开解压后的文件夹，找到 `StrategicPacts-Companion`。打开它确认里面同时有 `Start-Diplomacy.cmd` 和 `tools` 文件夹。**返回上一级，复制整个 `StrategicPacts-Companion` 文件夹**，点左侧的 **文档**，粘贴。
5. 以后从 **文档** 打开这一份。如果 Windows 隐藏了文件扩展名，启动文件会显示为 `Start-Diplomacy`。

```text
文档
└── StrategicPacts-Companion
    ├── Start-Diplomacy.cmd    ← 双击这个文件启动
    ├── tools                  ← 里面的 .py 文件都留在这里
    ├── Readme.txt
    └── Readme-English.txt
```

也可以放在自己长期保留的文件夹，例如 `D:\Games\StrategicPacts-Companion`。只要整套文件放在一起，以后不随意移动就行。开启登录监听后，Windows 会记住这个位置。

#### 3. 安装 Python，再打开面谈程序

已安装 Python 3.10 或更高版本的玩家可以先试着启动。首次安装时，打开 [Python 的 Windows 下载页](https://www.python.org/downloads/windows/)，在 **Stable Releases** 下选择 Python 3 的 **Windows installer (64-bit)**（适用于常见的 64 位 Windows 电脑）。运行安装包，若看到 **Add python.exe to PATH** 就勾选，然后点 **Install Now**。保留默认组件，无需另装其他库。

回到 **文档 → StrategicPacts-Companion**，双击 `Start-Diplomacy.cmd`。看到设置窗口后，需要中文界面可点右上角的 **简体中文**。

#### 4. 核对两个名字很像的文件夹

点 **目录与启动**。程序会尝试自动填写两个位置。如果有空白或选错了，点对应行的 **选择**。已经填对就直接进行第 5 步。

| 设置项 | 在哪里找 | 选对后能看到什么 |
| --- | --- | --- |
| **CK3 用户目录** | 文件资源管理器左侧点 **文档 → Paradox Interactive → Crusader Kings III**。如果「文档」在 OneDrive 下，就从那里进去。 | 里面有 `logs` 文件夹和 `pdx_settings.txt` 等文件。选到 `Crusader Kings III` 这层就停，不要点进 `logs`。 |
| **CK3 安装目录** | 打开 **Steam 库**，右键 **Crusader Kings III → 管理 → 浏览本地文件**。记下打开的位置，回到面谈程序选择同一个文件夹。 | 里面有 `game` 文件夹。直接选择 `game` 也可以，里面能看到 `common`、`map_data` 和 `localization`。 |

例如，默认安装时第二项通常是 `C:\Program Files (x86)\Steam\steamapps\common\Crusader Kings III`。如果游戏装在 D 盘，以 Steam 打开的位置为准。**两项都不用选刚才解压的 `StrategicPacts-Companion`。**

#### 5. 免费试一次面谈

1. 点 **返回设置**，在服务列表中选 **本地模拟（不联网）**。密钥框留空，点 **开始监听**。程序缩到任务栏，表示它正在等游戏发来面谈请求，请保持它运行。
2. 启动 CK3，进入单人游戏。右键一位外交范围内、成年且拥有伯爵或更高头衔的 AI 统治者，选 **军事合约 · 选为执行人**。建议使用无边框全屏。
3. 面板出现后保持游戏暂停，输入一句话并点 **发送**。模拟模式只演示西夏提案，即使你输入别的地名也会看到西夏。这一步可以直接取消面谈，无需签约或付款。

### 换用 DeepSeek 或 OpenAI

结束模拟面谈，从 Windows 任务栏打开面谈程序，点 **停止监听并切换服务**。选择 DeepSeek 或 OpenAI，在密钥框填入该服务的 API Key，再点 **开始监听**。回游戏重新选人，就能按自己的想法谈条件了。

每轮核对目标、回避地区、军资上限、尾款与参战承诺。军资上限是日后可拨付的额度，签约时不会一次扣除。谈妥后点 **准备回信**，回到 CK3 选择 **收取回信 · 执行本机脚本** 并复核。**最后在游戏中确认才会签约。**

### 常见问题

- **选人后没看到面板？** 确认监听已开启。如果刚选完人才启动程序，在首次发言前点 **唤回面谈面板**。也可从任务栏切换为独立窗口。重启程序后无法恢复之前的对话，请取消并重新选人。
- **想在登录 Windows 后自动监听？** 在设置中勾选登录监听，再点 **开始监听**。此项默认关闭。可用本地模拟、已保存的密钥或用户环境变量。订阅模组不会自动启动程序。
- **准备移动或卸载？** 先停止监听，在 **目录与启动** 中点 **立即移除登录启动项**。如需清除密钥，分别选择对应服务并点 **移除已存密钥**。

### 数据与费用

程序增量读取 `logs/debug.log`，并在本地查询地名，无需导出存档。使用在线服务时，点击 **发送** 才会向所选服务商提交局势与角色摘要、相关经历、候选地名、谈判规则、草案、复核摘要、本次面谈中你的全部发言和最近三轮回复。不会上传整份日志或存档。每次面谈限 15 分钟，最多发送 6 次，每次最多 500 字。失败或超时的请求也可能计费。

密钥默认仅本次使用。选择记住后，Windows 会通过 DPAPI 为当前账户加密保存。也可设置 `DEEPSEEK_API_KEY` 或 `OPENAI_API_KEY`。请勿把密钥写进对话、问题反馈或仓库。

游戏会执行伴随程序在用户目录生成的 `run/sc_pact_quote_v1.txt` 和 `run/sc_pact_reply_v3.txt`，可能影响成就。请勿使用他人提供的替代脚本。

---

## English

This optional Windows companion lets you negotiate military contracts in **Strategic Pacts** for Crusader Kings III. Discuss a campaign with a vassal, a relative or a foreign ruler while the game stays paused.

> “Focus on the King of France. I can provide up to 600 gold in grants. Win your first war and I’ll pay another 200 gold, with no deduction for earlier grants.”

The ruler can accept, refuse or make a counteroffer. Even after signing, they decide when to fight and how to spend the money. The base mod also supports manual negotiations without the companion.

### Quick start

**We recommend putting the companion in your Windows Documents folder.** Steam handles the mod files when you subscribe. You only need to download the companion separately. You can leave the Workshop folders alone.

#### 1. Enable the mod in CK3

Subscribe to **Strategic Pacts** in the Steam Workshop and wait for the download to finish. Open the CK3 launcher, go to **Playsets**, and add and enable the mod in the playset you use. Launch CK3, wait for the main menu, then exit once so the game can create its user folder. If you already installed the matching mod manually, skip the subscription.

<details>
<summary>Where does Steam put my subscribed mods? (Optional)</summary>

With a default Steam installation on the C drive, CK3 Workshop downloads usually go here.

```text
C:\Program Files (x86)\Steam\steamapps\workshop\content\1158310\
```

`1158310` is the Steam ID for CK3. Inside it, each subscribed mod has its own numbered folder. The drive and the first part of the path may differ if you use another Steam library.

Steam updates these files. **Keep the companion outside these folders and leave them out of both folder settings below.**

</details>

#### 2. Download the companion and put it in Documents

1. On the right of this GitHub repository’s home page, click **Releases**. Open the release matching your mod version and expand **Assets**.
2. Download the file with **Companion** in its name and a `.zip` extension. Skip the automatically generated **Source code** downloads.
3. Press `Win + E` to open File Explorer. Select **Downloads** on the left. Right-click the ZIP, select **Extract All**, then **Extract**.
4. Open the extracted folder and find `StrategicPacts-Companion`. Check that it contains both `Start-Diplomacy.cmd` and the `tools` folder. **Go back one level and copy the entire `StrategicPacts-Companion` folder.** Select **Documents** on the left and paste it there.
5. From now on, use the copy in **Documents**. Windows may hide file extensions and show the launcher as `Start-Diplomacy`.

```text
Documents
└── StrategicPacts-Companion
    ├── Start-Diplomacy.cmd    ← Double-click this file to start
    ├── tools                  ← Keep the .py files inside
    ├── Readme.txt
    └── Readme-English.txt
```

You can also keep the folder somewhere else, such as `D:\Games\StrategicPacts-Companion`. Keep its contents together and leave it in place. If you enable automatic listening at sign-in, Windows remembers this location.

#### 3. Install Python and open the companion

If you already have Python 3.10 or later, try opening the companion first. Otherwise, go to [Python for Windows](https://www.python.org/downloads/windows/). On a typical 64-bit Windows PC, choose **Windows installer (64-bit)** for a Python 3 version under **Stable Releases**. Run the installer, check **Add python.exe to PATH** if offered, and click **Install Now**. Keep the default components. No additional packages are needed.

Go to **Documents → StrategicPacts-Companion** and double-click `Start-Diplomacy.cmd`. If the settings window opens in Chinese, click **English** at the top right.

#### 4. Check the two CK3 folders

Click **Paths and startup**. The companion tries to find both folders automatically. If they look right, continue to step 5. If a location is missing or incorrect, click **Browse** next to it.

| Setting | Where to look | How to check |
| --- | --- | --- |
| **CK3 user folder** | In File Explorer, select **Documents → Paradox Interactive → Crusader Kings III**. If OneDrive manages Documents, start there. | Look for `logs` and files such as `pdx_settings.txt`. Select the `Crusader Kings III` folder itself. Stop before entering `logs`. |
| **CK3 installation** | In your **Steam Library**, right-click **Crusader Kings III → Manage → Browse local files**. Note the folder that opens and select it in the companion. | It contains a `game` folder. You can also select `game` itself, which contains `common`, `map_data` and `localization`. |

A typical installation path is `C:\Program Files (x86)\Steam\steamapps\common\Crusader Kings III`. Use the location Steam opens if yours differs. **Neither setting should point to the `StrategicPacts-Companion` folder you just extracted.**

#### 5. Try a free parley

1. Choose **Back to settings**, select **Offline demo**, leave the key field empty and click **Start listening**. The companion minimizes to the taskbar while it waits for a parley. Leave it running.
2. Start a single-player game in CK3. Right-click an adult AI ruler of count rank or higher within diplomatic range and choose **Military pact · Choose partner**. Borderless fullscreen is recommended.
3. Keep the game paused. Type a sentence in the panel and click **Send**. The demo always uses a Western Xia proposal, even if you name another place. You can cancel here without signing or paying anything.

### Switch to DeepSeek or OpenAI

End the demo parley. Open the companion from the Windows taskbar and click **Stop and change settings**. Choose DeepSeek or OpenAI, enter your API key for that provider in the key field and click **Start listening**. Choose a partner again in CK3 to negotiate your own terms.

Review the target, exclusions, grant limit, victory bonus and pledge to join. The grant limit caps future payments. Signing does not transfer the full amount. Click **Prepare reply**, then **Collect reply · Run local script** in CK3 and review the terms. **Only your final in-game confirmation signs the pact.**

### Troubleshooting

- **No panel?** Check that the companion is listening. If you started it after choosing a ruler, click **Show the parley panel** before the first round. You can also switch to a separate window from the taskbar. Restarting the companion clears the conversation, so cancel and reopen any talks already in progress.
- **Want automatic listening?** Enable listening at Windows sign-in and click **Start listening**. This is off by default. Use the offline demo, a saved key or a user environment variable. A Workshop subscription alone does not launch the companion.
- **Moving or uninstalling?** Stop listening, then choose **Paths and startup → Remove sign-in entry now**. To delete stored keys, select each provider and click **Remove saved key**.

### Data and costs

The companion reads new entries in `logs/debug.log` and local place names. No save export is needed. With an online provider, only **Send** submits selected game and character facts, relevant past events, candidate places, negotiation rules, the draft, a review summary, your messages in this parley and the last three replies. It does not upload your save or the full log. Each parley allows six sends of up to 500 characters within 15 minutes. Failed or timed-out requests may still incur charges.

Keys are session-only by default. If you choose to remember a key, Windows encrypts it for your account using DPAPI. You can also set `DEEPSEEK_API_KEY` or `OPENAI_API_KEY`. Keep keys out of dialogue, issue reports and the repository.

CK3 runs two local scripts created by the companion in your user folder, `run/sc_pact_quote_v1.txt` and `run/sc_pact_reply_v3.txt`. This may affect achievements. Never use replacement scripts supplied by others.
