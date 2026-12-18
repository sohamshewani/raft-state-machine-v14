# raft/state_machine.py

import asyncio
from raft.utils import Config, Term, State, LogEntry, EntryType, MessageTypes, NodeId
from raft.message import Message


class StateMachine:
    def __init__(self, config: Config):
        self.config = config
        self.current_term = Term()
        self.voted_for = None
        self.log = []
        self.commit_index = 0
        self.last_applied = 0
        self.state = State.FOLLOWER
        self.apply_log()

    def apply_log(self):
        # Apply log entries to state machine
        for entry in self.log[self.last_applied + 1: self.commit_index + 1]:
            if entry.entry_type == EntryType.COMMAND:
                self.execute_command(entry.command)

    def execute_command(self, command):
        # Execute command
        pass

    def append_entries(self, leader_id: NodeId, entries: [LogEntry], leader_commit: int):
        if leader_commit > self.commit_index:
            self.commit_index = min(leader_commit, self.log[-1].index if self.log else 0)
        for entry in entries:
            if not self.log or entry.index > self.log[-1].index:
                self.log.append(entry)
            elif entry.index == self.log[-1].index:
                # Duplicate entry, ignore
                continue
            else:
                # Overwrite entry
                self.log = self.log[:self.log.index(entry)] + [entry]

    def install_snapshot(self, leader_id: NodeId, snapshot: bytes):
        # Install snapshot
        pass

    def handle_message(self, message: Message):
        if message.message_type == MessageTypes.REQUEST_VOTE:
            self.handle_request_vote(message)
        elif message.message_type == MessageTypes.APPEND_ENTRIES:
            self.handle_append_entries(message)
        elif message.message_type == MessageTypes.HEARTBEAT:
            self.handle_heartbeat(message)

    def handle_request_vote(self, message: Message):
        # Handle request vote
        pass

    def handle_append_entries(self, message: Message):
        # Handle append entries
        pass

    def handle_heartbeat(self, message: Message):
        # Handle heartbeat
        pass
