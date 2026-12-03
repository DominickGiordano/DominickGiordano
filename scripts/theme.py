"""Lumist palette shared by the generated cards. Each card is written once per theme."""

SANS = "Archivo, 'Helvetica Neue', Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"

THEMES = {
    "light": dict(
        bg="#f3efe6", tile="#fbf8f1", line="#ded6c6", floor="#e7e0d3", ink="#111418", muted="#616463",
        accent="#5943c0", glow="#afa3ff",
        # top, left and right faces per level, lightest to strongest
        levels=[("#d8d0ff", "#b3a8ec", "#c5bbf6"), ("#afa3ff", "#8576e0", "#9a8df0"),
                ("#6957d8", "#4a39b0", "#5947c4"), ("#5943c0", "#3a2b8a", "#4834a8")],
    ),
    "dark": dict(
        bg="#0f1217", tile="#161a21", line="#262b35", floor="#171b22", ink="#f3efe6", muted="#a7a9a8",
        accent="#afa3ff", glow="#5943c0",
        levels=[("#3b2f80", "#271f57", "#30276b"), ("#5943c0", "#3a2c80", "#4a38a0"),
                ("#6957d8", "#4536a0", "#5847bc"), ("#afa3ff", "#7467c4", "#9184e6")],
    ),
}
