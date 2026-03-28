import logging
import random

import util
from game import Actions, Agent, Directions
from logs.search_logger import log_function
from pacman import GameState
from util import manhattanDistance


def scoreEvaluationFunction(currentGameState):
    """
      This default evaluation function just returns the score of the state.
      The score is the same one displayed in the Pacman GUI.

      This evaluation function is meant for use with adversarial search agents
      (not reflex agents).
    """
    return currentGameState.getScore()

class Q2_Agent(Agent):

    def __init__(self, evalFn = 'scoreEvaluationFunction', depth = '3'):
        self.index = 0 # Pacman is always agent index 0
        self.evaluationFunction = util.lookup(evalFn, globals())
        self.depth = int(depth)

    @log_function
    def getAction(self, gameState: GameState):
        """
            Returns the minimax action from the current gameState using self.depth
            and self.evaluationFunction.

            Here are some method calls that might be useful when implementing minimax.

            gameState.getLegalActions(agentIndex):
            Returns a list of legal actions for an agent
            agentIndex=0 means Pacman, ghosts are >= 1

            gameState.generateSuccessor(agentIndex, action):
            Returns the successor game state after an agent takes an action

            gameState.getNumAgents():
            Returns the total number of agents in the game
        """
        logger = logging.getLogger('root')
        logger.info('MinimaxAgent')
        "*** YOUR CODE HERE ***"
        # 定义递归的 alpha-beta 搜索函数
        def alpha_beta(state, depth, agentIndex, alpha, beta):
            # 1. Base Case（递归终止条件）：输了、赢了、或者深度达到了 0
            if state.isWin() or state.isLose() or depth == 0:
                return self.evaluationFunction(state)

            # 2. Maximiser: Pac-Man 的轮次 (agentIndex == 0)
            if agentIndex == 0:
                v = float('-inf')
                for action in state.getLegalActions(agentIndex):
                    # 获取执行动作后的下一个状态
                    successor = state.generateSuccessor(agentIndex, action)
                    
                    # 递归调用，轮到第一个幽灵（agentIndex = 1）行动，深度不变
                    v = max(v, alpha_beta(successor, depth, 1, alpha, beta))
                    
                    # Alpha-Beta 剪枝核心逻辑
                    if v > beta:
                        return v
                    alpha = max(alpha, v)
                return v
                
            # 3. Minimiser: 幽灵们的轮次 (agentIndex > 0)
            else:
                v = float('inf')
                
                # 判断下一个行动的是谁
                next_agent = agentIndex + 1
                next_depth = depth
                
                # 如果当前已经是最后一个幽灵，下一轮就轮回 Pac-Man，此时深度减 1
                if next_agent == state.getNumAgents():
                    next_agent = 0
                    next_depth -= 1

                for action in state.getLegalActions(agentIndex):
                    successor = state.generateSuccessor(agentIndex, action)
                    
                    # 递归调用，轮到下一个 Agent
                    v = min(v, alpha_beta(successor, next_depth, next_agent, alpha, beta))
                    
                    # Alpha-Beta 剪枝核心逻辑
                    if v < alpha:
                        return v
                    beta = min(beta, v)
                return v

        # ==========================================
        # 顶层调用逻辑：为 Pac-Man 选择最好的一步 Action
        # ==========================================
        best_action = Directions.STOP
        v = float('-inf')
        alpha = float('-inf')
        beta = float('inf')

        # 遍历 Pac-Man 当前所有可以走的合法动作
        for action in gameState.getLegalActions(0):
            successor = gameState.generateSuccessor(0, action)
            
            # 从幽灵 1 开始进入评估树
            score = alpha_beta(successor, self.depth, 1, alpha, beta)
            
            # 如果发现更高的分数，记录下分数，并保存对应的动作
            if score > v:
                v = score
                best_action = action
                
            # 在根节点更新 alpha
            alpha = max(alpha, v)

        return best_action
        
        


