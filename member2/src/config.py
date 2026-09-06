from dataclasses import dataclass


@dataclass
class Member2Config:

    frequency_bin_mhz: float = 5.0

    min_pulses_for_confidence: int = 3

    output_version: str = "member2-v1"


CONFIG = Member2Config()