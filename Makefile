# Makefile for Raft State Machine

all: tests

tests: tests/test_raft_node.py tests/test_leader_election.py tests/test_log_compaction.py tests/test_state_machine.py

test: tests
	@python3 -m unittest discover -s tests

clean:
	@rm -rf __pycache__
