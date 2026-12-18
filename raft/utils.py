# raft/utils.py

from enum import Enum, IntEnum
from typing import Any, Dict, List, Optional, Union
from dataclasses import dataclass
from datetime import datetime
from random import randint


class Config:
    def __init__(self, nodes: List[NodeId], election_timeout: int):
        self.nodes = nodes
        self.election_timeout = election_timeout

class Term(IntEnum):
    def __init__(self, term: int):
        self.term = term

class State(Enum):
    FOLLOWER = 1
    CANDIDATE = 2
    LEADER = 3

class NodeId(str):
    pass

class LogEntry:
    def __init__(self, index: int, term: Term, entry_type: int, command: Optional[Any] = None):
        self.index = index
        self.term = term
        self.entry_type = entry_type
        self.command = command

class EntryType(IntEnum):
    COMMAND = 1
