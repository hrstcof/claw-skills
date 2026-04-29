---
name: Browser Automation
description: This skill should be used when the user needs to interact with web pages, browse websites, take screenshots, fill forms, click elements, extract web content, or perform any browser automation tasks. Trigger phrases include "open webpage", "visit website", "browse", "screenshot page", "fill form", "click button", "extract from website", "web scraping", "automate browser".
version: 1.0.0
allowed-tools: Bash(playwright-cli:*)
---

# Browser Automation with playwright-cli

## Overview

This skill uses the `playwright-cli` tool for browser automation tasks. It provides capabilities for navigating websites, interacting with elements, filling forms, taking screenshots, extracting data, and more.

## Important Setup Notes

### Finding playwright-cli

If `playwright-cli` is not found in PATH, locate it dynamically:

```bash
# Find the actual path (works across macOS/Linux, Homebrew/nvm/fnm)
PCLI=$(command -v playwright-cli || npm bin -g 2>/dev/null | xargs -I{} echo {}/playwright-cli)
# If still not found, install:
npm install -g @playwright/cli@latest
```

> **Do NOT hardcode** paths like `/opt/homebrew/bin/playwright-cli`. Different systems have different npm global bin paths.

### Snapshot Output

By default, `snapshot` saves output to **files** in `.playwright-cli/` directory (not stdout).

**To read snapshot results, you MUST cat the output file:**

```bash
playwright-cli snapshot
# Then read the latest snapshot file:
cat .playwright-cli/page-*.yml | tail -200
# Or use a specific filename:
playwright-cli snapshot --filename=snap.yaml
cat .playwright-cli/snap.yaml
```

**Alternatively**, set output mode to stdout in a config file `playwright-cli.json`:
```json
{ "outputMode": "stdout" }
```

## Quick Start

```bash
# open new browser
playwright-cli open
# navigate to a page
playwright-cli goto https://example.com/
# take snapshot to get element refs
playwright-cli snapshot
# read the snapshot output (saved to .playwright-cli/ directory)
cat .playwright-cli/page-*.yml
# interact with the page using refs from the snapshot
playwright-cli click e15
playwright-cli type "page.click"
playwright-cli press Enter
# take a screenshot
playwright-cli screenshot
# close the browser
playwright-cli close
```

## Essential Commands

| Command | Description |
|---------|-------------|
| `playwright-cli open` | Start browser session |
| `playwright-cli open <url>` | Start browser and navigate |
| `playwright-cli goto <url>` | Navigate to URL |
| `playwright-cli snapshot` | Get page content with element refs |
| `playwright-cli click <ref>` | Click an element by reference |
| `playwright-cli type <ref> <text>` | Type text into input |
| `playwright-cli fill <ref> <text>` | Fill input field |
| `playwright-cli screenshot` | Take screenshot |
| `playwright-cli close` | Close browser |

## Common Workflows

### View webpage content

```bash
playwright-cli open https://example.com
playwright-cli snapshot
cat .playwright-cli/page-*.yml | tail -200
playwright-cli close
```

### Take screenshot

```bash
playwright-cli open https://example.com
playwright-cli screenshot
playwright-cli close
```

### Fill form and submit

```bash
playwright-cli open https://example.com/form
playwright-cli snapshot --filename=form.yaml
cat .playwright-cli/form.yaml          # Read refs for form fields

playwright-cli fill e1 "user@example.com"
playwright-cli fill e2 "password123"
playwright-cli click e3
playwright-cli snapshot --filename=result.yaml
cat .playwright-cli/result.yaml        # Verify submission result
playwright-cli close
```

### Extract data from page

```bash
playwright-cli open https://example.com/data
playwright-cli snapshot
cat .playwright-cli/page-*.yml         # Returns structured text content
playwright-cli close
```

## Additional Commands

### Navigation

```bash
playwright-cli go-back
playwright-cli go-forward
playwright-cli reload
```

### Keyboard

```bash
playwright-cli press Enter
playwright-cli press ArrowDown
playwright-cli keydown Shift
playwright-cli keyup Shift
```

### Mouse

```bash
playwright-cli mousemove 150 300
playwright-cli mousedown
playwright-cli mousedown right
playwright-cli mouseup
playwright-cli mouseup right
playwright-cli mousewheel 0 100
```

### Tabs

```bash
playwright-cli tab-list
playwright-cli tab-new
playwright-cli tab-new https://example.com/page
playwright-cli tab-close
playwright-cli tab-close 2
playwright-cli tab-select 0
```

### Storage

```bash
# Session state
playwright-cli state-save
playwright-cli state-save auth.json
playwright-cli state-load auth.json

# Cookies
playwright-cli cookie-list
playwright-cli cookie-get session_id
playwright-cli cookie-set session_id abc123
playwright-cli cookie-delete session_id
playwright-cli cookie-clear
```

### Network

```bash
playwright-cli route "**/*.jpg" --status=404
playwright-cli route "https://api.example.com/**" --body='{"mock": true}'
playwright-cli route-list
playwright-cli unroute "**/*.jpg"
```

### DevTools

```bash
playwright-cli console
playwright-cli console warning
playwright-cli network
playwright-cli tracing-start
playwright-cli tracing-stop
```

## Installation

```bash
# Install playwright-cli
npm install -g @playwright/cli@latest

# Install browsers (one-time, ~100MB each)
playwright-cli install-browser

# Or install with skill dependencies
playwright-cli install --skills
```

## Configuration

```bash
# Use specific browser when creating session
playwright-cli open --browser=chrome
playwright-cli open --browser=firefox
playwright-cli open --browser=webkit
playwright-cli open --browser=msedge

# Use persistent profile (by default profile is in-memory)
playwright-cli open --persistent
playwright-cli open --profile=/path/to/profile

# Close the browser
playwright-cli close
# Delete user data for the default session
playwright-cli delete-data
```

## Troubleshooting

If `playwright-cli` command not found:
```bash
npm install -g @playwright/cli@latest
playwright-cli install-browser
```

## When NOT to Use

- For simple HTTP requests without JavaScript rendering, use `curl` or `WebFetch`
- For API calls, use appropriate HTTP tools
- playwright-cli is for full browser automation with JavaScript support

## References

- [Playwright CLI Docs](https://playwright.dev)
- [Playwright API Reference](https://playwright.dev/docs/api/class-playwright)
