#---------------------#
# DO NOT MODIFY BEGIN #
#---------------------#

import logging

import util
from problems.q1c_problem import q1c_problem

#-------------------#
# DO NOT MODIFY END #
#-------------------#

def q1c_solver(problem: q1c_problem):
    # Instantiate the solver and return the optimized action sequence
    return RadarAnnealingSolver(problem).best_path

class RadarAnnealingSolver:
    def __init__(self, problem):
        self.p = problem
        self.start_loc = problem.getStartState()[0]
        self.food_tuple = tuple(problem.getStartState()[1])
        
        self.dist_cache = {}  # Cache for computed paths to avoid redundant BFS
        self.t0 = util.time.time()
        
        self.best_path = []
        self.best_score = -float('inf')

        # Phase 1: Initialize a greedy macro-sequence of reachable food dots
        init_seq = self.assemble_initial_sequence()
        
        # Phase 2: Optimize the sequence using Simulated Annealing
        self.simulated_annealing_loop(init_seq)

    # ==========================================
    # Phase 1: Sequence Initialization (Greedy BFS)
    # ==========================================
    def assemble_initial_sequence(self):
        """Generate an initial sequence of food targets using a greedy approach."""
        seq = []
        curr = self.start_loc
        unvisited = set(self.food_tuple)

        while unvisited:
            # Check for immediately adjacent food dots
            successors = self.p.getSuccessors((curr, ()))
            adjacent_foods = [(nxt[0], act) for nxt, act, _ in successors if nxt[0] in unvisited]
            
            if adjacent_foods:
                chosen_pos, chosen_action = util.random.choice(adjacent_foods)
                path_segment = [chosen_action]
            else:
                # Perform BFS to locate the nearest unvisited food targets
                chosen_pos, path_segment = self.find_nearest_food(curr, unvisited)
                
            # Terminate initialization if no reachable food remains (blocked by walls)
            if chosen_pos is None:
                break
                
            # Store the computed path segment in cache
            self.dist_cache[(curr, chosen_pos)] = path_segment
            
            seq.append(chosen_pos)
            unvisited.remove(chosen_pos)
            curr = chosen_pos
            
        return seq

    def find_nearest_food(self, start_loc, unvisited):
        """Level-truncated BFS to find the nearest reachable targets."""
        queue = util.Queue()
        queue.push((start_loc, []))
        visited = {start_loc}
        
        closest_targets = []
        min_dist = float('inf')

        while not queue.isEmpty():
            curr_pos, path = queue.pop()
            
            # Truncate search if current depth exceeds the minimum distance found
            if len(path) > min_dist:
                break
                
            if curr_pos in unvisited:
                min_dist = len(path)
                closest_targets.append((curr_pos, path))
                
            # Expand search based on physical maze connectivity
            for nxt_state, act, _ in self.p.getSuccessors((curr_pos, ())):
                nxt_pos = nxt_state[0]
                if nxt_pos not in visited:
                    visited.add(nxt_pos)
                    queue.push((nxt_pos, path + [act]))
                    
        # Return None if targets are physically unreachable
        if not closest_targets:
            return None, []
            
        # Randomly select one if multiple targets are at the same minimum distance
        return util.random.choice(closest_targets)

    # ==========================================
    # Path Caching (Lazy Evaluation)
    # ==========================================
    def get_path_from_cache(self, pos1, pos2):
        """Retrieve path from cache, or compute via BFS if not present."""
        if (pos1, pos2) in self.dist_cache:
            return self.dist_cache[(pos1, pos2)]
            
        queue = util.Queue()
        queue.push((pos1, []))
        visited = {pos1}

        while not queue.isEmpty():
            curr, path = queue.pop()
            if curr == pos2:
                self.dist_cache[(pos1, pos2)] = path
                return path

            for nxt_state, act, _ in self.p.getSuccessors((curr, ())):
                nxt_pos = nxt_state[0]
                if nxt_pos not in visited:
                    visited.add(nxt_pos)
                    queue.push((nxt_pos, path + [act]))
        return []

    # ==========================================
    # Phase 2: Sequence Evaluation and Simulated Annealing
    # ==========================================
    def evaluate_seq(self, seq):
        """
        Evaluate a given target sequence and apply High-water Mark truncation.
        Simulates traversal and truncates trailing segments if the net score drops continuously.
        """
        max_score = -float('inf')
        best_subpath = []
        
        curr_loc = self.start_loc
        curr_score = 0
        curr_path = []

        for i, dot in enumerate(seq):
            route = self.get_path_from_cache(curr_loc, dot)
            cost = len(route)
            
            # Reward/Cost definition: +10 per food dot, -1 per step
            curr_score += 10 - cost
            curr_path.extend(route)
            curr_loc = dot
            
            # Apply a +500 point bonus if the sequence clears all remaining food
            bonus = 500 if i == len(seq) - 1 else 0
            
            # Track and retain the sub-path that yields the peak cumulative score
            if curr_score + bonus > max_score:
                max_score = curr_score + bonus
                best_subpath = list(curr_path)
                
        return max_score, best_subpath

    def simulated_annealing_loop(self, init_seq):
        """Execute Simulated Annealing with 2-opt mutations and reheating."""
        seq = init_seq
        curr_score, curr_path = self.evaluate_seq(seq)
        
        self.best_score = curr_score
        self.best_path = curr_path

        T = 100.0
        
        # Enforce a 9.5-second hard limit to prevent server timeouts
        while util.time.time() - self.t0 < 9.5:
            if len(seq) < 2: break
            
            # Select two distinct indices for 2-opt mutation
            i = util.random.randint(0, len(seq) - 1)
            j = util.random.randint(0, len(seq) - 1)
            if i == j: continue
            if i > j: i, j = j, i

            # Apply 2-opt mutation: reverse the segment between indices i and j
            new_seq = seq[:i] + seq[i:j+1][::-1] + seq[j+1:]
            
            new_score, new_path = self.evaluate_seq(new_seq)
            delta = new_score - curr_score

            # Metropolis acceptance criterion to escape local optima
            if delta >= 0 or util.flipCoin(2.718281828 ** (delta / max(T, 0.001))):
                seq = new_seq
                curr_score = new_score
                
                # Update the global best score and path
                if new_score > self.best_score:
                    self.best_score = new_score
                    self.best_path = new_path
            
            # Apply cooling schedule
            T *= 0.999
            
            # Reheating mechanism: reset temperature if frozen before the time limit
            if T < 0.001:
                T = 100.0