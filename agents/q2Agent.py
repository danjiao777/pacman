import logging
import random

import util
from game import Actions, Agent, Directions
from logs.search_logger import log_function
from pacman import GameState
from util import manhattanDistance


def scoreEvaluationFunction(currentGameState):
    # Terminal state evaluation: return absolute infinity to immediately lock/prune branches
    if currentGameState.isWin():
        return float('inf')
    if currentGameState.isLose():
        return float('-inf')

    pacman_pos = currentGameState.getPacmanPosition()
    food_list = currentGameState.getFood().asList()
    ghost_states = currentGameState.getGhostStates()
    capsules = currentGameState.getCapsules()

    # Base score derived from the game environment (+10 per food, -1 per step)
    score = currentGameState.getScore()

    # ==========================================
    # 1. Board-clearing macro-strategy: heavily penalize remaining food dots
    # ==========================================
    score -= len(food_list) * 20.0

    # ==========================================
    # 2. Nearest food attraction: inversely proportional to the closest distance
    # ==========================================
    if food_list:
        closest_food_dist = min([util.manhattanDistance(pacman_pos, food) for food in food_list])
        score += 10.0 / (closest_food_dist + 0.1)
        
    # ==========================================
    # 3. Capsule penalty: heavily penalize remaining power capsules
    # ==========================================
    score -= len(capsules) * 50.0

    # ==========================================
    # 4. O(1) Ghost threat mathematical evaluation
    # ==========================================
    for ghost in ghost_states:
        ghost_pos = ghost.getPosition()
        dist = util.manhattanDistance(pacman_pos, ghost_pos)
        
        if dist > 0:
            if ghost.scaredTimer > 0:
                # Scared ghosts: provide a strong positive weight inversely proportional to distance
                score += 200.0 / dist
            else:
                # Active ghosts: apply a severe penalty exclusively when within a 2-step radius
                # This balances survival margins without causing overly conservative behavior
                if dist <= 2:
                    score -= 500.0 / dist

    return score


class Q2_Agent(Agent):

    def __init__(self, evalFn='scoreEvaluationFunction', depth='3'):
        self.index = 0  # Pacman is always agent index 0
        self.evaluationFunction = util.lookup(evalFn, globals())
        self.depth = int(depth)

        # Short-term memory queue to track recent physical positions for the tabu penalty
        self.position_history = []

    @log_function
    def getAction(self, gameState: GameState):
        """
            Returns the minimax action from the current gameState using self.depth
            and self.evaluationFunction.
        """
        logger = logging.getLogger('root')
        logger.info('MinimaxAgent')

        # Recursive alpha-beta minimax search function
        def alpha_beta(state, depth, agentIndex, alpha, beta):
            # 1. Base Case: Terminal states or maximum depth reached
            if state.isWin() or state.isLose() or depth == 0:
                return self.evaluationFunction(state)

            # 2. Maximiser layer: Pac-Man (agentIndex = 0)
            if agentIndex == 0:
                v = float('-inf')
                # Iterate through all legal actions for Pac-Man
                for action in state.getLegalActions(agentIndex):
                    # Generate successor state
                    successor = state.generateSuccessor(agentIndex, action)
                    
                    # Recursive call: pass to the first ghost (agentIndex = 1)
                    score = alpha_beta(successor, depth, 1, alpha, beta)
                    v = max(v, score)
                    
                    # Alpha-Beta Pruning: cut off if value exceeds beta
                    if v > beta:
                        return v
                    
                    # Update alpha bound
                    alpha = max(alpha, v)
                return v

            # 3. Minimiser layer: Ghosts (agentIndex > 0)
            else:
                v = float('inf')
                # Determine the next agent index and depth transition
                next_agent = (agentIndex + 1) % state.getNumAgents()
                next_depth = depth - int(next_agent == 0)

                # Optimization: Cascaded Threat Truncation
                pacman_pos = state.getPacmanPosition()
                ghost_pos = state.getGhostPosition(agentIndex)

                THREAT_LIMIT = 4

                # Treat distant ghosts as stationary to compress the search tree
                if util.manhattanDistance(pacman_pos, ghost_pos) > THREAT_LIMIT:
                    return alpha_beta(state, next_depth, next_agent, alpha, beta)
                
                if limited_maze_distance(state, ghost_pos, pacman_pos, THREAT_LIMIT) > THREAT_LIMIT:
                    return alpha_beta(state, next_depth, next_agent, alpha, beta)
                
                # Iterate through all legal actions for the current ghost
                for action in state.getLegalActions(agentIndex):
                    successor = state.generateSuccessor(agentIndex, action)
                    
                    # Recursive call: pass to the next agent
                    score = alpha_beta(successor, next_depth, next_agent, alpha, beta)
                    v = min(v, score)
                    
                    # Alpha-Beta Pruning: cut off if value falls below alpha
                    if v < alpha:
                        return v
                        
                    # Update beta bound
                    beta = min(beta, v)
                return v

        curr_pos = gameState.getPacmanPosition()
        self.position_history.append(curr_pos)
        
        # Maintain a rolling window of recent positions (e.g., last 5 steps) to prevent oscillation
        if len(self.position_history) > 5:
            self.position_history.pop(0)
        
        # ==========================================================
        # Root node decision layer: Action selection for Pac-Man
        # ==========================================================
        best_action = Directions.STOP
        max_score = float('-inf')
        alpha = float('-inf')
        beta = float('inf')

        # Evaluate all legal actions from the root state
        for action in gameState.getLegalActions(0):
            successor = gameState.generateSuccessor(0, action)
            
            # Trigger alpha-beta search for the successor state
            score = alpha_beta(successor, self.depth, 1, alpha, beta)

            # ==========================================================
            # Apply Root-level Tabu Penalty to break symmetrical deadlocks
            # ==========================================================
            next_pos = successor.getPacmanPosition()
            
            # Calculate frequency of the target position in recent history
            visit_count = self.position_history.count(next_pos)
            
            if visit_count > 0:
                # Apply an exponential penalty for repeated coordinates
                score -= (visit_count ** 2) * 30
            
            # Track the action with the highest penalized score
            if score > max_score:
                max_score = score
                best_action = action
                
            # Update alpha at the root level for subsequent branch pruning
            alpha = max(alpha, max_score)

        # Return the optimal action to the game environment
        return best_action


# HELPER FUNCTION
def limited_maze_distance(gameState, start_pos, goal_pos, limit):
    """
    Bounded BFS: searches for the target up to a strict depth limit.
    Bypasses generateSuccessor overhead by performing direct grid-based collision checks.
    """
    queue = util.Queue()
    # Queue stores tuples of (coordinate, distance)
    queue.push((start_pos, 0))
    visited = {start_pos}
    
    # Cast coordinates to integers to prevent floating-point mismatch
    goal_x, goal_y = int(goal_pos[0]), int(goal_pos[1])

    while not queue.isEmpty():
        current_pos, dist = queue.pop()
        
        # Return exact distance if target is found within limit
        if current_pos[0] == goal_x and current_pos[1] == goal_y:
            return dist
            
        # Truncate search branch if depth limit is reached
        if dist >= limit:
            continue
            
        # Expand to adjacent orthogonal coordinates
        x, y = current_pos
        for dx, dy in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
            next_x, next_y = int(x + dx), int(y + dy)
            
            # Push valid, unvisited coordinates to the queue
            if not gameState.hasWall(next_x, next_y) and (next_x, next_y) not in visited:
                visited.add((next_x, next_y))
                queue.push(((next_x, next_y), dist + 1))
                
    # Return infinity if the target is unreachable within the step limit
    return float('inf')