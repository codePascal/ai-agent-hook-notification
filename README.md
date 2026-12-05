# AI Agent Hook Notifications

Send Discord notifications from Claude Code and OpenAI Codex while working in VS Code.
Native agent hooks call a shared Python script so you can follow long-running tasks without constantly watching the editor.

## Requirements

- Python 3 (standard library only; no extra packages).
- A Discord channel webhook.
- An agent version that supports the hooks you configure.

No additional VS Code extension, Discord bot, or dedicated server is needed.

## Setup

1. In Discord, open **Server Settings > Integrations > Webhooks**, create a webhook, choose your channel, and copy its URL.
2. Clone this repository to a location of your choice:

   ```sh
   git clone https://github.com/codePascal/ai-agent-hook-notification.git
   ```

3. In the cloned repository, copy `webhook.example.txt` to `webhook.txt` and replace its contents with your webhook URL. Keep the real URL private; this repository ignores `webhook.txt`.
4. Add command hooks to the agent configuration files below. Merge them with existing settings.

| Agent | Windows | Linux / macOS |
| --- | --- | --- |
| Claude Code | `%USERPROFILE%\.claude\settings.json` | `~/.claude/settings.json` |
| Codex | `%USERPROFILE%\.codex\hooks.json` | `~/.codex/hooks.json` |

Each hook runs the script with an agent name and event:

```text
python "C:/path/to/ai-agent-hook-notification/discord_notify.py" Claude permission
```

Replace the example with the absolute path to `discord_notify.py` in your clone, keeping quotes around paths that may contain spaces.
On Linux or macOS, for example, use `/home/your-user/git/ai-agent-hook-notification/discord_notify.py`.
Use `Codex` as the agent name for Codex hooks, and `python3` where required on Linux or macOS.

The script always reads `webhook.txt` beside itself, so hooks can run from any project's working directory.
Hook data is read as JSON from standard input; the project name comes from `cwd`, falling back to the current directory.
If you move the clone, update your hook paths.

## Hook JSON examples

These examples configure completion, approval, task-start, and subagent-completion notifications, plus question notifications for Claude Code.
Replace every `C:/path/to/ai-agent-hook-notification` with the absolute path to your clone.
On Linux or macOS, also replace `python` with `python3` if required.
If Python is unavailable on the agent's `PATH`, use its absolute executable path.
For Codex on Windows with PowerShell, a quoted executable needs the call operator: `& "C:/Program Files/Python/python.exe" "C:/path/to/ai-agent-hook-notification/discord_notify.py" Codex completed` (escape the quotes inside JSON).
An executable path without spaces, such as `C:/Python314/python.exe`, can be left unquoted and works in both PowerShell and Command Prompt.
Merge the `hooks` entries into your existing settings, preserving any other settings and hooks.

- [Claude Code settings.json](examples/claude-settings.json)
- [Codex hooks.json using Python on PATH](examples/codex-hooks.json)
- [Codex hooks.json for PowerShell with an absolute Python path](examples/codex-hooks.powershell.json)

Use one Codex example. The PowerShell variant uses `&` to invoke a quoted executable; use it when Codex runs hooks through PowerShell, and replace `C:/path/to/python.exe` with your Python executable's absolute path. Its syntax also handles paths containing spaces. For Command Prompt, use the regular example.

**Codex requires a separate trust step:** after saving or changing the hooks, open `/hooks` and review and trust all four notification hooks. The JSON alone does not enable trusted execution. Trust records are specific to your hook definitions and are not included in these examples.

Task-start and subagent-completion notifications are optional: remove the `UserPromptSubmit` or `SubagentStop` entries if you do not want them.
Subagent completion uses the same message as response completion.

## Notification events

The linked JSON examples map hooks as follows; availability depends on your installed agent version.

| Notification | Script event | Claude Code hook | Codex hook |
| --- | --- | --- | --- |
| Approval required | `permission` | `PermissionRequest` | `PermissionRequest` |
| Response completed | `completed` | `Stop` | `Stop` |
| Question asked | `input` | `PreToolUse` with matcher `AskUserQuestion` | Not configured |
| Task started (optional) | `started` | `UserPromptSubmit` | `UserPromptSubmit` |
| Subagent completed (optional) | `completed` | `SubagentStop` | `SubagentStop` |

For Claude Code, optional `Notification` hooks with matcher `idle_prompt` can also use the `input` event, and `StopFailure` hooks can use `error`. These are not included in the linked examples.

Use command hooks with a 10-second timeout.
For Codex, open the CLI in your VS Code terminal, run `/hooks`, and review and trust the newly configured hooks.
Restart VS Code after setup.

A completion notification means the agent finished its current response; it does not guarantee the entire task or project is complete.

## Test the notifier

After cloning the repository and creating `webhook.txt`, send a test notification.
Replace the example script path with the absolute path to your clone.

Windows PowerShell:

```powershell
'{}' | python "C:/path/to/ai-agent-hook-notification/discord_notify.py" Test completed
```

Linux / macOS:

```sh
echo '{}' | python3 "/path/to/ai-agent-hook-notification/discord_notify.py" Test completed
```

You should receive a Discord message containing the agent name, event, project name, and machine hostname.
The script does not send source code, prompts, commands, or conversation history, and disables Discord mentions.
It requests Discord's confirmation that a message was saved (`wait=true`). Failed requests or missing confirmation return a nonzero exit code and an error on standard error, so hook runners can report delivery failures.

## Troubleshooting Codex

If the direct notifier test works but Codex sends no notifications:

1. Open `/hooks` in the Codex CLI and find the entries from your user-level `hooks.json`.
2. Review and trust each notification hook. An enabled hook can still be **untrusted** or **modified**; Codex skips it until its current definition is trusted. Editing a command requires another review.
3. Check that hooks have not been disabled with `hooks = false` under `[features]` in `config.toml`.
4. Restart Codex, send a short prompt, and check for the task-start and response-completion notifications. A direct Python test verifies webhook delivery, but does not verify Codex's hook discovery, trust, or automatic triggering.

If a Windows hook reports a parser error, check the Python executable quoting described above.
If Discord confirms delivery but you cannot find a message, check the channel selected for the webhook in **Server Settings > Integrations > Webhooks**. Messages go to that channel regardless of which project triggers the hook.
See the [official Codex hooks documentation](https://learn.chatgpt.com/docs/hooks) for trust and configuration details.

## Notes

- These user-level configurations apply across projects and preserve the agents' existing approval settings.
- Keep your agents updated if hooks do not fire, and check hook support in the version you use.
- With WSL, Remote SSH, or Dev Containers, install Python and place the script, webhook file, and hook configuration in the environment where the agent executes.
