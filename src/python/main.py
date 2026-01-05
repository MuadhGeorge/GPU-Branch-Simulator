#!/usr/bin/env python3
"""
WarpTrace - GPU Branch Divergence Simulator
Main entry point for SASS analysis and CFG generation
"""

import sys
import argparse
from pathlib import Path

from sass_parser import SASSParser
from cfg_builder import CFGBuilder
from cfg_exporter import CFGExporter


def analyze_sass_file(sass_file: str, output_json: str = None, output_dot: str = None, verbose: bool = False):
    """
    Analyze a SASS file and generate CFG
    
    Args:
        sass_file: Path to SASS assembly file
        output_json: Path to output JSON file (for C++ simulator)
        output_dot: Path to output DOT file (for visualization)
        verbose: Print detailed information
    """
    print(f"WarpTrace: Analyzing {sass_file}")
    print("=" * 70)
    
    # Parse SASS
    parser = SASSParser()
    try:
        instructions = parser.parse_file(sass_file)
        print(f"✓ Parsed {len(instructions)} instructions")
        
        if verbose:
            parser.print_instructions()
    
    except Exception as e:
        print(f"Error parsing SASS file: {e}")
        return False
    
    if not instructions:
        print("No instructions found")
        return False
    
    # Build CFG
    print("\nBuilding Control Flow Graph...")
    cfg_builder = CFGBuilder()
    blocks = cfg_builder.build(instructions)
    
    print(f"✓ Created {len(blocks)} basic blocks")
    
    # Count branch and reconvergence points
    branch_count = sum(1 for b in blocks.values() if b.is_branch)
    reconverge_count = sum(1 for b in blocks.values() if b.is_reconverge)
    
    print(f"  - Branch points: {branch_count}")
    print(f"  - Reconvergence points: {reconverge_count}")
    
    if verbose:
        cfg_builder.print_cfg()
    
    # Export to JSON for C++ simulator
    if output_json:
        CFGExporter.export_to_json(blocks, output_json)
        print(f"✓ Exported CFG to {output_json}")
    
    # Export to DOT for visualization
    if output_dot:
        CFGExporter.export_to_dot(blocks, output_dot)
        print(f"✓ Exported DOT graph to {output_dot}")
    
    print("\n" + "=" * 70)
    print("Analysis complete!")
    print(f"\nTo simulate with C++ engine:")
    print(f"  ./build/warptrace {output_json}")
    
    return True


def create_sample_sass(output_file: str):
    """Create a sample SASS file for demonstration"""
    sample_sass = """// Sample SASS code with branch divergence
// Simulates: if (threadIdx.x < 16) { ... } else { ... }

        MOV R0, threadIdx.x
        ISETP.LT.AND P0, PT, R0, 16, PT
        @P0 BRA taken_branch
        
else_block:
        // Threads with threadIdx >= 16
        IADD R1, R0, 100
        MOV R2, 0xDEAD
        BRA reconverge_point
        
taken_branch:
        // Threads with threadIdx < 16
        IMUL R1, R0, 2
        MOV R2, 0xBEEF
        
reconverge_point:
        // All threads reconverge here
        IADD R3, R1, R2
        ST [R4], R3
        EXIT
"""
    
    with open(output_file, 'w') as f:
        f.write(sample_sass)
    
    print(f"Created sample SASS file: {output_file}")


def main():
    parser = argparse.ArgumentParser(
        description="WarpTrace: GPU Branch Divergence Simulator",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Analyze a SASS file
  python main.py analyze kernel.sass
  
  # Generate JSON for C++ simulator
  python main.py analyze kernel.sass -o cfg.json
  
  # Generate visualization
  python main.py analyze kernel.sass --dot cfg.dot
  
  # Create sample SASS file
  python main.py sample
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Command to execute')
    
    # Analyze command
    analyze_parser = subparsers.add_parser('analyze', help='Analyze SASS file')
    analyze_parser.add_argument('sass_file', help='Input SASS file')
    analyze_parser.add_argument('-o', '--output', dest='output_json', 
                               help='Output JSON file for C++ simulator')
    analyze_parser.add_argument('--dot', dest='output_dot',
                               help='Output DOT file for visualization')
    analyze_parser.add_argument('-v', '--verbose', action='store_true',
                               help='Verbose output')
    
    # Sample command
    sample_parser = subparsers.add_parser('sample', help='Create sample SASS file')
    sample_parser.add_argument('-o', '--output', default='sample.sass',
                              help='Output file name (default: sample.sass)')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return 1
    
    if args.command == 'analyze':
        # Default output names
        if not args.output_json:
            args.output_json = Path(args.sass_file).stem + '.json'
        
        success = analyze_sass_file(
            args.sass_file,
            args.output_json,
            args.output_dot,
            args.verbose
        )
        return 0 if success else 1
    
    elif args.command == 'sample':
        create_sample_sass(args.output)
        return 0
    
    return 0


if __name__ == '__main__':
    sys.exit(main())

