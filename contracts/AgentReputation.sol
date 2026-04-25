// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

/// @title Minimal ERC-8004-style agent reputation registry.
/// @notice Fallback contract used only if no pre-deployed registry exists on
///         Arc testnet at hackathon build time. Intentionally tiny — this is
///         a per-agent success/fail counter, nothing else.
contract AgentReputation {
    struct Record {
        uint64 completed;
        uint64 failed;
    }

    mapping(bytes32 => Record) public records;

    event Completed(bytes32 indexed agentId, uint64 newCount);
    event Failed(bytes32 indexed agentId, uint64 newCount);

    function reward(bytes32 agentId) external {
        Record storage r = records[agentId];
        unchecked { r.completed += 1; }
        emit Completed(agentId, r.completed);
    }

    function slash(bytes32 agentId) external {
        Record storage r = records[agentId];
        unchecked { r.failed += 1; }
        emit Failed(agentId, r.failed);
    }

    function get(bytes32 agentId) external view returns (uint64 completed, uint64 failed) {
        Record memory r = records[agentId];
        return (r.completed, r.failed);
    }
}
