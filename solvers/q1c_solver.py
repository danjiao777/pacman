#---------------------#
# DO NOT MODIFY BEGIN #
#---------------------#

import logging

import util
from problems.q1c_problem import q1c_problem
import random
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

    # gens_library = initial_gens(start_state)  # 基因库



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
            # 嘴边有豆子，随机挑一个
            chosen_pos, chosen_action = random.choice(adjacent_foods)
            dist = 1
            path_segment = [chosen_action] 

        else:
            # 嘴边没豆子，开启雷达找最近的
            chosen_pos, dist, path_segment = find_nearest_food(current_loc, unvisited, problem)       
            # 重点：不管是怎么找到的，把距离和路径存进全局字典！
            # 顺手把反向距离也存了，稳赚不赔！


        if (current_loc, chosen_pos) not in dist_cache:
            dist_cache[(current_loc, chosen_pos)] = (dist, path_segment)
            # 提示：如果以后有从 chosen_pos 走回 current_loc 的需求，可以顺手在这里存个反向的。
        
        gene.append(chosen_pos)
        unvisited.remove(chosen_pos)
        current_loc = chosen_pos
            
    return tuple(gene) # 返回干净的元组作为一条基因

        
        
def find_nearest_food(start_loc, unvisited, problem):
    """
    底层探测雷达：用 BFS 像水波纹一样找最近的豆子。
    如果有多个一样近的，收集起来随机选一个。
    """
    queue = util.Queue()
    queue.push((start_loc, []))
    visited = {start_loc}
    
    closest_targets = []
    min_dist = float('inf')

    while not queue.isEmpty():
        current_pos, path = queue.pop()
        
        # 如果当前走的步数已经超过了我们找到的最短距离，说明这一层找完了，直接收工！
        if len(path) > min_dist:
            break
            
        if current_pos in unvisited:
            min_dist = len(path)
            closest_targets.append((current_pos, len(path), path))
            
        for next_pos, action, _ in problem.getSuccessors(current_pos):
            if next_pos not in visited:
                visited.add(next_pos)
                queue.push((next_pos, path + [action]))
                
    # 按照你的要求：如果有多个同样近的豆子，随机选一个
    return random.choice(closest_targets)




def GAs_loopbody(problem, genData: Genetic):

    """
    测试专用版：随机抽一条初代基因，翻译成路径，直接交卷！
    """
    # 1. 从刚才造好的 50 条基因里，随便摸一条出来
    test_gene = random.choice(genData.gens_library)
    
    # 2. 拿到 Pacman 的初始位置
    start_state = problem.getStartState()
    current_pos = start_state[0]
    
    full_actions = [] # 用来装最终要交给评测机的动作列表
    total_cost = 0    # 顺便算一下这条路要走多少步
    
    # 3. 开始顺藤摸瓜，把坐标翻译成动作
    for next_dot in test_gene:
        # 🌟 见证奇迹的时刻：直接查字典！
        # 因为是初代基因，它走的每一步肯定都已经被我们存在缓存里了
        dist, path_segment = genData.dist_cache[(current_pos, next_dot)]
        
        # 把这段路的动作拼接到总路线上
        full_actions.extend(path_segment)
        total_cost += dist
        
        # 走到下一个豆子
        current_pos = next_dot
        
    print(f"\n🎉 测试成功抽到一条初代基因！翻译后的总步数(分数值)为: {total_cost}")
    
    # 返回 True 强制终止 q1c_solver 里的 while 循环，并交卷！
    return True, full_actions



# 基因初始化

# 


# 基因算分

# 基因交配变异

