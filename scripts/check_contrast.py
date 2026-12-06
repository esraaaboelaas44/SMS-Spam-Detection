#!/usr/bin/env python3
"""
WCAG Contrast Checker for SMS Spam Detector frontend.
Run with: python scripts/check_contrast.py

Checks all text/background color pairs in frontend/src/styles/tokens.css
against WCAG AA requirements:
- Normal text: 4.5:1 minimum
- UI borders/outlines: 3:1 minimum
"""

import re
import sys
from pathlib import Path


def hex_to_rgb(hex_color):
    """Convert hex color to RGB tuple. Returns None for rgba()."""
    if hex_color.startswith('rgba'):
        return None
    hex_color = hex_color.lstrip('#')
    return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))


def relative_luminance(rgb):
    """Calculate relative luminance per WCAG."""
    r, g, b = [c / 255.0 for c in rgb]

    def linear(c):
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4

    r, g, b = linear(r), linear(g), linear(b)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast_ratio(hex1, hex2):
    """Calculate WCAG contrast ratio between two hex colors."""
    rgb1 = hex_to_rgb(hex1)
    rgb2 = hex_to_rgb(hex2)
    if not rgb1 or not rgb2:
        return None
    l1 = relative_luminance(rgb1)
    l2 = relative_luminance(rgb2)
    lighter = max(l1, l2)
    darker = min(l1, l2)
    return (lighter + 0.05) / (darker + 0.05)


def extract_theme_colors(css, theme):
    """Extract all --color-* variables from a theme media query."""
    pattern = rf'@media \(prefers-color-scheme: {theme}\) \{{[^}}]*\}}'
    match = re.search(pattern, css, re.DOTALL)
    if not match:
        return {}
    theme_css = match.group(0)
    colors = {}
    for line in theme_css.split('\n'):
        line = line.strip()
        if line.startswith('--color-') and ':' in line:
            key, val = line.split(':', 1)
            key = key.strip().replace('--color-', '')
            val = val.strip().rstrip(';')
            colors[key] = val
    return colors


def main():
    css_path = Path('frontend/src/styles/tokens.css')
    if not css_path.exists():
        print(f"Error: {css_path} not found")
        sys.exit(1)

    css = css_path.read_text()

    light = extract_theme_colors(css, 'light')
    dark = extract_theme_colors(css, 'dark')

    # All text/background pairs to check
    pairs = [
        # (name, fg_var, bg_var, is_border)
        ('Body text', 'text', 'bg', False),
        ('Muted text', 'text-muted', 'bg', False),
        ('Subtle text', 'text-subtle', 'bg', False),
        ('Primary button text', 'primary', 'text-inverse', False),
        ('Primary button hover', 'primary-hover', 'text-inverse', False),
        ('Secondary button text', 'secondary', 'bg-elevated', False),
        ('Secondary button hover', 'secondary-hover', 'bg-elevated', False),
        ('SPAM verdict text', 'spam-text', 'spam-bg', False),
        ('SPAM verdict border', 'spam-border', 'spam-bg', True),
        ('SPAM button text', 'spam', 'text-inverse', False),
        ('HAM verdict text', 'ham-text', 'ham-bg', False),
        ('HAM verdict border', 'ham-border', 'ham-bg', True),
        ('HAM button text', 'ham', 'text-inverse', False),
        ('Primary link text', 'primary-text', 'primary-light', False),
        ('Border on bg', 'border', 'bg', True),
        ('Border strong on bg', 'border-strong', 'bg', True),
        ('Focus outline', 'focus', 'bg', True),
        ('Phone highlight', 'highlight-phone', 'highlight-phone-bg', False),
        ('Money highlight', 'highlight-money', 'highlight-money-bg', False),
        ('URL highlight', 'highlight-url', 'highlight-url-bg', False),
        ('Email highlight', 'highlight-email', 'highlight-email-bg', False),
        ('Caps highlight', 'highlight-caps', 'highlight-caps-bg', False),
        ('Exclamation highlight', 'highlight-exclamation', 'highlight-exclamation-bg', False),
        ('Phonetoken', 'token-phonetoken', 'token-phonetoken-bg', False),
        ('Moneytoken', 'token-moneytoken', 'token-moneytoken-bg', False),
        ('Urltoken', 'token-urltoken', 'token-urltoken-bg', False),
        ('Numtoken', 'token-numtoken', 'token-numtoken-bg', False),
        ('Emailtoken', 'token-emailtoken', 'token-emailtoken-bg', False),
        ('Input text', 'text', 'bg-elevated', False),
        ('Input border', 'border', 'bg-elevated', True),
        ('Input placeholder', 'text-subtle', 'bg-elevated', False),
    ]

    def check_theme(theme_name, colors):
        print(f'=== {theme_name.upper()} THEME ===')
        print(f"{'Pair':<35} {'FG':<10} {'BG':<10} {'Ratio':>8} {'Req':>6} {'Status':>6}")
        print('-' * 85)
        failures = []
        for name, fg_var, bg_var, is_border in pairs:
            fg = colors.get(fg_var)
            bg = colors.get(bg_var)
            if not fg or not bg:
                continue
            ratio = contrast_ratio(fg, bg)
            if ratio is None:
                print(f'{name:<35} {fg:<10} {bg:<10} {"N/A":>8} {"-":>6} {"SKIP":>6}')
                continue
            req = '3:1' if is_border else '4.5:1'
            min_ratio = 3.0 if is_border else 4.5
            status = 'PASS' if ratio >= min_ratio else 'FAIL'
            if status == 'FAIL':
                failures.append((name, fg, bg, ratio, req))
            print(f'{name:<35} {fg:<10} {bg:<10} {ratio:>7.2f}:1 {req:>6} {status:>6}')
        print()
        return failures

    light_failures = check_theme('light', light)
    dark_failures = check_theme('dark', dark)

    print('=== SUMMARY ===')
    all_failures = light_failures + dark_failures
    if not all_failures:
        print('All pairs PASS')
        return 0
    else:
        print('FAILURES:')
        for name, fg, bg, ratio, req in all_failures:
            print(f'  {name}: {fg} on {bg} = {ratio:.2f}:1 (need {req})')
        return 1


if __name__ == '__main__':
    sys.exit(main())