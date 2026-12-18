# raft/log_compaction.py

from raft.utils import Config, Term, NodeId
from raft.message import Message


class LogCompaction:
    def __init__(self, config: Config):
        self.config = config
        self.current_term = Term()
        self.voted_for = None
        self.log = []
        self.commit_index = 0
        self.last_applied = 0
        self.state = State.FOLLOWER
        self.next_index = {node_id: len(self.log) + 1 for node_id in self.config.nodes}
        self.match_index = {node_id: 0 for node_id in self.config.nodes}

    def install_snapshot(self, leader_id: NodeId, snapshot: bytes):
        # Implement install snapshot logic
        pass
