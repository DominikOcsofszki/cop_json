from typing import Literal, Annotated
from pydantic import BaseModel, Field


class Component(BaseModel):
    span: int = Field(default=6, ge=1, le=12)
    variant: str | None = None
    class_name: str | None = None


class HeadingField(Component):
    type: Literal["heading"] = "heading"
    text: str
    level: Literal[1, 2, 3] = 2


class ParagraphField(Component):
    type: Literal["paragraph"] = "paragraph"
    text: str


class TextField(Component):
    type: Literal["text"] = "text"
    text: str


class ButtonField(Component):
    type: Literal["button"] = "button"
    text: str
    href: str | None = None
    variant: Literal["primary", "secondary", "ghost"] = "primary"


class BadgeField(Component):
    type: Literal["badge"] = "badge"
    text: str
    variant: Literal["default", "success", "warning", "muted"] = "default"


class InputField(Component):
    type: Literal["input"] = "input"
    placeholder: str = ""


class ImageField(Component):
    type: Literal["image"] = "image"
    src: str
    alt: str = ""
    rounded: bool = True


class CardField(Component):
    type: Literal["card"] = "card"
    title: str
    text: str


class DividerField(Component):
    type: Literal["divider"] = "divider"
    span: int = 12


PageItem = Annotated[
    HeadingField
    | ParagraphField
    | TextField
    | ButtonField
    | BadgeField
    | InputField
    | ImageField
    | CardField
    | DividerField,
    Field(discriminator="type"),
]


class Row(BaseModel):
    type: Literal["row"] = "row"
    items: list[PageItem]
    gap: Literal["sm", "md", "lg"] = "md"
    align: Literal["start", "center", "end"] = "start"


class Section(BaseModel):
    type: Literal["section"] = "section"
    id: str | None = None
    variant: Literal["hero", "default", "muted", "cards", "contact"] = "default"
    rows: list[Row]


class WebsitePage(BaseModel):
    title: str
    sections: list[Section]
