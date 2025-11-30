# Mobile View Testing

This automation framework supports testing your web applications in mobile viewport with device emulation.

## Quick Start

### Using Command Line Arguments (Recommended)

The easiest way to control desktop vs mobile is via command-line arguments:

**Desktop mode (default):**
```bash
python3 automation.py --config config.json --browser=desktop
```

**Mobile mode with default device (iPhone 13):**
```bash
python3 automation.py --config config.json --browser=mobile
```

**Mobile mode with specific device:**
```bash
python3 automation.py --config config.json --browser=mobile --device="iPhone 13"
python3 automation.py --config config.json --browser=mobile --device="Galaxy S21"
```

### Option 1: Using Device Name in Config (Alternative)

You can also add a `device` field to your test configuration in `config.json`:

```json
{
  "tests": [
    {
      "name": "Mobile Test",
      "url": "https://www.example.com/",
      "device": "iPhone 13",
      "steps": [...],
      "checks": [...]
    }
  ]
}
```

**Note**: CLI arguments (`--browser` and `--device`) will override config.json settings.

### Option 2: Using Custom Viewport

For custom viewport sizes, use the `viewport` field:

```json
{
  "tests": [
    {
      "name": "Custom Mobile Test",
      "url": "https://www.example.com/",
      "viewport": {
        "width": 375,
        "height": 812
      },
      "steps": [...],
      "checks": [...]
    }
  ]
}
```

## Supported Devices

The framework includes pre-configured device profiles:

### iOS Devices

- **iPhone 13** - 390x844 (recommended)
- **iPhone 13 Pro** - 390x844
- **iPhone 12** - 390x844
- **iPhone SE** - 375x667 (smaller screen)

### Android Devices

- **Galaxy S21** - 360x800
- **Galaxy S20** - 360x800

### Tablets

- **iPad Pro** - 1024x1366
- **iPad** - 768x1024

## Features

When using mobile device emulation:

- ✅ **Correct Viewport Size** - Matches the actual device screen dimensions
- ✅ **Mobile User Agent** - Automatically sets appropriate mobile user agent
- ✅ **Touch Support** - Enables touch events for mobile interactions
- ✅ **Device Scale Factor** - Sets proper pixel density
- ✅ **Mobile Headers** - Automatically adjusts `sec-ch-ua-mobile` to `?1`

## Example Configuration

```json
{
  "tests": [
    {
      "name": "Insurance flow bike - Mobile",
      "url": "https://example.com/",
      "device": "iPhone 13",
      "cookies_file": "cookies.txt",
      "headers": {
        "cookie": "...",
        "accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "accept-language": "en-GB,en-US;q=0.9,en;q=0.8"
      },
      "steps": [
        {
          "type": "click",
          "name": "Click on menu",
          "selector": "button.menu-toggle"
        }
      ],
      "checks": [
        {
          "name": "Page loads successfully",
          "type": "exists",
          "selector": "body"
        }
      ]
    }
  ]
}
```

## Custom Viewport

If you need a custom viewport size not covered by the pre-configured devices:

```json
{
  "name": "Custom Mobile Test",
  "url": "https://www.example.com/",
  "viewport": {
    "width": 414,
    "height": 896
  }
}
```

**Note**: Custom viewport only sets screen size. For full mobile emulation (user agent, touch support, etc.), use a device name instead.

## Combining with Visible Mode

You can combine mobile viewport with visible mode to see the mobile view:

```bash
python3 automation.py --config config.json --visible
```

This will open a browser window showing the mobile viewport size.

## Headers Behavior

When using a mobile device:

1. The framework automatically sets a mobile user agent
2. `sec-ch-ua-mobile` header is automatically set to `?1`
3. If you specify a custom `user-agent` in headers, it will override the device's default user agent

## Screenshots and Videos

- Screenshots are captured at the mobile viewport size
- Videos are recorded at the mobile viewport size
- Reports show the mobile-sized screenshots and videos

## Tips

1. **Use Device Names**: Prefer device names over custom viewport for realistic emulation
2. **Test Multiple Devices**: Create separate tests for different device sizes to ensure responsive design works
3. **Check Touch Interactions**: Mobile devices enable touch, which may affect how elements are clicked
4. **User Agent Override**: If your site requires specific mobile user agents, you can override in headers

## Troubleshooting

**Device name not recognized?**
- Check spelling (case-sensitive)
- Use one of the supported device names listed above
- Check console output for available devices

**Viewport not changing?**
- Ensure `device` or `viewport` is at the test level (not nested)
- Check that the device name is supported
- Look for error messages in the console

**Headers not working?**
- Mobile user agent is set automatically unless overridden
- `sec-ch-ua-mobile` is automatically adjusted
- Custom headers in config still work as expected

