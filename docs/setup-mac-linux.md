[← Back to the README](../README.md) · [All guides](README.md)

# Set up on macOS or Linux

You need the same things as on Windows: a Claude Pro or Max plan, a computer you leave on, and Claude Code logged in. See [Before you start](setup-windows.md#before-you-start).

1. **Python 3:** macOS has it already, or run `brew install python`. On Linux, use your package manager, for example `sudo apt install python3`.
2. **Claude Code:** run `curl -fsSL https://claude.ai/install.sh | bash`, then `claude` to log in.
3. **Download and run:**
   ```bash
   git clone https://github.com/prateeekphukar/claude-usage-monitor.git
   cd claude-usage-monitor
   python3 monitor.py
   ```
4. Open **http://localhost:8765**.
5. Sign in to sync: see [Sign in and sync](phone.md#sign-in-and-sync).

To keep it running after you close the terminal: `nohup python3 monitor.py >/dev/null 2>&1 &`
To start it at boot on Linux, add this line with `crontab -e`:
`@reboot cd /path/to/claude-usage-monitor && python3 monitor.py >/dev/null 2>&1`

> **macOS note:** Claude Code saves its login in the macOS Keychain. The monitor reads it from there. The first time, macOS may ask whether to allow access; click **Always Allow**. The macOS path hasn't been tested yet; please open an issue if it doesn't work.
