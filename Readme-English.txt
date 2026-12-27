Strategic Pacts  |  Optional Windows companion
English and Simplified Chinese  ·  CK3 1.21.2  ·  Single player

You can play the mod without this program. For manual terms, right-click a ruler,
choose Military pact · Choose partner and select Choose a target and terms manually.

Installation
  1. Install the matching mod and run CK3 at least once. Close the game before upgrading.
  2. Extract the full companion ZIP to a stable folder you control, outside Workshop updates.
     Keep Start-Diplomacy.cmd and tools together. Do not run inside the archive.
  3. Install Python 3.10+ for Windows with Tk, pythonw.exe and py or python on PATH. No pip needed.
  4. Open Start-Diplomacy.cmd and check Paths and startup. Run one listener at a time.

Folders and optional sign-in
  The companion checks Windows Documents, OneDrive and Steam libraries. Select folders manually
  if detection is ambiguous, you use a different store, or either folder has moved.
  • The CK3 user folder usually lives under Documents\Paradox Interactive\Crusader Kings III.
    Look for logs and pdx_settings.txt. Replies go in run. Do not choose the Workshop or mod folder.
  • Choose the original Crusader Kings III installation or its game folder for titles and regions.
    CK3_USER_DIR and CK3_GAME_DIR override saved folders on the next launch.
  • For automatic listening, check Listen at Windows sign-in and select Start listening. This adds
    CK3 Strategic Pacts to your Windows startup apps for this account. It is off by default.
    Use a saved key, a user environment variable or the offline demo. The listener minimizes to the
    taskbar and opens the panel when you choose a partner. Only Send contacts a model.
    Subscribing to the mod alone cannot launch the companion. Exit stops the current session.
  • Before moving or uninstalling, stop listening and select Paths and startup, then Remove sign-in
    entry now. If already moved, remove the old entry from the new copy and enable it again.
    Check Windows Startup Apps if disabled. Local settings.json contains paths and preferences only.

Language and provider
  The mod follows CK3's language. The companion starts in Simplified Chinese on a Chinese Windows
  installation and in English otherwise. Click English or 简体中文 at the top right before listening.
  This changes the interface, draft and reply language together. The choice is saved locally.
  To switch later, finish your parley, open the taskbar window and choose Stop and change settings.

  Offline demo uses a fixed Western Xia example. No key, network or paid request is needed.
  For real negotiations, select DeepSeek or OpenAI and paste your own key in the masked field.
  The key is used for the session unless you choose to remember it. Saved keys use Windows DPAPI.
  A blank field can use a saved key or DEEPSEEK_API_KEY or OPENAI_API_KEY.

  Select Start listening to save your settings. Check the log path in the taskbar window.
  Place matching uses local title, region and localization files.

A first parley
  1. In CK3, right-click an eligible ruler and choose Military pact · Choose partner.
     Stay paused during the parley. Do not load a save or switch characters mid-conversation.
  2. Try “Focus on the King of France.” To fight for land instead, specify “the de jure
     Kingdom of France.” You can then add “I can fund up to 600 gold in grants and offer
     a fixed 200 gold bonus on your first victory.” Press Ctrl + Enter or click Send.
  3. Review the target, exclusions, grant limit, bonus and pledge after every change.
     A grant limit is not an advance. Only a net bonus is reduced by actual grants.
     You can negotiate again, leave the pact unsigned or accept a revised draft.
  4. Choose Prepare reply in the companion. In the event choose Collect reply, then Review reply.
     The game checks the terms. Only the final in-game confirmation signs the pact.
     Resume time when ready. A pact ends if either party dies.

Data, costs and scripts
  The companion reads new entries from logs\debug.log. It does not upload your save or the whole log.
  Send shares selected game and character facts, relevant past events, candidate places, instructions,
  proposed terms, a summary of the prior assessment, your messages in this parley and the last three
  replies with your chosen provider. Never enter keys or personal details in dialogue. The provider's
  data practices and charges apply. Each parley allows six sends of up to 500 characters within
  15 minutes. Failed or timed-out requests may be billable. Model availability varies by account.
  The program writes run\sc_pact_quote_v1.txt and run\sc_pact_reply_v3.txt. The game executes these
  local scripts. Never accept replacements from another person. Achievements may be affected.

Troubleshooting and removal
  • No panel? If you started listening late, select Show the parley panel before the first round.
    Restarting loses conversation history. Cancel and reopen ongoing talks. For display issues, open
    the taskbar window and select Use a separate window. Borderless fullscreen is recommended.
  • No reply? Check the two installation paths and package versions. Cancel and reopen the parley.
    Share only the error and reproduction steps. Keep logs, saves and credentials private.
  • To forget a key, select each provider in Settings and choose Remove saved key. Clear any
    environment variables separately. Local preferences are in %LOCALAPPDATA%\CK3StrategicPacts.
    Delete language.txt there to reset the language preference after exiting the program.
  • End the parley and exit CK3 and the companion. Replace StrategicPacts-Companion to update it.
    To uninstall, remove that folder and only the two run files above created by the companion.
    Keep all other scripts and saves. The base mod still supports manual terms.
