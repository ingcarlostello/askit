from typing import Final, Literal

# The widget's look (design 2f): the color goes on the bubble and the send
# button, as #rrggbb in lowercase, Askit's lime until the owner picks one.
WIDGET_COLOR_PATTERN: Final = r"^#[0-9a-f]{6}$"
DEFAULT_WIDGET_COLOR: Final = "#c7f33c"
# The bottom corner the bubble sits in.
type WidgetPosition = Literal["left", "right"]
WIDGET_POSITIONS: Final = ("left", "right")
DEFAULT_WIDGET_POSITION: Final = "right"

# The sites a widget may show on (plan, 8.3), as origins: at most 20.
MAX_ALLOWED_ORIGINS: Final = 20
# "https://" and a host name of at most 253 characters, or a local one with a port.
ORIGIN_MAX_LENGTH: Final = 270
