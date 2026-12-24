# Run from the repository root: vhs demo/demo.tape
Output assets/demo.gif

Require python3

Set Shell "bash"
Set FontFamily "DejaVu Sans Mono"
Set FontSize 16
Set Width 1000
Set Height 800
Set Padding 20
Set Framerate 15
Set Theme { "name": "readable", "black": "#484f58", "red": "#ff7b72", "green": "#56d364", "yellow": "#e3b341", "blue": "#79c0ff", "magenta": "#d2a8ff", "cyan": "#56d4dd", "white": "#e6edf3", "brightBlack": "#a8b3bf", "brightRed": "#ffa198", "brightGreen": "#7ee787", "brightYellow": "#f2cc60", "brightBlue": "#a5d6ff", "brightMagenta": "#e2c5ff", "brightCyan": "#76e3ea", "brightWhite": "#ffffff", "background": "#0d1117", "foreground": "#e6edf3", "selection": "#264f78", "cursor": "#e6edf3" }

Hide
Type "clear && python3 -I -B demo/replay.py; sleep 30"
Enter
Show

Wait+Screen@90s /A1 counts 30/
Sleep 1s
Screenshot assets/report.png

Wait+Screen@90s /Submit these 4 entries/
Sleep 1s
Screenshot assets/approval.png

Wait+Screen@90s /submitted and recorded/
Sleep 4s
