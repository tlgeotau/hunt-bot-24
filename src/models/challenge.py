from dataclasses import dataclass


@dataclass
class Challenge:
    challenge_id: str
    challenge_name: str
    challenge_definition: str