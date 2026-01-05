#include "simt_stack.h"
#include <iostream>
#include <iomanip>
#include <bitset>

namespace warptrace {

SIMTStack::SIMTStack(int warp_size) : warp_size_(warp_size) {
    // Initialize with full warp mask (all threads active)
    warp_state_.active_mask = (1ULL << warp_size) - 1;
}

void SIMTStack::initialize(int start_pc) {
    // Clear any existing state
    while (!stack_.empty()) {
        stack_.pop();
    }
    
    // Reset warp state
    warp_state_.current_pc = start_pc;
    warp_state_.active_mask = (1ULL << warp_size_) - 1;
    warp_state_.total_instructions = 0;
    warp_state_.divergent_branches = 0;
    warp_state_.reconvergences = 0;
    
    std::cout << "[SIMT] Initialized with PC=" << start_pc 
              << ", mask=0x" << std::hex << warp_state_.active_mask 
              << std::dec << "\n";
}

void SIMTStack::load_cfg(const std::map<int, CFGNode>& nodes) {
    cfg_ = nodes;
    std::cout << "[SIMT] Loaded CFG with " << cfg_.size() << " nodes\n";
}

void SIMTStack::handle_divergence(int taken_pc, int not_taken_pc, 
                                  int reconverge_pc, uint32_t taken_mask) {
    // Calculate the not-taken mask
    uint32_t not_taken_mask = warp_state_.active_mask & ~taken_mask;
    
    std::cout << "\n[DIVERGENCE] at PC=" << warp_state_.current_pc << "\n";
    std::cout << "  Current mask: 0x" << std::hex << warp_state_.active_mask << std::dec << "\n";
    std::cout << "  Taken mask:   0x" << std::hex << taken_mask << std::dec 
              << " -> PC=" << taken_pc << "\n";
    std::cout << "  Not-taken:    0x" << std::hex << not_taken_mask << std::dec 
              << " -> PC=" << not_taken_pc << "\n";
    std::cout << "  Reconverge at PC=" << reconverge_pc << "\n";
    
    // Increment divergence counter
    warp_state_.divergent_branches++;
    
    // Push reconvergence point onto stack
    // This is where threads will meet again after both paths complete
    stack_.push(StackEntry(reconverge_pc, warp_state_.active_mask));
    
    // Push not-taken path (executed second)
    if (not_taken_mask != 0) {
        stack_.push(StackEntry(not_taken_pc, not_taken_mask));
    }
    
    // Execute taken path first (by updating current state)
    if (taken_mask != 0) {
        warp_state_.current_pc = taken_pc;
        warp_state_.active_mask = taken_mask;
    } else {
        // If no threads took the branch, pop and continue with not-taken
        if (!stack_.empty()) {
            StackEntry top = stack_.top();
            stack_.pop();
            warp_state_.current_pc = top.pc;
            warp_state_.active_mask = top.active_mask;
        }
    }
    
    std::cout << "  Stack depth: " << stack_.size() << "\n";
}

bool SIMTStack::step() {
    // Check if we can continue execution
    if (warp_state_.active_mask == 0) {
        // No active threads, check if we can reconverge
        if (!stack_.empty()) {
            reconverge();
            return true;
        } else {
            return false; // Execution complete
        }
    }
    
    // Simulate instruction execution
    warp_state_.total_instructions++;
    
    // Check if current PC is a branch point in the CFG
    auto it = cfg_.find(warp_state_.current_pc);
    if (it != cfg_.end() && it->second.is_branch) {
        // This is a simplified simulation - in a real scenario,
        // we would evaluate the branch condition per thread
        // For now, we just move to the next instruction
        if (!it->second.successors.empty()) {
            warp_state_.current_pc = it->second.successors[0];
        } else {
            warp_state_.current_pc++;
        }
    } else {
        // Normal instruction, advance PC
        warp_state_.current_pc++;
    }
    
    return true;
}

int SIMTStack::execute(int max_steps) {
    int steps = 0;
    
    std::cout << "\n[EXECUTE] Starting execution\n";
    std::cout << "  Initial PC: " << warp_state_.current_pc << "\n";
    std::cout << "  Active mask: 0x" << std::hex << warp_state_.active_mask 
              << std::dec << "\n\n";
    
    while (step()) {
        steps++;
        
        if (max_steps > 0 && steps >= max_steps) {
            std::cout << "[EXECUTE] Reached max steps (" << max_steps << ")\n";
            break;
        }
        
        // Check for reconvergence condition
        // In a real implementation, this would be triggered by reaching
        // a reconvergence PC with no active threads
        if (warp_state_.active_mask == 0 && !stack_.empty()) {
            reconverge();
        }
    }
    
    std::cout << "\n[EXECUTE] Completed " << steps << " steps\n";
    return steps;
}

void SIMTStack::reconverge() {
    if (stack_.empty()) {
        std::cout << "[RECONVERGE] Stack empty, cannot reconverge\n";
        return;
    }
    
    StackEntry top = stack_.top();
    stack_.pop();
    
    std::cout << "\n[RECONVERGE] ";
    std::cout << "PC=" << warp_state_.current_pc << " -> " << top.pc;
    std::cout << ", mask=0x" << std::hex << warp_state_.active_mask 
              << " -> 0x" << top.active_mask << std::dec << "\n";
    
    warp_state_.current_pc = top.pc;
    warp_state_.active_mask = top.active_mask;
    warp_state_.reconvergences++;
    
    std::cout << "  Active threads: " << get_active_threads() << "\n";
    std::cout << "  Stack depth: " << stack_.size() << "\n";
}

int SIMTStack::get_active_threads() const {
    int count = 0;
    uint32_t mask = warp_state_.active_mask;
    while (mask) {
        count += mask & 1;
        mask >>= 1;
    }
    return count;
}

void SIMTStack::print_stack() const {
    std::cout << "\n=== SIMT Stack State ===\n";
    std::cout << "Current PC: " << warp_state_.current_pc << "\n";
    std::cout << "Active mask: 0x" << std::hex << warp_state_.active_mask 
              << std::dec << " (" << get_active_threads() << " threads)\n";
    std::cout << "Stack depth: " << stack_.size() << "\n";
    
    if (!stack_.empty()) {
        std::cout << "\nStack contents (top to bottom):\n";
        std::stack<StackEntry> temp = stack_;
        int level = 0;
        while (!temp.empty()) {
            StackEntry entry = temp.top();
            temp.pop();
            std::cout << "  [" << level++ << "] PC=" << entry.pc 
                     << ", mask=0x" << std::hex << entry.active_mask 
                     << std::dec << "\n";
        }
    }
    std::cout << "========================\n\n";
}

void SIMTStack::print_stats() const {
    std::cout << "\n=== Execution Statistics ===\n";
    std::cout << "Total instructions executed: " << warp_state_.total_instructions << "\n";
    std::cout << "Divergent branches: " << warp_state_.divergent_branches << "\n";
    std::cout << "Reconvergences: " << warp_state_.reconvergences << "\n";
    std::cout << "Final PC: " << warp_state_.current_pc << "\n";
    std::cout << "Final active threads: " << get_active_threads() << "\n";
    
    if (warp_state_.divergent_branches > 0) {
        std::cout << "Reconvergence rate: " 
                  << (100.0 * warp_state_.reconvergences / warp_state_.divergent_branches)
                  << "%\n";
    }
    std::cout << "============================\n";
}

void SIMTStack::reset() {
    while (!stack_.empty()) {
        stack_.pop();
    }
    warp_state_ = WarpState();
}

} // namespace warptrace

