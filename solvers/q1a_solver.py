#---------------------#
# DO NOT MODIFY BEGIN #
#---------------------#

import logging

import util
from problems.q1a_problem import q1a_problem

def q1a_solver(problem: q1a_problem):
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
        # init close, init open

        self.opened_list = util.PriorityQueue()
        self.closed_list = set()
        self.goal_state = None

def astar_initialise(problem: q1a_problem):
    # YOUR CODE HERE

    # node -> ((5,5), [])
    start_state = problem.getStartState()
    start_node = (start_state, [])
    astarData = AStarData()

    astarData.goal_state = problem.startingGameState.getFood().asList()[0]

    hn, gn = astar_heuristic(start_state, astarData.goal_state), len(start_node[1])
    fn = hn + gn
    astarData.opened_list.update(start_node, fn)

    return astarData

def astar_loop_body(problem: q1a_problem, astarData: AStarData):
    # YOUR CODE HERE
    if astarData.opened_list.isEmpty():
        return True, None

    parent_node = astarData.opened_list.pop()
    current_state = parent_node[0]
    if current_state in astarData.closed_list:
        return False, None

    if problem.isGoalState(current_state):
        return True, parent_node[1]

    astarData.closed_list.add(current_state)

    successors = problem.getSuccessors(current_state) #(new_loc, action, 1)

    for successor in successors:
        child_node = (successor[0], parent_node[1] + [successor[1]])
        if child_node[0] in astarData.closed_list:
            continue

        hn, gn = astar_heuristic(successor[0], astarData.goal_state), len(child_node[1])
        fn = hn + gn
        astarData.opened_list.update(child_node, fn)

    return False, None

def astar_heuristic(current, goal):

    # YOUR CODE HERE

    return util.manhattanDistance(current, goal)
