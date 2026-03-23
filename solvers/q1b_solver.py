#---------------------#
# DO NOT MODIFY BEGIN #
#---------------------#

import logging

import util
from problems.q1b_problem import q1b_problem

def q1b_solver(problem: q1b_problem):
    astarData = astar_initialise(problem)
    num_expansions = 0
    terminate = False
    while not terminate:
        num_expansions += 1
        terminate, result = astar_loop_body(problem, astarData)
    print(f'Number of node expansions: {num_expansions}')
    return result

#-------------------#
# DO NOT MODIFY END #
#-------------------#

class AStarData:
    # YOUR CODE HERE
    def __init__(self):
        self.opened_list = util.PriorityQueue()
        self.goals_state = None
        self.closed_list = {}  #{state: (parent_state, action, cost)}


def astar_initialise(problem: q1b_problem):
    # YOUR CODE HERE
    start_state = problem.getStartState()
    astarData = AStarData()

    # Retrieve all available food dots as targets
    astarData.goals_state = problem.startingGameState.getFood().asList()

    # Calculate initial heuristic (h) and actual cost (g)
    hn, gn = astar_heuristic(start_state, astarData.goals_state), 0
    fn = hn + gn

    # Push the start state into the priority queue
    astarData.opened_list.push(start_state, fn)

    # Initialize the start state in the tracking dictionary
    # (No parent, no action, cost is 0)
    astarData.closed_list[start_state] = (None, None, 0)

    return astarData

def astar_loop_body(problem: q1b_problem, astarData: AStarData):
    # YOUR CODE HERE

    # Frontier is empty, no path exists
    if astarData.opened_list.isEmpty():
        return True, None

    # Pop the state with the lowest f(n) value
    current_state = astarData.opened_list.pop()

    # Retrieve the exact g(n) cost from the dictionary (index 2 is cost)
    current_cost = astarData.closed_list[current_state][2]

    # === Goal Check & Path Reconstruction ===
    if problem.isGoalState(current_state):
        final_path = []

        # Backtrack using the parent pointers until reaching the start state (parent is None)
        while astarData.closed_list[current_state][0] is not None:
            parent_state, action, _ = astarData.closed_list[current_state]
            final_path.append(action)
            current_state = parent_state

        # Reverse the path
        final_path.reverse()
        return True, final_path

    # === Expand Node ===
    successors = problem.getSuccessors(current_state)

    for next_state, action, step_cost in successors:
        # Check historical records for eager duplicate detection
        historical_record = astarData.closed_list.get(next_state)
        new_cost = step_cost + current_cost

        # If it's a completely new node, a strictly cheaper path to a visited node
        if historical_record is None or new_cost < historical_record[2]:
            # 1. Register or update the optimal path details in the dictionary
            astarData.closed_list[next_state] = (current_state, action, new_cost)

            # 2. Calculate the heuristic and the new f(n) score
            hn = astar_heuristic(next_state, astarData.goals_state)
            fn = new_cost + hn

            # 3. Use 'update' instead of 'push' to keep the queue lean
            # It updates the priority if the state exists, or inserts it if it doesn't
            astarData.opened_list.update(next_state, fn)

    return False, None


def astar_heuristic(current, goals):
    # YOUR CODE HERE
    if not goals:
        return 0
    return min([util.manhattanDistance(current, goal) for goal in goals])
