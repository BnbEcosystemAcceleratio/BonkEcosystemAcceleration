// SPDX-License-Identifier: MIT
pragma solidity ^0.8.23;

contract AgentBountyRegistry {
    struct Agent {
        address owner;
        string metaURI;
        bool active;
    }

    struct Bounty {
        address sponsor;
        uint256 amount;
        bytes32 taskId;
        bool claimed;
    }

    mapping(bytes32 => Agent) public agents;
    mapping(bytes32 => Bounty) public bounties;
    mapping(bytes32 => bytes32) public proofs;

    event AgentRegistered(bytes32 indexed agentId, address indexed owner, string metaURI);
    event BountyFunded(bytes32 indexed bountyId, address indexed sponsor, uint256 amount, bytes32 taskId);
    event ProofSubmitted(bytes32 indexed bountyId, bytes32 perfHash);
    event Claimed(bytes32 indexed bountyId, bytes32 indexed agentId, address indexed to, uint256 amount);

    modifier onlyAgentOwner(bytes32 agentId) {
        require(agents[agentId].owner == msg.sender, "not owner");
        _;
    }

    function registerAgent(bytes32 agentId, string calldata metaURI) external {
        require(agents[agentId].owner == address(0), "exists");
        agents[agentId] = Agent({owner: msg.sender, metaURI: metaURI, active: true});
        emit AgentRegistered(agentId, msg.sender, metaURI);
    }

    function setAgentActive(bytes32 agentId, bool active) external onlyAgentOwner(agentId) {
        agents[agentId].active = active;
    }

    function fundBounty(bytes32 bountyId, bytes32 taskId) external payable {
        require(bounties[bountyId].sponsor == address(0), "bounty exists");
        require(msg.value > 0, "no value");
        bounties[bountyId] = Bounty({sponsor: msg.sender, amount: msg.value, taskId: taskId, claimed: false});
        emit BountyFunded(bountyId, msg.sender, msg.value, taskId);
    }

    function submitProof(bytes32 bountyId, bytes32 perfHash) external {
        require(bounties[bountyId].sponsor != address(0), "no bounty");
        proofs[bountyId] = perfHash;
        emit ProofSubmitted(bountyId, perfHash);
    }

    function claim(bytes32 bountyId, bytes32 agentId, bytes calldata sponsorSignature) external {
        Bounty storage b = bounties[bountyId];
        require(!b.claimed, "claimed");
        require(agents[agentId].active, "agent inactive");
        require(proofs[bountyId] != bytes32(0), "no proof");

        bytes32 msgHash = keccak256(abi.encodePacked("CLAIM", bountyId, agentId, proofs[bountyId], address(this)));
        address signer = recoverEthSignedMessage(msgHash, sponsorSignature);
        require(signer == b.sponsor, "invalid signer");

        b.claimed = true;
        uint256 amount = b.amount;
        b.amount = 0;
        (bool ok, ) = agents[agentId].owner.call{value: amount}("");
        require(ok, "transfer failed");
        emit Claimed(bountyId, agentId, agents[agentId].owner, amount);
    }

    function recoverEthSignedMessage(bytes32 msgHash, bytes memory signature) internal pure returns (address) {
        require(signature.length == 65, "bad sig");
        bytes32 r; bytes32 s; uint8 v;
        assembly {
            r := mload(add(signature, 0x20))
            s := mload(add(signature, 0x40))
            v := byte(0, mload(add(signature, 0x60)))
        }
        bytes32 ethHash = keccak256(abi.encodePacked("\x19Ethereum Signed Message:\n32", msgHash));
        return ecrecover(ethHash, v, r, s);
    }
}
