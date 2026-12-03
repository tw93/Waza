# Rendering Bug Debug Reference

## Rendering Bug Mode

Activate when: "PDF looks wrong", "page break issue", "font not rendering", broken PDF output, print layout wrong.

### WeasyPrint

- `rgba()` causes double-rectangle bug: use solid hex colors instead
- `page-break-inside: avoid` is often ignored: use explicit breaks
- Float-based layouts often break at page boundaries: prefer flexbox or block
- External font URLs blocked at render time: embed fonts as base64 or host locally

### Font Loading

- Format support: WeasyPrint prefers WOFF/TTF; WOFF2 support depends on version

### Page Overflow

- Orphan/widow control: `orphans: 3; widows: 3` in `@page` body rule

### Browser Print CSS

- `@page` margin must account for printer unprintable area (~6mm minimum)
- Test with `window.print()` in browser DevTools, not just visual preview
