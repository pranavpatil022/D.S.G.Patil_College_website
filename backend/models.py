from dataclasses import dataclass


@dataclass
class Statistic:
    label: str
    value: int


@dataclass
class Highlight:
    title: str
    text: str
