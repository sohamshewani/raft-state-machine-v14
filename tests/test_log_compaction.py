# tests/test_log_compaction.py

import pytest
from raft.utils import Config, Term, NodeId
from raft.log_compaction import LogCompaction


def test_log_compaction_init():
    config = Config(nodes=['node1', 'node2', 'node3'], election_timeout=5000)
    log_compaction = LogCompaction(config)
    assert log_compaction.config == config
    assert log_compaction.current_term == Term(0)


def test_install_snapshot():
    config = Config(nodes=['node1', 'node2', 'node3'], election_timeout=5000)
    log_compaction = LogCompaction(config)
    # Simulate install snapshot
    pass