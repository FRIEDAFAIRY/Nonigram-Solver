import numpy as np
import InitGrid as ig
import time

n = 60  # 矩阵的大小，必须是5的倍数
# test_matrix = np.random.choice([0, 1], size=(n, n)).tolist()
np.random.seed(100)
test_matrix = ig.generate_01_matrix_np(n, n, 0.6)
ig.plot_special_matrix(test_matrix)
print("生成的测试矩阵:")
for e in test_matrix:
    print(e)
row_clues, col_clues = ig.generate_nonogram_clues(test_matrix)
print("生成的行提示:")
for e in row_clues:
    print(e)
print("生成的列提示:")
for e in col_clues:
    print(e)
start_time = time.time()
# step_sol_1 = sm.initialize_grid(row_clues, col_clues)
step_sol_1, valid = ig.solve_nonogram(row_clues, col_clues)
if step_sol_1 == None:
    print("初始化失败")
    exit(0)
print(f"初始化结果标志: {valid}")
elapsed_time = time.time() - start_time
print(f"第一步求解时间: {elapsed_time:.4f} 秒")
ig.plot_special_matrix(step_sol_1)
for i in range(n):
    for j in range(n):
        if step_sol_1[i][j] == -1:
            continue
        if step_sol_1[i][j] == 0 and test_matrix[i][j] != 0:
            print(f"error1: ({i + 1}, {j + 1})")
        if step_sol_1[i][j] == 1 and test_matrix[i][j] != 1:
            print(f"error2: ({i + 1}, {j + 1})")