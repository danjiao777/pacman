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
    # 极简调用：实例化系统，让它自己运转，最后交出最佳路线
    return RadarAnnealingSolver(problem).best_path

class RadarAnnealingSolver:
    def __init__(self, problem):
        self.p = problem
        self.start_loc = problem.getStartState()[0]
        self.food_tuple = tuple(problem.getStartState()[1])
        
        self.dist_cache = {}  # 核心字典：记录路线，遇到没走过的路才算
        self.t0 = util.time.time()
        
        self.best_path = []
        self.best_score = -float('inf')

        # 1. 雷达初始化：极速串出第一条吃豆路线 (物理可达则必达)
        init_seq = self.assemble_initial_sequence()
        
        # 2. 退火法：疯狂变异与跨越局部最优
        self.simulated_annealing_loop(init_seq)

    # ==========================================
    # 📡 初始化部：纯粹水波纹雷达 (找最近的豆子)
    # ==========================================
    def assemble_initial_sequence(self):
        """用雷达逻辑，尽最大努力把所有能吃到的豆子串成初始路线"""
        seq = []
        curr = self.start_loc
        unvisited = set(self.food_tuple)

        while unvisited:
            # 先看脚边有没有顺嘴能吃到的
            successors = self.p.getSuccessors((curr, ()))
            adjacent_foods = [(nxt[0], act) for nxt, act, _ in successors if nxt[0] in unvisited]
            
            if adjacent_foods:
                chosen_pos, chosen_action = util.random.choice(adjacent_foods)
                path_segment = [chosen_action]
            else:
                # 脚边没有，开启雷达扫描最近的豆子
                chosen_pos, path_segment = self.find_nearest_food(curr, unvisited)
                
            # 如果雷达把全图扫遍了都没找到 (被墙彻底封死)，直接结束初始化
            if chosen_pos is None:
                break
                
            # 存入动态缓存
            self.dist_cache[(curr, chosen_pos)] = path_segment
            
            seq.append(chosen_pos)
            unvisited.remove(chosen_pos)
            curr = chosen_pos
            
        return seq

    def find_nearest_food(self, start_loc, unvisited):
        """绝对可靠的同层截断 BFS 雷达，只要连通就一定能找到最近的豆子"""
        queue = util.Queue()
        queue.push((start_loc, []))
        visited = {start_loc}
        
        closest_targets = []
        min_dist = float('inf')

        while not queue.isEmpty():
            curr_pos, path = queue.pop()
            
            # 同层截断：只要这一层的步数超过了已经找到的最短距离，停止向外扩散
            if len(path) > min_dist:
                break
                
            if curr_pos in unvisited:
                min_dist = len(path)
                closest_targets.append((curr_pos, path))
                
            # 无视豆子状态，只看墙壁进行物理探路
            for nxt_state, act, _ in self.p.getSuccessors((curr_pos, ())):
                nxt_pos = nxt_state[0]
                if nxt_pos not in visited:
                    visited.add(nxt_pos)
                    queue.push((nxt_pos, path + [act]))
                    
        # 如果队列空了还没找到，说明物理上被墙隔绝了
        if not closest_targets:
            return None, []
            
        # 如果有多个同样距离的豆子，随机盲抽一个
        return util.random.choice(closest_targets)

    # ==========================================
    # 🗂️ 缓存部：按需计算 (Lazy Evaluation)
    # ==========================================
    def get_path_from_cache(self, pos1, pos2):
        """如果缓存里有直接拿；如果没有，临时开个雷达算一下再存起来"""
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
    # ⚖️ 评估与退火优化部 (Simulated Annealing)
    # ==========================================
    def evaluate_seq(self, seq):
        """
        截断评估器：顺着给定的吃豆顺序算分。
        如果强行去吃远端的豆子导致总分下降，自动砍掉后面的烂路线，只保留最高分的那一截！
        """
        max_score = -float('inf')
        best_subpath = []
        
        curr_loc = self.start_loc
        curr_score = 0
        curr_path = []

        for i, dot in enumerate(seq):
            route = self.get_path_from_cache(curr_loc, dot)
            cost = len(route)
            
            # 走 1 步扣 1 分，吃 1 颗赚 10 分
            curr_score += 10 - cost
            curr_path.extend(route)
            curr_loc = dot
            
            # 序列的最后一颗豆子算作通关，加 500 分
            bonus = 500 if i == len(seq) - 1 else 0
            
            # 永远只保留“历史最高得分”的那一截路线
            if curr_score + bonus > max_score:
                max_score = curr_score + bonus
                best_subpath = list(curr_path)
                
        return max_score, best_subpath

    def simulated_annealing_loop(self, init_seq):
        """退火核心：概率接受亏损，疯狂探索，无限回炉重造"""
        seq = init_seq
        curr_score, curr_path = self.evaluate_seq(seq)
        
        self.best_score = curr_score
        self.best_path = curr_path

        T = 100.0
        
        # 留足安全交卷时间 (8.2秒)
        while util.time.time() - self.t0 < 9.5:
            if len(seq) < 2: break
            
            # 随机挑选两个切点进行 2-opt 反转
            i = util.random.randint(0, len(seq) - 1)
            j = util.random.randint(0, len(seq) - 1)
            if i == j: continue
            if i > j: i, j = j, i

            # 变异：将 i 到 j 这一段路线反转
            new_seq = seq[:i] + seq[i:j+1][::-1] + seq[j+1:]
            
            new_score, new_path = self.evaluate_seq(new_seq)
            delta = new_score - curr_score

            # Metropolis 准则：好路线直接要；烂路线按概率要 (跳出局部最优)
            if delta >= 0 or util.flipCoin(2.718281828 ** (delta / max(T, 0.001))):
                seq = new_seq
                curr_score = new_score
                
                # 永远把历史出现过的绝对最高分供奉起来
                if new_score > self.best_score:
                    self.best_score = new_score
                    self.best_path = new_path
            
            # 极速降温
            T *= 0.999
            
            # 无限回炉机制：如果彻底冻结了但时间还没耗尽，重新把温度拉满继续狂暴搜索！
            if T < 0.001:
                T = 100.0