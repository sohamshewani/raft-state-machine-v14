# raft/raft_node.py

import asyncio
from raft.state_machine import StateMachine
from raft.message import Message
from raft.utils import Config, Term, NodeId


class RaftNode:
    def __init__(self, config: Config):
        self.config = config
        self.state_machine = StateMachine(config)
        self.current_term = Term()
        self.voted_for = None
        self.log = []
        self.commit_index = 0
        self.last_applied = 0
        self.state = State.FOLLOWER
        self.next_index = {node_id: len(self.log) + 1 for node_id in self.config.nodes}
        self.match_index = {node_id: 0 for node_id in self.config.nodes}
        self.election_timeout = asyncio.get_event_loop().time() + config.election_timeout
        self.message_queue = asyncio.Queue()

    async def start(self):
        while True:
            await self.message_handler()
            await self.election_timeout_handler()
            await self.append_entries_handler()

    async def message_handler(self):
        if not self.message_queue.empty():
            message = await self.message_queue.get()
            self.state_machine.handle_message(message)

    async def election_timeout_handler(self):
        if self.current_term >= self.election_timeout:
            await self.request_vote()

    async def append_entries_handler(self):
        if self.state == State.LEADER:
            for node_id, next_index in self.next_index.items():
                if next_index <= self.commit_index:
                    continue
                entries = self.log[self.match_index[node_id]: next_index]
                leader_commit = min(self.commit_index, self.log[-1].index if self.log else 0)
                message = Message(
                    message_type=MessageTypes.APPEND_ENTRIES,
                    term=self.current_term,
                    leader_id=self.config.nodes[0],
                    prev_log_index=0,
                    prev_log_term=0,
                    leader_commit=leader_commit,
                    entries=entries,
                    leader_context=None
                )
                self.message_queue.put_nowait(message)

    async def request_vote(self):
        self.state = State.CANDIDATE
        self.current_term += 1
        self.voted_for = self.config.nodes[0]
        votes = 1
        for node_id in self.config.nodes:
            if node_id == self.config.nodes[0]:
                continue
            message = Message(
                message_type=MessageTypes.REQUEST_VOTE,
                term=self.current_term,
                candidate_id=self.config.nodes[0],
                last_log_index=self.log[-1].index if self.log else 0,
                last_log_term=self.log[-1].term if self.log else 0,
                vote_granted=None
            )
            self.message_queue.put_nowait(message)
        self.election_timeout = asyncio.get_event_loop().time() + self.config.election_timeout

    async def handle_message(self, message: Message):
        if message.message_type == MessageTypes.REQUEST_VOTE:
            self.handle_request_vote(message)
        elif message.message_type == MessageTypes.APPEND_ENTRIES:
            self.handle_append_entries(message)
        elif message.message_type == MessageTypes.HEARTBEAT:
            self.handle_heartbeat(message)

    def handle_request_vote(self, message: Message):
        if self.voted_for is None or self.voted_for == message.candidate_id:
            if self.log and self.log[-1].term == message.last_log_term:
                self.voted_for = message.candidate_id
                message.vote_granted = True
                self.message_queue.put_nowait(message)
            else:
                message.vote_granted = False
                self.message_queue.put_nowait(message)

    def handle_append_entries(self, message: Message):
        if message.term > self.current_term:
            self.current_term = message.term
            self.state = State.FOLLOWER
            self.message_queue.put_nowait(Message(
                message_type=MessageTypes.APPEND_ENTRIES,
                term=self.current_term,
                leader_id=self.config.nodes[0],
                prev_log_index=0,
                prev_log_term=0,
                leader_commit=0,
                entries=[],
                leader_context=None
            ))
        elif message.term == self.current_term:
            self.match_index[message.leader_id] = max(self.match_index[message.leader_id], message.prev_log_index)
            self.state_machine.append_entries(message.leader_id, message.entries, message.leader_commit)
            if message.prev_log_index <= self.commit_index:
                self.message_queue.put_nowait(Message(
                    message_type=MessageTypes.APPEND_ENTRIES,
                    term=self.current_term,
                    leader_id=self.config.nodes[0],
                    prev_log_index=self.commit_index + 1,
                    prev_log_term=0,
                    leader_commit=0,
                    entries=[],
                    leader_context=None
                ))
            else:
                self.message_queue.put_nowait(Message(
                    message_type=MessageTypes.HEARTBEAT,
                    term=self.current_term,
                    leader_id=self.config.nodes[0],
                    leader_context=None
                ))
