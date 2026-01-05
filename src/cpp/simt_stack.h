#ifndef SIMT_STACK_H
#define SIMT_STACK_H

#include <cstdint>
#include <vector>
#include <stack>
#include <string>
#include <map>

namespace warptrace {

/**
 * Represents a single entry on the SIMT stack.
 * Contains the program counter and the active thread mask for reconvergence.
 */
struct StackEntry {
    int pc;                  // Program counter (reconvergence point)
    uint32_t active_mask;    // Active thread mask (32-bit for warp size 32)
    
    StackEntry(int p, uint32_t mask) : pc(p), active_mask(mask) {}
};

/**
 * Control Flow Graph node representing a basic block
 */
struct CFGNode {
    int id;
    std::string label;
    std::vector<int> successors;
    bool is_branch;
    bool is_reconverge;
    
    CFGNode() : id(-1), is_branch(false), is_reconverge(false) {}
};

/**
 * Warp execution state and statistics
 */
struct WarpState {
    int current_pc;
    uint32_t active_mask;
    int total_instructions;
    int divergent_branches;
    int reconvergences;
    
    WarpState() : current_pc(0), active_mask(0xFFFFFFFF), 
                  total_instructions(0), divergent_branches(0), 
                  reconvergences(0) {}
};

/**
 * Hardware-accurate SIMT (Single Instruction Multiple Thread) stack
 * Implements immediate post-dominator reconvergence algorithm
 */
class SIMTStack {
private:
    std::stack<StackEntry> stack_;
    WarpState warp_state_;
    std::map<int, CFGNode> cfg_;
    int warp_size_;
    
public:
    /**
     * Constructor
     * @param warp_size Number of threads in a warp (default 32)
     */
    explicit SIMTStack(int warp_size = 32);
    
    /**
     * Initialize the stack with starting PC and full active mask
     * @param start_pc Initial program counter
     */
    void initialize(int start_pc);
    
    /**
     * Load Control Flow Graph from parsed data
     * @param nodes Map of node ID to CFG node
     */
    void load_cfg(const std::map<int, CFGNode>& nodes);
    
    /**
     * Handle a branch divergence event
     * Splits the warp based on branch condition and pushes reconvergence info
     * 
     * @param taken_pc PC for threads taking the branch
     * @param not_taken_pc PC for threads not taking the branch
     * @param reconverge_pc PC where threads reconverge
     * @param taken_mask Mask of threads taking the branch
     */
    void handle_divergence(int taken_pc, int not_taken_pc, 
                          int reconverge_pc, uint32_t taken_mask);
    
    /**
     * Execute a single instruction step
     * @return true if execution can continue, false if stack is empty
     */
    bool step();
    
    /**
     * Execute until completion or max steps
     * @param max_steps Maximum number of instructions to execute (0 = unlimited)
     * @return Number of instructions executed
     */
    int execute(int max_steps = 0);
    
    /**
     * Pop the top of stack and reconverge threads
     */
    void reconverge();
    
    /**
     * Get current warp state
     */
    const WarpState& get_state() const { return warp_state_; }
    
    /**
     * Get stack depth
     */
    size_t stack_depth() const { return stack_.size(); }
    
    /**
     * Check if stack is empty
     */
    bool is_empty() const { return stack_.empty(); }
    
    /**
     * Get current active thread count
     */
    int get_active_threads() const;
    
    /**
     * Print current stack state (for debugging)
     */
    void print_stack() const;
    
    /**
     * Print execution statistics
     */
    void print_stats() const;
    
    /**
     * Reset the stack to initial state
     */
    void reset();
};

} // namespace warptrace

#endif // SIMT_STACK_H

