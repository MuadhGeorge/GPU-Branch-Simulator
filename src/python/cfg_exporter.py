"""
CFG Exporter
Exports Control Flow Graph to JSON format for C++ simulator
"""

import json
from typing import Dict
from .cfg_builder import BasicBlock


class CFGExporter:
    """
    Exports CFG to JSON format compatible with C++ simulator
    """
    
    @staticmethod
    def export_to_json(blocks: Dict[int, BasicBlock], output_file: str):
        """Export CFG to JSON file"""
        cfg_data = CFGExporter.to_dict(blocks)
        
        with open(output_file, 'w') as f:
            json.dump(cfg_data, f, indent=2)
        
        print(f"[Export] CFG saved to {output_file}")
    
    @staticmethod
    def to_dict(blocks: Dict[int, BasicBlock]) -> dict:
        """Convert CFG to dictionary format"""
        nodes = []
        
        for block_id in sorted(blocks.keys()):
            block = blocks[block_id]
            
            node = {
                "id": block.id,
                "start_addr": f"0x{block.start_addr:08x}",
                "end_addr": f"0x{block.end_addr:08x}",
                "label": f"BB{block.id}",
                "is_branch": block.is_branch,
                "is_loop_header": block.is_loop_header,
                "is_reconverge": block.is_reconverge,
                "successors": sorted(list(block.successors)),
                "predecessors": sorted(list(block.predecessors)),
                "instruction_count": len(block.instructions)
            }
            
            # Add instruction details
            if block.instructions:
                node["instructions"] = [
                    {
                        "address": f"0x{instr.address:08x}",
                        "opcode": instr.opcode,
                        "operands": instr.operands,
                        "is_branch": instr.is_branch,
                        "branch_target": f"0x{instr.branch_target:08x}" if instr.branch_target else None
                    }
                    for instr in block.instructions
                ]
            
            nodes.append(node)
        
        return {
            "version": "1.0",
            "format": "warptrace-cfg",
            "nodes": nodes,
            "entry_block": 0,
            "block_count": len(blocks)
        }
    
    @staticmethod
    def export_to_dot(blocks: Dict[int, BasicBlock], output_file: str):
        """Export CFG to Graphviz DOT format for visualization"""
        with open(output_file, 'w') as f:
            f.write("digraph CFG {\n")
            f.write("  rankdir=TB;\n")
            f.write("  node [shape=box, style=rounded];\n\n")
            
            # Write nodes
            for block_id in sorted(blocks.keys()):
                block = blocks[block_id]
                
                # Create label
                label = f"BB{block.id}\\n"
                label += f"0x{block.start_addr:08x}-0x{block.end_addr:08x}\\n"
                label += f"{len(block.instructions)} instrs"
                
                # Style based on block type
                style = "filled"
                color = "lightgray"
                
                if block.id == 0:
                    color = "lightgreen"
                elif block.is_branch:
                    color = "lightblue"
                elif block.is_reconverge:
                    color = "lightyellow"
                elif block.is_loop_header:
                    color = "lightcoral"
                
                f.write(f'  BB{block.id} [label="{label}", fillcolor={color}];\n')
            
            f.write("\n")
            
            # Write edges
            for block_id in sorted(blocks.keys()):
                block = blocks[block_id]
                for succ in sorted(block.successors):
                    f.write(f"  BB{block_id} -> BB{succ};\n")
            
            f.write("}\n")
        
        print(f"[Export] DOT graph saved to {output_file}")

