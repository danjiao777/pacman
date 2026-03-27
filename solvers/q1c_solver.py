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

    genData = initial_GAs(problem)
    terminate = False
    while not terminate:
        terminate, result = GAs_loopbody(problem, genData)

    return result

    # start_state (pacman_loc, food_tuple)
    #pos_matrix {(pos1, pos2): (dist, path)}

    # gens_library = initial_gens(start_state)  #



class Genetic:

    def __init__(self):
        self.gens_library = []
        self.dist_cache = {}


def initial_GAs(problem):
    GAs = Genetic()
    GEN_NUM = 50

    start_state = problem.getStartState()
    pacman_loc, food_tuple = start_state[0], start_state[1]

    for _ in range(GEN_NUM):
        gene = assemble_gen(pacman_loc, food_tuple, problem, GAs.dist_cache)
        GAs.gens_library.append(gene)
    
    return GAs

def assemble_gen(start_loc, food_tuple, problem, dist_cache):
    gene = []
    current_loc = start_loc
    unvisited = set(food_tuple)
    while unvisited:

        successors = problem.getSuccessors(current_loc)
        adjacent_foods = [(next_pos, action) for next_pos, action, _ in successors if next_pos in unvisited]
        # 1. look around
        if adjacent_foods:
            # Food is nearby, randomly choose one
            chosen_pos, chosen_action = problem.randomeChoose(adjacent_foods)
            dist = 1
            path_segment = [chosen_action] 

        else:

            # no food around
            # No food nearby, start radar to find the nearest ones
            chosen_pos, dist, path_segment = find_nearest_food(current_loc, unvisited, problem)  

            # Key point: No matter how it's found, store the distance and path into the global dictionary!
            # Also store the reverse distance just in case!
        if (current_loc, chosen_pos) not in dist_cache:
            dist_cache[(current_loc, chosen_pos)] = (dist, path_segment)

            # Tip: If there is a need to go back from chosen_pos to current_loc later, you can conveniently store a reverse path here.
        
        gene.append(chosen_pos)
        unvisited.remove(chosen_pos)
        current_loc = chosen_pos
            
    return tuple(gene) # Return a clean tuple as a gene

        
        
def find_nearest_food(start_loc, unvisited, problem):
    """
    Low-level detection radar: Use BFS to find the nearest food like a water ripple.
    If there are multiple equally close foods, collect them and choose one randomly.
    """

    queue = util.Queue()
    queue.push((start_loc, []))
    visited = {start_loc}
    
    closest_targets = []
    min_dist = float('inf')

    while not queue.isEmpty():
        current_pos, path = queue.pop()
        
        # If the current number of steps exceeds the shortest distance we found, it means this layer is done searching, stop here!
        if len(path) > min_dist:
            break
            
        if current_pos in unvisited:
            min_dist = len(path)
            closest_targets.append((current_pos, len(path), path))
            
        for next_pos, action, _ in problem.getSuccessors(current_pos):
            if next_pos not in visited:
                visited.add(next_pos)
                queue.push((next_pos, path + [action]))
                
    #If there are multiple equally close foods, choose one randomly
    return problem.randomeChoose(closest_targets)




def GAs_loopbody(problem, genData: Genetic):


    test_gene = problem.randomeChoose(genData.gens_library)

    start_state = problem.getStartState()
    current_pos = start_state[0]
    
    full_actions = [] 
    total_cost = 0    
    
    for next_dot in test_gene:

        dist, path_segment = genData.dist_cache[(current_pos, next_dot)]
        

        full_actions.extend(path_segment)
        total_cost += dist

        current_pos = next_dot
        
    print(f"total_cost: {total_cost}")
    
    return True, full_actions





