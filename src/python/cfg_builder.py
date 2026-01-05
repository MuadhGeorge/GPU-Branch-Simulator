"""
Control Flow Graph Builder
Constructs CFG from parsed SASS instructions
"""

from typing import List, Dict, Set, Optional
from dataclasses import dataclass, field
from .sass_parser import Instruction


@dataclass
class BasicBlock:
    """Represents a basic block in the CFG"""
    id: int
    start_addr: int
    end_addr: int
    instructions: List[Instruction] = field(default_factory=list)
    successors: Set[int] = field(default_factory=set)
    predecessors: Set[int] = field(default_factory=set)
    is_branch: bool = False
    is_loop_header: bool = False
    is_reconverge: bool = False
    
    def __repr__(self):
        return f"BB{self.id}[0x{self.start_addr:x}-0x{self.end_addr:x}]"
    
    def add_successor(self, block_id: int):
        """Add a successor block"""
        self.successors.add(block_id)
    
    def add_predecessor(self, block_id: int):
        """Add a predecessor block"""
        self.predecessors.add(block_id)


class CFGBuilder:
    """
    Builds a Control Flow Graph from SASS instructions
    """
    
    def __init__(self):
        self.blocks: Dict[int, BasicBlock] = {}
        self.addr_to_block: Dict[int, int] = {}
        self.entry_block: Optional[int] = None
        
    def build(self, instructions: List[Instruction]) -> Dict[int, BasicBlock]:
        """Build CFG from instructions"""
        if not instructions:
            return {}
        
        # Step 1: Create basic blocks
        self._create_basic_blocks(instructions)
        
        # Step 2: Build edges
        self._build_edges()
        
        # Step 3: Identify special blocks
        self._identify_special_blocks()
        
        return self.blocks
    
    def _create_basic_blocks(self, instructions: List[Instruction]):
        """Create basic blocks from instructions"""
        # Identify block boundaries
        block_starts = {instructions[0].address}
        
        for i, instr in enumerate(instructions):
            # Branch/jump instructions end a block
            if instr.is_branch or instr.opcode in {'RET', 'EXIT'}:
                # Next instruction starts new block
                if i + 1 < len(instructions):
                    block_starts.add(instructions[i + 1].address)
                
                # Branch target starts new block
                if instr.branch_target is not None:
                    block_starts.add(instr.branch_target)
        
        # Create blocks
        sorted_starts = sorted(block_starts)
        block_id = 0
        
        for i, start in enumerate(sorted_starts):
            # Find end address
            if i + 1 < len(sorted_starts):
                end = sorted_starts[i + 1] - 4
            else:
                end = instructions[-1].address
            
            # Collect instructions in this block
            block_instrs = [
                instr for instr in instructions 
                if start <= instr.address <= end
            ]
            
            # Determine if this block ends with a branch
            is_branch = False
            if block_instrs:
                last_instr = block_instrs[-1]
                is_branch = last_instr.is_branch
            
            # Create block
            block = BasicBlock(
                id=block_id,
                start_addr=start,
                end_addr=end,
                instructions=block_instrs,
                is_branch=is_branch
            )
            
            self.blocks[block_id] = block
            
            # Map all addresses in this block
            for addr in range(start, end + 4, 4):
                self.addr_to_block[addr] = block_id
            
            if block_id == 0:
                self.entry_block = 0
            
            block_id += 1
    
    def _build_edges(self):
        """Build edges between basic blocks"""
        for block_id, block in self.blocks.items():
            if not block.instructions:
                continue
            
            last_instr = block.instructions[-1]
            
            # Handle different control flow cases
            if last_instr.opcode in {'RET', 'EXIT'}:
                # No successors
                pass
            
            elif last_instr.is_branch:
                # Branch instruction
                if last_instr.branch_target is not None:
                    # Add edge to branch target
                    target_block = self.addr_to_block.get(last_instr.branch_target)
                    if target_block is not None:
                        block.add_successor(target_block)
                        self.blocks[target_block].add_predecessor(block_id)
                
                # Conditional branch: also add fall-through edge
                if last_instr.opcode.startswith('BRA') or last_instr.opcode.startswith('@'):
                    # Find next sequential block
                    next_addr = block.end_addr + 4
                    next_block = self.addr_to_block.get(next_addr)
                    if next_block is not None:
                        block.add_successor(next_block)
                        self.blocks[next_block].add_predecessor(block_id)
            
            else:
                # Fall-through to next block
                next_addr = block.end_addr + 4
                next_block = self.addr_to_block.get(next_addr)
                if next_block is not None:
                    block.add_successor(next_block)
                    self.blocks[next_block].add_predecessor(block_id)
    
    def _identify_special_blocks(self):
        """Identify loop headers and reconvergence points"""
        # Identify loop headers (blocks with back edges)
        for block_id, block in self.blocks.items():
            for pred_id in block.predecessors:
                if pred_id >= block_id:  # Back edge
                    block.is_loop_header = True
        
        # Identify reconvergence points (post-dominators of branches)
        for block_id, block in self.blocks.items():
            if block.is_branch and len(block.successors) > 1:
                # Find immediate post-dominator
                reconverge = self._find_reconvergence_point(block_id)
                if reconverge is not None:
                    self.blocks[reconverge].is_reconverge = True
    
    def _find_reconvergence_point(self, branch_block_id: int) -> Optional[int]:
        """Find the reconvergence point for a branch"""
        branch_block = self.blocks[branch_block_id]
        successors = list(branch_block.successors)
        
        if len(successors) < 2:
            return None
        
        # Simple heuristic: find first common successor
        # In a full implementation, would use post-dominator analysis
        visited_from_first = self._get_reachable(successors[0])
        visited_from_second = self._get_reachable(successors[1])
        
        # Find first common block
        common = visited_from_first & visited_from_second
        if common:
            return min(common)  # Return earliest common block
        
        return None
    
    def _get_reachable(self, start_block_id: int) -> Set[int]:
        """Get all blocks reachable from start block"""
        visited = set()
        stack = [start_block_id]
        
        while stack:
            block_id = stack.pop()
            if block_id in visited:
                continue
            
            visited.add(block_id)
            
            if block_id in self.blocks:
                for succ in self.blocks[block_id].successors:
                    if succ not in visited:
                        stack.append(succ)
        
        return visited
    
    def print_cfg(self):
        """Print the CFG"""
        print("\nControl Flow Graph:")
        print("=" * 70)
        
        for block_id in sorted(self.blocks.keys()):
            block = self.blocks[block_id]
            
            flags = []
            if block_id == self.entry_block:
                flags.append("ENTRY")
            if block.is_branch:
                flags.append("BRANCH")
            if block.is_loop_header:
                flags.append("LOOP")
            if block.is_reconverge:
                flags.append("RECONVERGE")
            
            flag_str = f" [{', '.join(flags)}]" if flags else ""
            
            print(f"\n{block}{flag_str}")
            print(f"  Address range: 0x{block.start_addr:08x} - 0x{block.end_addr:08x}")
            print(f"  Instructions: {len(block.instructions)}")
            
            if block.successors:
                succ_str = ", ".join(f"BB{s}" for s in sorted(block.successors))
                print(f"  Successors: {succ_str}")
            
            if block.predecessors:
                pred_str = ", ".join(f"BB{p}" for p in sorted(block.predecessors))
                print(f"  Predecessors: {pred_str}")
        
        print("=" * 70)

