"""
SASS (NVIDIA Assembly) Parser
Parses SASS instructions and extracts control flow information
"""

import re
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass


@dataclass
class Instruction:
    """Represents a single SASS instruction"""
    address: int
    opcode: str
    operands: List[str]
    raw: str
    is_branch: bool = False
    is_sync: bool = False
    branch_target: Optional[int] = None
    
    def __repr__(self):
        return f"Instruction(0x{self.address:08x}: {self.opcode} {', '.join(self.operands)})"


class SASSParser:
    """
    Parser for NVIDIA SASS assembly code
    Extracts instructions and identifies control flow
    """
    
    # Common SASS branch instructions
    BRANCH_OPS = {
        'BRA', 'BRX', 'JMP', 'JMX', 'CALL', 
        'BRK', 'CONT', 'RET', 'EXIT',
        'SSY', 'PBK', 'PCNT',  # Sync stack operations
        '@!P', '@P',  # Predicated branches
    }
    
    # Synchronization instructions
    SYNC_OPS = {'BAR', 'MEMBAR', 'SYNC', 'SSY', 'WARPSYNC'}
    
    def __init__(self):
        self.instructions: List[Instruction] = []
        self.labels: Dict[str, int] = {}
        
    def parse_file(self, filename: str) -> List[Instruction]:
        """Parse SASS code from a file"""
        with open(filename, 'r') as f:
            content = f.read()
        return self.parse(content)
    
    def parse(self, sass_code: str) -> List[Instruction]:
        """Parse SASS code from a string"""
        self.instructions = []
        self.labels = {}
        
        lines = sass_code.strip().split('\n')
        current_address = 0
        
        for line in lines:
            line = line.strip()
            
            # Skip empty lines and comments
            if not line or line.startswith('//') or line.startswith('#'):
                continue
            
            # Check for labels
            if line.endswith(':'):
                label = line[:-1]
                self.labels[label] = current_address
                continue
            
            # Parse instruction
            instr = self._parse_instruction(line, current_address)
            if instr:
                self.instructions.append(instr)
                current_address += 4  # SASS instructions are 4 bytes
        
        # Resolve branch targets
        self._resolve_branch_targets()
        
        return self.instructions
    
    def _parse_instruction(self, line: str, address: int) -> Optional[Instruction]:
        """Parse a single instruction line"""
        # Remove leading address if present
        line = re.sub(r'^\s*0x[0-9a-fA-F]+:\s*', '', line)
        
        # Extract predicate if present
        predicate = None
        if line.startswith('@'):
            match = re.match(r'@(!?P\d+)\s+', line)
            if match:
                predicate = match.group(1)
                line = line[match.end():]
        
        # Split into opcode and operands
        parts = re.split(r'\s+', line, maxsplit=1)
        if not parts:
            return None
        
        opcode = parts[0].upper()
        operands = []
        
        if len(parts) > 1:
            # Parse operands
            operands_str = parts[1]
            # Simple comma split (could be more sophisticated)
            operands = [op.strip() for op in operands_str.split(',')]
        
        # Determine if this is a branch
        is_branch = any(opcode.startswith(bop) for bop in self.BRANCH_OPS)
        is_sync = any(opcode.startswith(sop) for sop in self.SYNC_OPS)
        
        # Extract branch target if present
        branch_target = None
        if is_branch and operands:
            # Look for address or label in operands
            for op in operands:
                # Try to parse as hex address
                match = re.search(r'0x([0-9a-fA-F]+)', op)
                if match:
                    branch_target = int(match.group(1), 16)
                    break
        
        return Instruction(
            address=address,
            opcode=opcode,
            operands=operands,
            raw=line,
            is_branch=is_branch,
            is_sync=is_sync,
            branch_target=branch_target
        )
    
    def _resolve_branch_targets(self):
        """Resolve symbolic labels to addresses"""
        for instr in self.instructions:
            if instr.is_branch and instr.branch_target is None:
                # Check if any operand is a label
                for op in instr.operands:
                    if op in self.labels:
                        instr.branch_target = self.labels[op]
                        break
    
    def get_basic_blocks(self) -> List[Tuple[int, int]]:
        """
        Identify basic block boundaries
        Returns list of (start_address, end_address) tuples
        """
        if not self.instructions:
            return []
        
        block_starts = {self.instructions[0].address}
        
        # Add block starts after branches and at branch targets
        for instr in self.instructions:
            if instr.is_branch or instr.opcode == 'RET' or instr.opcode == 'EXIT':
                # Next instruction starts a new block
                idx = self.instructions.index(instr)
                if idx + 1 < len(self.instructions):
                    block_starts.add(self.instructions[idx + 1].address)
            
            # Branch target starts a new block
            if instr.branch_target is not None:
                block_starts.add(instr.branch_target)
        
        # Create blocks
        sorted_starts = sorted(block_starts)
        blocks = []
        
        for i, start in enumerate(sorted_starts):
            # Find end of block
            if i + 1 < len(sorted_starts):
                end = sorted_starts[i + 1] - 4
            else:
                end = self.instructions[-1].address
            
            blocks.append((start, end))
        
        return blocks
    
    def print_instructions(self):
        """Print all parsed instructions"""
        print("Parsed SASS Instructions:")
        print("-" * 70)
        for instr in self.instructions:
            branch_info = f" -> 0x{instr.branch_target:08x}" if instr.branch_target else ""
            print(f"0x{instr.address:08x}: {instr.opcode:12} {', '.join(instr.operands)}{branch_info}")
        print("-" * 70)

