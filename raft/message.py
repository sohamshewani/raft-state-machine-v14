# raft/message.py

from typing import List, Optional, Union
from raft.utils import Term, NodeId


class Message:
    class MessageTypes:
        REQUEST_VOTE = 1
        APPEND_ENTRIES = 2
        HEARTBEAT = 3

    def __init__(self, message_type: int, term: Term, leader_id: NodeId, prev_log_index: int, prev_log_term: Term, leader_commit: int, entries: List[LogEntry], leader_context: Optional[dict] = None):
        self.message_type = message_type
        self.term = term
        self.leader_id = leader_id
        self.prev_log_index = prev_log_index
        self.prev_log_term = prev_log_term
        self.leader_commit = leader_commit
        self.entries = entries
        self.leader_context = leader_context
