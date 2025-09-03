import numpy as np
import copy
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.patches import Rectangle


def generate_01_matrix_np(rows, cols, one_ratio):
    """使用NumPy生成指定比例的01矩阵"""
    # 创建随机矩阵，元素值在[0,1)之间
    rand_matrix = np.random.rand(rows, cols)
    # 根据阈值转换为0和1
    return (rand_matrix < one_ratio).astype(int).tolist()


def generate_nonogram_clues(matrix):
    # 生成行提示
    row_clues = []
    for row in matrix:
        clues = []
        count = 0
        for cell in row:
            if cell == 1:
                count += 1
            elif count > 0:
                clues.append(count)
                count = 0
        if count > 0:
            clues.append(count)
        row_clues.append(clues)

    # 生成列提示
    col_clues = []
    n_cols = len(matrix[0]) if matrix else 0
    for col_idx in range(n_cols):
        clues = []
        count = 0
        for row in matrix:
            cell = row[col_idx]
            if cell == 1:
                count += 1
            elif count > 0:
                clues.append(count)
                count = 0
        if count > 0:
            clues.append(count)
        col_clues.append(clues)

    return row_clues, col_clues


def initialize_clues(clues):
    n = len(clues)
    # r_clues：记录每个条右端的左极限位置（索引起始位为1）
    r_clues = []
    for i in range(len(clues)):
        temp_r = []
        temp_sum = 0
        for j in range(len(clues[i])):
            temp_r = temp_r + [temp_sum + clues[i][j]]
            temp_sum = temp_sum + clues[i][j] + 1
        r_clues.append(temp_r)

    # l_clues：记录每个条左端的右极限位置（索引起始位为1）
    l_clues = []
    for i in range(len(clues)):
        temp_l = []
        temp_sum = 0
        for j in range(len(clues[i]) - 1, -1, -1):
            temp_l = [n + 1 - temp_sum - clues[i][j]] + temp_l
            temp_sum = temp_sum + clues[i][j] + 1
        l_clues.append(temp_l)
    return (l_clues, r_clues)


def update_l_clip(clue_clip, l_clue_clip, r_clue_clip, index):
    """
    :param index: 叉格位置
    """
    temp_sum = 0
    temp_l = 0
    flag = False
    temp_arr = l_clue_clip
    for i in range(len(clue_clip) - 1, -1, -1):
        temp_l = index - temp_sum - clue_clip[i]
        temp_sum = temp_sum + clue_clip[i] + 1
        if temp_l < r_clue_clip[i] - clue_clip[i] + 1:
            flag = True
            break
        if temp_l < l_clue_clip[i]:
            l_clue_clip[i] = temp_l
    if temp_l < 0:
        print(f"warning : clue update out of range at {temp_l}")
        l_clue_clip = temp_arr
    return l_clue_clip, flag


def update_r_clip(clue_clip, l_clue_clip, r_clue_clip, index, n):
    """
    :param index: 叉格位置
    """
    temp_sum = 0
    temp_r = n
    flag = False
    temp_arr = r_clue_clip
    for i in range(len(clue_clip)):
        temp_r = index + temp_sum + clue_clip[i]
        temp_sum = temp_sum + clue_clip[i] + 1
        if temp_r > l_clue_clip[i] + clue_clip[i] - 1:
            flag = True
            break
        if temp_r > r_clue_clip[i]:
            r_clue_clip[i] = temp_r
    if temp_r > n:
        print(f"warning : clue update out of range at {temp_r}")
        r_clue_clip = temp_arr
    return r_clue_clip, flag


def create_border_array(n_rows, n_cols):
    # 创建全为False的二维数组
    total_rows = n_rows + 2
    total_cols = n_cols + 2
    arr = [[False] * total_cols for _ in range(total_rows)]

    # 设置第一行和最后一行（跳过四个角）
    for j in range(1, total_cols - 1):
        arr[0][j] = True  # 第一行（跳过首尾）
        arr[total_rows - 1][j] = True  # 最后一行（跳过首尾）

    # 设置第一列和最后一列（跳过四个角）
    for i in range(1, total_rows - 1):
        arr[i][0] = True  # 第一列（跳过首尾）
        arr[i][total_cols - 1] = True  # 最后一列（跳过首尾）

    return arr


def fill_correct_blocks(row, col, grid, act_correct_arr):
    flag = False
    if grid[row][col] == -1:
        grid[row][col] = 1
        act_correct_arr[row][col] = True
    elif grid[row][col] == 0:
        flag = True
        print(f"Error: Grid[{row}][{col}] is already filled with {grid[row][col]}.")
    return (grid, act_correct_arr, flag)


def fill_wrong_blocks(row, col, grid, act_wrong_arr):
    flag = False
    if grid[row][col] == -1:
        grid[row][col] = 0
        act_wrong_arr[row][col] = True
    elif grid[row][col] == 1:
        flag = True
        print(f"Error: Grid[{row}][{col}] is already filled with {grid[row][col]}.")
    return (grid, act_wrong_arr, flag)


# 填充网格的正确块
def act_correct_row_by_clues(grid, row_clues, row_l_clues, row_r_clues, act_correct_arr):
    grid_flag = False
    temp_grid_flag = False
    n_rows = len(row_clues)
    for i in range(n_rows):
        for j in range(len(row_clues[i])):
            if row_l_clues[i][j] <= row_r_clues[i][j]:
                start = row_l_clues[i][j]
                end = row_r_clues[i][j]
                for k in range(start, end + 1):
                    grid, act_correct_arr, temp_grid_flag = fill_correct_blocks(i + 1, k, grid, act_correct_arr)
                    if temp_grid_flag:
                        grid_flag = True
    return (grid, act_correct_arr, grid_flag)


def act_correct_col_by_clues(grid, col_clues, col_l_clues, col_r_clues, act_correct_arr):
    grid_flag = False
    temp_grid_flag = False
    n_cols = len(col_clues)
    for j in range(n_cols):
        for i in range(len(col_clues[j])):
            if col_l_clues[j][i] <= col_r_clues[j][i]:
                start = col_l_clues[j][i]
                end = col_r_clues[j][i]
                for k in range(start, end + 1):
                    grid, act_correct_arr, temp_grid_flag = fill_correct_blocks(k, j + 1, grid, act_correct_arr)
                    if temp_grid_flag:
                        grid_flag = True
    return (grid, act_correct_arr, grid_flag)


# 构建可能的正确块位置列表
def build_possible_positions_by_row(grid, row_clues, row_l_clues, row_r_clues, n_rows, n_cols):
    positions = [[[] for _ in range(n_cols + 2)] for _ in range(n_rows + 2)]
    for i in range(len(row_clues)):
        for j in range(len(row_clues[i])):
            if j >= len(row_clues[i]):
                print(f"error: row{i + 1}, col {j + 1}, clue index out of range")
            l_min = row_r_clues[i][j] - row_clues[i][j] + 1  # 条的左端左极限位置
            r_max = row_l_clues[i][j] + row_clues[i][j] - 1  # 条的右端右极限位置
            for k in range(l_min, r_max + 1):
                if k < 0 or k > n_cols + 1:
                    print(
                        f"error: row{i + 1}, col {k}, position build out of range at ({i + 1},{k}) with clue {row_clues[i][j]} where l_min={l_min}, r_max={r_max}")
                if grid[i + 1][k] == 0:
                    continue
                positions[i + 1][k] = positions[i + 1][k] + [j]
    return positions


def build_possible_positions_by_col(grid, col_clues, col_l_clues, col_r_clues, n_rows, n_cols):
    positions = [[[] for _ in range(n_cols + 2)] for _ in range(n_rows + 2)]
    for j in range(len(col_clues)):
        for i in range(len(col_clues[j])):
            l_min = col_r_clues[j][i] - col_clues[j][i] + 1  # 条的左端左极限位置
            r_max = col_l_clues[j][i] + col_clues[j][i] - 1  # 条的右端右极限位置
            for k in range(l_min, r_max + 1):
                if k < 0 or k > n_rows + 1:
                    print(
                        f"error: col{j + 1}, row {k}, position build out of range at ({k},{j + 1}) with clue {col_clues[j][i]} where l_min={l_min}, r_max={r_max}")
                if grid[k][j + 1] == 0:
                    continue
                positions[k][j + 1] = positions[k][j + 1] + [i]
    return positions


# 填充网格的错误块
def act_wrong_row_by_clues(grid, positions, act_wrong_arr, n_rows, n_cols):
    flag = False
    temp_flag = False
    for i in range(1, n_rows + 1):
        for j in range(1, n_cols + 1):
            if len(positions[i][j]) == 0:
                grid, act_wrong_arr, temp_flag = fill_wrong_blocks(i, j, grid, act_wrong_arr)
                if temp_flag:
                    flag = True
    return (grid, act_wrong_arr, flag)


def act_wrong_col_by_clues(grid, positions, act_wrong_arr, n_rows, n_cols):
    flag = False
    temp_flag = False
    for j in range(1, n_cols + 1):
        for i in range(1, n_rows + 1):
            if len(positions[i][j]) == 0:
                grid, act_wrong_arr, temp_flag = fill_wrong_blocks(i, j, grid, act_wrong_arr)
                if temp_flag:
                    flag = True
    return (grid, act_wrong_arr, flag)


def update_l_clue(old, new):
    if old < new:
        print("error: clue update error")
    return new


def update_r_clue(old, new):
    if old > new:
        print("error: clue update error")
    return new


def collect_row(grid, n_cols, i):
    temp_cont = []  # 元素为元组，记录已填充的正确连续块起始位置
    temp_running = 0  # 记录当前连续块的长度
    for j in range(1, n_cols + 1):
        if grid[i + 1][j] == 1:
            temp_running += 1
        else:
            if temp_running > 0:
                temp_cont.append((j - temp_running, j - 1))
                temp_running = 0
    if temp_running > 0:
        temp_cont.append((n_cols + 1 - temp_running, n_cols))
    return temp_cont


# 判断条是否被完全填充，并填充错误块
def find_filled_row(grid, row_clues, row_l_clues, row_r_clues, act_wrong_arr, bool_row_clues, locations_row_clues):
    n_rows = len(row_clues)
    n_cols = len(grid[0]) - 2
    grid_flag = False
    temp_grid_flag = False
    for i in range(n_rows):
        if np.all(bool_row_clues[i]):
            for col in range(1, len(bool_row_clues[i]) + 1):
                if grid[i + 1][col] == -1:
                    grid, act_wrong_arr, temp_grid_flag = fill_wrong_blocks(i + 1, col, grid, act_wrong_arr)
                    if temp_grid_flag:
                        grid_flag = True
            continue
        temp_cont = collect_row(grid, n_cols, i)
        for j in range(len(temp_cont)):
            count = 0
            flag = False  # 标记是否有条被完全填充
            temp_k = -1
            for k in range(len(row_clues[i])):
                l_min = row_r_clues[i][k] - row_clues[i][k] + 1  # 条的左端左极限位置
                r_max = row_l_clues[i][k] + row_clues[i][k] - 1  # 条的右端右极限位置
                if l_min <= temp_cont[j][0] <= r_max and l_min <= temp_cont[j][1] <= r_max:
                    # print(f"Match found for Row {i + 1}, Cont {k + 1}: {temp_cont[j]}")
                    count += 1
                    temp_k = k
                if temp_cont[j][1] - temp_cont[j][0] + 1 != row_clues[i][k]:
                    continue
                if temp_cont[j][0] - row_clues[i][k] - 1 < l_min and temp_cont[j][1] + row_clues[i][k] + 1 > r_max:
                    # print(f"Flag set for Row {i + 1}, Cont {k + 1}: {temp_cont[j]})")
                    flag = True
                    temp_k = k
                    break
            flag = False
            if (count == 1 or flag) and not bool_row_clues[i][temp_k] and temp_cont[j][1] - temp_cont[j][0] + 1 == \
                    row_clues[i][temp_k]:
                # print(f"Row {i + 1}, Cont {j + 1}: {temp_cont[j]}")
                row_l_clues[i][temp_k] = update_l_clue(row_l_clues[i][temp_k], temp_cont[j][0])
                row_r_clues[i][temp_k] = update_r_clue(row_r_clues[i][temp_k], temp_cont[j][1])
                grid, act_wrong_arr, temp_grid_flag = fill_wrong_blocks(i + 1, temp_cont[j][0] - 1, grid, act_wrong_arr)
                grid_flag = grid_flag or temp_grid_flag
                grid, act_wrong_arr, temp_grid_flag = fill_wrong_blocks(i + 1, temp_cont[j][1] + 1, grid, act_wrong_arr)
                grid_flag = grid_flag or temp_grid_flag
                bool_row_clues[i][temp_k] = True  # 标记该条已被处理
                locations_row_clues[i][temp_k][0] = temp_cont[j][0]
                locations_row_clues[i][temp_k][1] = temp_cont[j][1]
                row_l_clues[i][0:temp_k], flag = update_l_clip(row_clues[i][0:temp_k], row_l_clues[i][0:temp_k],
                                                               row_r_clues[i][0:temp_k],
                                                               temp_cont[j][0] - 1)
                if flag:
                    print(f"warning: row {i + 1} left clue update out of range")
                row_r_clues[i][temp_k + 1:], flag = update_r_clip(row_clues[i][temp_k + 1:],
                                                                  row_l_clues[i][temp_k + 1:],
                                                                  row_r_clues[i][temp_k + 1:],
                                                                  temp_cont[j][1] + 1, n_cols)
                if flag:
                    print(f"warning: row {i + 1} right clue update out of range")
    return (grid, act_wrong_arr, bool_row_clues, locations_row_clues, grid_flag)


def collect_col(grid, n_rows, j):
    temp_cont = []  # 元素为元组，记录已填充的正确连续块起始位置
    temp_running = 0  # 记录当前连续块的长度
    for i in range(1, n_rows + 1):
        if grid[i][j + 1] == 1:
            temp_running += 1
        else:
            if temp_running > 0:
                temp_cont.append((i - temp_running, i - 1))
                temp_running = 0
    if temp_running > 0:
        temp_cont.append((n_rows + 1 - temp_running, n_rows))
    return temp_cont


def find_filled_col(grid, col_clues, col_l_clues, col_r_clues, act_wrong_arr, bool_col_clues, locations_col_clues):
    n_rows = len(grid) - 2
    n_cols = len(col_clues)
    grid_flag = False
    temp_grid_flag = False
    for j in range(n_cols):
        if np.all(bool_col_clues[j]):
            for row in range(1, len(bool_col_clues[j]) + 1):
                if grid[row][j + 1] == -1:
                    grid, act_wrong_arr, temp_grid_flag = fill_wrong_blocks(row, j + 1, grid, act_wrong_arr)
                    if temp_grid_flag:
                        grid_flag = True
            continue
        temp_cont = collect_col(grid, n_rows, j)
        for k in range(len(temp_cont)):
            count = 0
            flag = False  # 标记是否有条被完全填充
            temp_l = -1
            for l in range(len(col_clues[j])):
                l_min = col_r_clues[j][l] - col_clues[j][l] + 1  # 条的左端左极限位置
                r_max = col_l_clues[j][l] + col_clues[j][l] - 1  # 条的右端右极限位置
                # print(f"Checking Col {j + 1}, Cont {l + 1}: {temp_cont[k]}, Range: ({l_min}, {r_max})")
                if l_min <= temp_cont[k][0] <= r_max and l_min <= temp_cont[k][1] <= r_max:
                    # print(f"Match found for Col {j + 1}, Cont {l + 1}: {temp_cont[k]})")
                    count += 1
                    temp_l = l
                if temp_cont[k][1] - temp_cont[k][0] + 1 != col_clues[j][l]:
                    continue
                if temp_cont[k][0] - col_clues[j][l] - 1 < l_min and temp_cont[k][1] + col_clues[j][l] + 1 > r_max:
                    # print(f"Flag set for Col {j + 1}, Cont {l + 1}: {temp_cont[k]}")
                    flag = True
                    temp_l = l
                    break
            flag = False
            if (count == 1 or flag) and not bool_col_clues[j][temp_l] and temp_cont[k][1] - temp_cont[k][0] + 1 == \
                    col_clues[j][temp_l]:
                # print(f"Col {j + 1}, Cont {k + 1}: {temp_cont[k]}")
                col_l_clues[j][temp_l] = update_l_clue(col_l_clues[j][temp_l], temp_cont[k][0])
                col_r_clues[j][temp_l] = update_r_clue(col_r_clues[j][temp_l], temp_cont[k][1])
                grid, act_wrong_arr, temp_grid_flag = fill_wrong_blocks(temp_cont[k][0] - 1, j + 1, grid, act_wrong_arr)
                grid_flag = grid_flag or temp_grid_flag
                grid, act_wrong_arr, temp_grid_flag = fill_wrong_blocks(temp_cont[k][1] + 1, j + 1, grid, act_wrong_arr)
                grid_flag = grid_flag or temp_grid_flag
                bool_col_clues[j][temp_l] = True  # 标记该条已被处理
                locations_col_clues[j][temp_l][0] = temp_cont[k][0]
                locations_col_clues[j][temp_l][1] = temp_cont[k][1]
                col_l_clues[j][0:temp_l], flag = update_l_clip(col_clues[j][0:temp_l], col_l_clues[j][0:temp_l],
                                                               col_r_clues[j][0:temp_l],
                                                               temp_cont[k][0] - 1)
                if flag:
                    print(f"warning: col {j + 1} left clue update out of range")
                col_r_clues[j][temp_l + 1:], flag = update_r_clip(col_clues[j][temp_l + 1:],
                                                                  col_l_clues[j][temp_l + 1:],
                                                                  col_r_clues[j][temp_l + 1:],
                                                                  temp_cont[k][1] + 1, n_rows)
                if flag:
                    print(f"warning: col {j + 1} right clue update out of range")
    return (grid, act_wrong_arr, bool_col_clues, locations_col_clues, grid_flag)


# 处理整体
def find_ranges_with_grid(label_arr, grid):
    n = len(label_arr)
    if n == 0:
        return []

    # 找出所有连续相同数字的段
    segments = []
    start = 0
    for i in range(1, n):
        if label_arr[i] != label_arr[i - 1]:
            segments.append((start, i - 1, label_arr[start]))  # 添加标签值
            start = i
    segments.append((start, n - 1, label_arr[start]))  # 添加最后一个段的标签值

    result = []
    for seg in segments:
        seg_start, seg_end, label_value = seg
        indices = []
        # 收集段内 grid 值为1的索引
        for j in range(seg_start, seg_end + 1):
            if grid[j] == 1:
                indices.append(j)
        if indices:
            min_index = min(indices)
            max_index = max(indices)
            result.append((min_index, max_index, label_value))  # 添加标签值

    return result


def sol_row(grid, row_clues, row_l_clues, row_r_clues, act_wrong_arr, act_correct_arr, positions):
    n_rows = len(row_clues)
    n_cols = len(grid[0]) - 2
    for i in range(n_rows):
        zero_arr = np.where(np.array(grid[i + 1]) == 0)[0].tolist()
        # print(f"{i}:{zero_arr}")
        temp_cont = collect_row(grid, n_cols, i)
        for j in range(len(zero_arr) - 1):
            jl = zero_arr[j]
            jr = zero_arr[j + 1]
            block_range = jr - jl - 1
            act_wrong_arr[i + 1][jl] = False
            act_wrong_arr[i + 1][jr] = False
            for k in range(jl + 1, jr):
                if grid[i + 1][k] != 1:
                    continue
                act_correct_arr[i + 1][k] = False
                positions[i + 1][k] = [e for e in positions[i + 1][k] if row_clues[i][e] <= block_range]
                for iter in range(len(temp_cont)):
                    if temp_cont[iter][0] <= k <= temp_cont[iter][1]:
                        break
                temp_arr = positions[i + 1][k].copy()
                for s in range(len(positions[i + 1][k])):
                    if row_clues[i][positions[i + 1][k][s]] < temp_cont[iter][1] - temp_cont[iter][0] + 1:
                        temp_arr.remove(positions[i + 1][k][s])
                positions[i + 1][k] = temp_arr
            label_arr = [-1] * len(grid[0])
            for k in range(jl + 1, jr):
                if len(positions[i + 1][k]) == 1:
                    label_arr[k] = positions[i + 1][k][0]
            ranges = find_ranges_with_grid(label_arr, grid[i + 1])
            for m in range(len(ranges)):
                temp_l = ranges[m][0]
                temp_r = ranges[m][1]
                temp_m = ranges[m][2]
                if temp_m == -1:
                    continue
                length = row_clues[i][temp_m]
                if temp_r - length < jl:
                    # print(f"Row-1 {i + 1}, Cont {m + 1}: ({temp_l}, {temp_r}, {temp_m})")
                    if row_r_clues[i][temp_m] >= jl + length:
                        row_r_clues[i][temp_m] = jl + length
                else:
                    # print(f"Row-2 {i + 1}, Cont {m + 1}: ({temp_l}, {temp_r}, {temp_m})")
                    if row_r_clues[i][temp_m] <= temp_r:
                        row_r_clues[i][temp_m] = temp_r
                if temp_l + length > jr:
                    # print(f"Row-3 {i + 1}, Cont {m + 1}: ({temp_l}, {temp_r}, {temp_m})")
                    if row_l_clues[i][temp_m] < jr - length:
                        row_l_clues[i][temp_m] = jr - length
                else:
                    # print(f"Row-4 {i + 1}, Cont {m + 1}: ({temp_l}, {temp_r}, {temp_m})")
                    if row_l_clues[i][temp_m] >= temp_l:
                        row_l_clues[i][temp_m] = temp_l

    return (positions, row_l_clues, row_r_clues, act_wrong_arr, act_correct_arr)


def sol_col(grid, col_clues, col_l_clues, col_r_clues, act_wrong_arr, act_correct_arr, positions):
    n_rows = len(grid) - 2
    n_cols = len(col_clues)
    for j in range(n_cols):
        zero_arr = np.where(np.array([grid[i][j + 1] for i in range(len(grid))]) == 0)[0].tolist()
        # print(f"{j}:{zero_arr}")
        temp_cont = collect_col(grid, n_rows, j)
        for i in range(len(zero_arr) - 1):
            il = zero_arr[i]
            ir = zero_arr[i + 1]
            block_range = ir - il - 1
            act_wrong_arr[il][j + 1] = False
            act_wrong_arr[ir][j + 1] = False
            for k in range(il + 1, ir):
                if grid[k][j + 1] != 1:
                    continue
                act_correct_arr[k][j + 1] = False
                positions[k][j + 1] = [e for e in positions[k][j + 1] if col_clues[j][e] <= block_range]
                for iter in range(len(temp_cont)):
                    if temp_cont[iter][0] <= k <= temp_cont[iter][1]:
                        break
                temp_arr = positions[k][j + 1].copy()
                for s in range(len(positions[k][j + 1])):
                    if col_clues[j][positions[k][j + 1][s]] < temp_cont[iter][1] - temp_cont[iter][0] + 1:
                        temp_arr.remove(positions[k][j + 1][s])
                positions[k][j + 1] = temp_arr
            label_arr = [-1] * len(grid)
            for k in range(il + 1, ir):
                if len(positions[k][j + 1]) == 1:
                    label_arr[k] = positions[k][j + 1][0]
            ranges = find_ranges_with_grid(label_arr, [grid[x][j + 1] for x in range(len(grid))])
            for m in range(len(ranges)):
                temp_l = ranges[m][0]
                temp_r = ranges[m][1]
                temp_m = ranges[m][2]
                if temp_m == -1:
                    continue
                # print(f"Col {j + 1}, Cont {m + 1}: ({temp_l}, {temp_r}, {temp_m})")
                length = col_clues[j][temp_m]
                if temp_r - length < il:
                    # print(f"Col-1 {j + 1}, Cont {m + 1}: ({temp_l}, {temp_r}, {temp_m})")
                    if col_r_clues[j][temp_m] >= il + length:
                        col_r_clues[j][temp_m] = il + length
                else:
                    # print(f"Col-2 {j + 1}, Cont {m + 1}: ({temp_l}, {temp_r}, {temp_m})")
                    if col_r_clues[j][temp_m] <= temp_r:
                        col_r_clues[j][temp_m] = temp_r
                if temp_l + length > ir:
                    # print(f"Col-3 {j + 1}, Cont {m + 1}: ({temp_l}, {temp_r}, {temp_m})")
                    if col_l_clues[j][temp_m] < ir - length:
                        col_l_clues[j][temp_m] = ir - length
                else:
                    # print(f"Col-4 {j + 1}, Cont {m + 1}: ({temp_l}, {temp_r}, {temp_m})")
                    if col_l_clues[j][temp_m] >= temp_l:
                        col_l_clues[j][temp_m] = temp_l
    return (positions, col_l_clues, col_r_clues, act_wrong_arr, act_correct_arr)


def combine_positions_row(p1, p2, n_rows, n_cols):
    positions = [[[] for _ in range(n_cols + 2)] for _ in range(n_rows + 2)]
    for i in range(1, n_rows + 1):
        for j in range(1, n_cols + 1):
            positions[i][j] = [val for val in p1[i][j] if val in p2[i][j]]
    return positions


def rebuild_row_clues(grid, row_clues, bool_row_clues, locations_row_clues):
    n_rows = len(row_clues)
    n_cols = len(grid[0]) - 2
    row_l_clues = []
    row_r_clues = []
    grid_flag = False
    for i in range(n_rows):
        jr = 0
        arr_r = []
        start, end = 1, 1
        while jr <= len(row_clues[i]) - 1:
            if bool_row_clues[i][jr]:
                arr_r = arr_r + [locations_row_clues[i][jr][1]]
                jr += 1
                start = locations_row_clues[i][jr - 1][1] + 2
                end = start
                continue
            if start > n_cols or end > n_cols:
                # print(f"warning: row {i + 1} right clue rebuild out of range")
                # raise Exception("warning: row right clue rebuild out of range")
                grid_flag = True
                return ([], [], grid_flag)
            # print(start, end, jr, len(row_clues[i]))
            while grid[i + 1][start] == 0 and start <= n_cols:
                # print(f"row {i + 1} clue {jr} rebuild skip at {start} with value {grid[i + 1][start]}")
                start += 1
            # print("*-*-*-")
            end = start
            while grid[i + 1][end] != 0 and end <= n_cols and end - start + 1 < row_clues[i][jr]:
                end += 1
            if grid[i + 1][end] == 0:
                start = end
                continue
            if end - start + 1 == row_clues[i][jr]:
                if grid[i + 1][end + 1] == 1:
                    while end <= n_cols and grid[i + 1][end + 1] == 1:
                        end += 1
                # print(f"row {i + 1} clue {jr} rebuilt at ({start},{end}) with length {row_clues[i][jr]}")
                arr_r = arr_r + [end]
                jr += 1
                start = end + 2
                end = start

        row_r_clues.append(arr_r)
        jl = len(row_clues[i]) - 1
        arr_l = []
        start, end = n_cols, n_cols
        while jl >= 0:
            if bool_row_clues[i][jl]:
                arr_l = [locations_row_clues[i][jl][0]] + arr_l
                jl -= 1
                start = locations_row_clues[i][jl + 1][0] - 2
                end = start
                continue
            if start < 1 or end < 1:
                # print(f"warning: row {i + 1} left clue rebuild out of range")
                # raise Exception("warning: row left clue rebuild out of range")
                grid_flag = True
                return ([], [], grid_flag)
            # print(start, end, jl, len(row_clues[i]))
            while grid[i + 1][start] == 0 and start >= 1:
                start -= 1
            end = start
            while grid[i + 1][end] != 0 and end >= 1 and start - end + 1 < row_clues[i][jl]:
                end -= 1
            if grid[i + 1][end] == 0:
                start = end
                continue
            if start - end + 1 == row_clues[i][jl]:
                if grid[i + 1][end - 1] == 1:
                    while end >= 1 and grid[i + 1][end - 1] == 1:
                        # print(f"row {i + 1} clue {jl} rebuild extend at {end} with value {grid[i + 1][end]})")
                        end -= 1
                # print(f"row {i + 1} clue {jl} rebuilt at ({end},{start}) with length {row_clues[i][jl]}")
                arr_l = [end] + arr_l
                jl -= 1
                start = end - 2
                end = start
        row_l_clues.append(arr_l)
    return (row_l_clues, row_r_clues, grid_flag)


def rebuild_col_clues(grid, col_clues, bool_col_clues, locations_col_clues):
    n_rows = len(grid) - 2
    n_cols = len(col_clues)
    col_l_clues = []
    col_r_clues = []
    grid_flag = False
    for j in range(n_cols):
        ir = 0
        arr_r = []
        start, end = 1, 1
        while ir <= len(col_clues[j]) - 1:
            if bool_col_clues[j][ir]:
                arr_r = arr_r + [locations_col_clues[j][ir][1]]
                ir += 1
                start = locations_col_clues[j][ir - 1][1] + 2
                end = start
                continue
            if start > n_rows or end > n_rows:
                # print(f"warning: col {j + 1} right clue rebuild out of range")
                # raise Exception("warning: col right clue rebuild out of range")
                grid_flag = True
                return ([], [], grid_flag)
            # print(start, end, ir, len(col_clues[j]))
            while grid[start][j + 1] == 0 and start <= n_rows:
                # print(f"col {j + 1} clue {ir} rebuild skip at {start}")
                start += 1
            end = start
            while grid[end][j + 1] != 0 and end <= n_rows and end - start + 1 < col_clues[j][ir]:
                end += 1
            if grid[end][j + 1] == 0:
                start = end
                continue
            if end - start + 1 == col_clues[j][ir]:
                if grid[end + 1][j + 1] == 1:
                    while end <= n_rows and grid[end + 1][j + 1] == 1:
                        end += 1
                # print(f"col {j + 1} clue {ir} rebuilt at ({start},{end}) with length {col_clues[j][ir]}")
                arr_r = arr_r + [end]
                ir += 1
                start = end + 2
                end = start

        col_r_clues.append(arr_r)
        il = len(col_clues[j]) - 1
        arr_l = []
        start, end = n_rows, n_rows
        while il >= 0:
            if bool_col_clues[j][il]:
                arr_l = [locations_col_clues[j][il][0]] + arr_l
                il -= 1
                start = locations_col_clues[j][il + 1][0] - 2
                end = start
                continue
            if start < 1 or end < 1:
                # print(f"warning: col {j + 1} left clue rebuild out of range")
                # raise Exception("warning: col left clue rebuild out of range")
                grid_flag = True
                return ([], [], grid_flag)
            while grid[start][j + 1] == 0 and start >= 1:
                start -= 1
            end = start
            while grid[end][j + 1] != 0 and end >= 1 and start - end + 1 < col_clues[j][il]:
                end -= 1
            if grid[end][j + 1] == 0:
                start = end
                continue
            if start - end + 1 == col_clues[j][il]:
                if grid[end - 1][j + 1] == 1:
                    while end >= 1 and grid[end - 1][j + 1] == 1:
                        end -= 1
                arr_l = [end] + arr_l
                il -= 1
                start = end - 2
                end = start
        col_l_clues.append(arr_l)
    return (col_l_clues, col_r_clues, grid_flag)


def fill_last_one_row(grid, row_clues, act_correct_arr, act_wrong_arr):
    n_rows = len(row_clues)
    n_cols = len(grid[0]) - 2
    grid_flag = False
    temp_grid_flag = False
    for i in range(n_rows):
        count = np.sum(np.array(grid[i + 1]) == -1)
        if count == 1:
            index = grid[i + 1].tolist().index(-1)
            if np.sum(np.array(grid[i + 1]) == 1) != sum(row_clues[i]):
                grid, act_correct_arr, temp_grid_flag = fill_correct_blocks(i + 1, index, grid, act_correct_arr)
                grid_flag = grid_flag or temp_grid_flag
            else:
                grid, act_wrong_arr, temp_grid_flag = fill_wrong_blocks(i + 1, index, grid, act_wrong_arr)
                grid_flag = grid_flag or temp_grid_flag
    return (grid, act_correct_arr, grid_flag)


def fill_last_one_col(grid, col_clues, act_correct_arr, act_wrong_arr):
    n_rows = len(grid) - 2
    n_cols = len(col_clues)
    grid_flag = False
    temp_grid_flag = False
    for j in range(n_cols):
        count = 0
        for i in range(1, n_rows + 1):
            if grid[i][j + 1] == -1:
                count += 1
                index = i
        if count == 1:
            if np.sum(np.array([grid[x][j + 1] for x in range(len(grid))]) == 1) != sum(col_clues[j]):
                grid, act_correct_arr, temp_grid_flag = fill_correct_blocks(index, j + 1, grid, act_correct_arr)
                grid_flag = grid_flag or temp_grid_flag
            else:
                grid, act_wrong_arr, temp_grid_flag = fill_wrong_blocks(index, j + 1, grid, act_wrong_arr)
                grid_flag = grid_flag or temp_grid_flag
    return (grid, act_correct_arr, grid_flag)


def initialize_grid(row_clues, col_clues):
    n_rows = len(row_clues)
    n_cols = len(col_clues)

    grid = np.zeros((n_rows + 2, n_cols + 2), dtype=int)
    grid[1:-1, 1:-1] = -1  # 内部区域初始化为0
    return grid


def sol_sectional_grid(grid, row_clues, col_clues):
    n_rows = len(row_clues)
    n_cols = len(col_clues)

    bool_row_clues = [[False] * len(sublist) for sublist in row_clues]
    bool_col_clues = [[False] * len(sublist) for sublist in col_clues]

    locations_row_clues = [[[-1, -1] for _ in range(len(row))] for row in row_clues]
    locations_col_clues = [[[-1, -1] for _ in range(len(col))] for col in col_clues]

    act_wrong_arr = create_border_array(n_rows, n_cols)
    act_correct_arr = [[False] * (n_cols + 2) for _ in range(n_rows + 2)]
    """
    grid, act_correct_arr = act_correct_row_by_clues(grid, row_clues, row_l_clues, row_r_clues, act_correct_arr)
    grid, act_correct_arr = act_correct_col_by_clues(grid, col_clues, col_l_clues, col_r_clues, act_correct_arr)

    grid, act_wrong_arr, bool_row_clues = find_filled_row(grid, row_clues, row_l_clues, row_r_clues, act_wrong_arr,
                                                          bool_row_clues)
    grid, act_wrong_arr, bool_col_clues = find_filled_col(grid, col_clues, col_l_clues, col_r_clues, act_wrong_arr,
                                                          bool_col_clues)
    """
    work = True
    step = 0
    while work:
        work = False
        flag = False
        temp_flag = False

        print(f"--- Step {step} ---")
        row_l_clues, row_r_clues, temp_flag = rebuild_row_clues(grid, row_clues, bool_row_clues, locations_row_clues)
        flag = flag or temp_flag
        col_l_clues, col_r_clues, temp_flag = rebuild_col_clues(grid, col_clues, bool_col_clues, locations_col_clues)
        flag = flag or temp_flag
        if flag:
            break

        print(f"Step {step}: After rebuild clues")
        positions_row = build_possible_positions_by_row(grid, row_clues, row_l_clues, row_r_clues, n_rows, n_cols)
        positions_col = build_possible_positions_by_col(grid, col_clues, col_l_clues, col_r_clues, n_rows, n_cols)

        print(f"Step {step}: After rebuild clues")
        """
        positions_row = combine_positions_row(positions_row, temp_positions_row, n_rows, n_cols)
        positions_col = combine_positions_row(positions_col, temp_positions_col, n_rows, n_cols)
        """

        grid, act_wrong_arr, temp_flag = act_wrong_row_by_clues(grid, positions_row, act_wrong_arr, n_rows, n_cols)
        flag = flag or temp_flag
        grid, act_wrong_arr, temp_flag = act_wrong_col_by_clues(grid, positions_col, act_wrong_arr, n_rows, n_cols)
        flag = flag or temp_flag

        print(f"Step {step}: After initial wrong fill")

        positions_row, row_l_clues, row_r_clues, act_wrong_arr, act_correct_arr = sol_row(grid, row_clues, row_l_clues,
                                                                                          row_r_clues,
                                                                                          act_wrong_arr,
                                                                                          act_correct_arr,
                                                                                          positions_row)

        positions_col, col_l_clues, col_r_clues, act_wrong_arr, act_correct_arr = sol_col(grid, col_clues, col_l_clues,
                                                                                          col_r_clues,
                                                                                          act_wrong_arr,
                                                                                          act_correct_arr,
                                                                                          positions_col)

        print(f"Step {step}: After solving")
        grid, act_correct_arr, temp_flag = act_correct_row_by_clues(grid, row_clues, row_l_clues, row_r_clues,
                                                                    act_correct_arr)
        flag = flag or temp_flag
        grid, act_correct_arr, temp_flag = act_correct_col_by_clues(grid, col_clues, col_l_clues, col_r_clues,
                                                                    act_correct_arr)
        flag = flag or temp_flag
        grid, act_wrong_arr, bool_row_clues, locations_row_clues, temp_flag = find_filled_row(grid, row_clues,
                                                                                              row_l_clues, row_r_clues,
                                                                                              act_wrong_arr,
                                                                                              bool_row_clues,
                                                                                              locations_row_clues)
        flag = flag or temp_flag
        grid, act_wrong_arr, bool_col_clues, locations_col_clues, temp_flag = find_filled_col(grid, col_clues,
                                                                                              col_l_clues, col_r_clues,
                                                                                              act_wrong_arr,
                                                                                              bool_col_clues,
                                                                                              locations_col_clues)
        flag = flag or temp_flag

        grid, act_correct_arr, temp_flag = fill_last_one_row(grid, row_clues, act_correct_arr, act_wrong_arr)
        flag = flag or temp_flag
        grid, act_correct_arr, temp_flag = fill_last_one_col(grid, col_clues, act_correct_arr, act_wrong_arr)
        flag = flag or temp_flag

        """
        print("-----")
        for row in act_wrong_arr:
            print(row)
        print("-----")
        for row in act_correct_arr:
            print(row)
        """

        if (np.any(act_wrong_arr) or np.any(act_correct_arr)) and step < 50:
            work = True
            print(f"Step {step} completed.")
            step += 1
            print("Continue working...")
            if flag:
                print(f"Grid changed in step {step}.")
                break
        # temp_l, temp_r = rebuild_row_clues(grid, row_clues)
    valid = not flag
    return (grid, valid)  # , [positions_col[x][35] for x in range(1,len(positions_col)-1)]
    # return grid#act_correct_arr


def is_complete(grid, row_clues, col_clues):
    """
    检查当前网格是否是完全解

    参数:
    grid: 当前网格状态
    row_clues: 行线索列表
    col_clues: 列线索列表

    返回:
    布尔值，表示网格是否是完全解
    """
    # 检查是否有未确定的格子
    for i in range(len(grid)):
        for j in range(len(grid[0])):
            if grid[i][j] == -1:
                return False

    # 检查所有行是否符合线索
    for i in range(len(grid)):
        if not check_line(grid[i], row_clues[i]):
            return False

    # 检查所有列是否符合线索
    for j in range(len(grid[0])):
        column = [grid[i][j] for i in range(len(grid))]
        if not check_line(column, col_clues[j]):
            return False

    return True


def check_line(line, clue):
    """
    检查一行或一列是否符合给定的线索

    参数:
    line: 行或列的值列表
    clue: 对应的线索

    返回:
    布尔值，表示该行/列是否符合线索
    """
    # 计算连续的黑色格子组
    groups = []
    current_count = 0

    for cell in line:
        if cell == 1:  # 黑色格子
            current_count += 1
        elif current_count > 0:
            groups.append(current_count)
            current_count = 0

    if current_count > 0:
        groups.append(current_count)

    # 如果没有线索，应该有0组
    if not clue:
        return len(groups) == 0

    # 检查组数和每组的大小是否匹配
    return groups == clue


def sol_all_grid(grid, row_clues, col_clues):
    """
    使用深度优先搜索解决数织游戏

    参数:
    grid: 当前网格状态（二维列表，-1表示未确定，0表示白色，1表示黑色）
    row_clues: 行线索列表
    col_clues: 列线索列表

    返回:
    solution: 解（如果存在）
    solved: 布尔值，表示是否找到解
    """
    # 首先使用部分求解函数填充可以确定的格子
    partial_grid, valid = sol_sectional_grid(grid, row_clues, col_clues)
    # 如果部分求解已经发现矛盾，返回无解
    if not valid:
        # print("Contradiction found during partial solving.")
        return None, False

    # 检查是否已经完全解决
    # if is_complete(partial_grid, row_clues, col_clues):
    if not np.any(np.array(grid) == -1):
        print("Solution found!")
        return partial_grid, True

    # 找到第一个未确定的格子
    for i in range(len(partial_grid)):
        for j in range(len(partial_grid[0])):
            if partial_grid[i][j] == -1:  # 未确定的格子
                # new_grid = [row[:] for row in partial_grid]  # 创建网格副本
                new_grid = copy.deepcopy(partial_grid)
                new_grid[i][j] = 1
                print(f"Trying cell ({i}, {j}) as black")
                solution, solved = sol_all_grid(new_grid, row_clues, col_clues)
                if solved:
                    return solution, True

                # new_grid = [row[:] for row in partial_grid]  # 创建另一个网格副本
                new_grid = copy.deepcopy(partial_grid)
                new_grid[i][j] = 0
                print(f"Trying cell ({i}, {j}) as white")
                solution, solved = sol_all_grid(new_grid, row_clues, col_clues)
                if solved:
                    return solution, True

                # 两种可能性都导致矛盾，回溯
                return None, False

    # 如果没有找到未确定的格子但也不完整，返回无解
    return None, False


def solve_nonogram(row_clues, col_clues):
    total_row = sum(num for row in row_clues for num in row)
    total_col = sum(num for col in col_clues for num in col)
    if total_row != total_col:
        print("The puzzle is unsolvable due to inconsistent clues.")
        return None, False
    grid = initialize_grid(row_clues, col_clues)
    grid_1 = copy.deepcopy(grid)
    step_sol_1, valid_1 = sol_sectional_grid(grid_1, row_clues, col_clues)
    print("Attempting full backtracking if necessary...")
    if valid_1 and not np.any(np.array(step_sol_1) == -1):
        print("Solution found by sectional solving!")
        return np.array(step_sol_1)[1:-1, 1:-1].tolist(), True
    grid_2 = copy.deepcopy(grid)
    step_sol_2, valid_2 = sol_all_grid(grid_2, row_clues, col_clues)
    if valid_2:
        print("Solution found by backtracking!")
        return np.array(step_sol_2)[1:-1, 1:-1].tolist(), True
    else:
        print("solution may not exist or not unique, but sectional solving result is returned.")
        return np.array(step_sol_1)[1:-1, 1:-1].tolist(), False


def plot_special_matrix(matrix):
    font = {'family': 'SimHei',
            'weight': 'bold',
            'size': '16'}
    plt.rc('font', **font)
    n = len(matrix)

    # 检查是否为方阵
    if any(len(row) != n for row in matrix):
        print("错误：矩阵必须是方阵")
        return

    # 检查n是否为5的倍数
    if n % 5 != 0:
        print(f"错误：n={n}不是5的倍数")
        return

    # 检查矩阵元素是否只包含-1, 0, 1
    valid_values = {-1, 0, 1}
    for i in range(n):
        for j in range(n):
            if matrix[i][j] not in valid_values:
                print(f"错误：位置({i},{j})的值{matrix[i][j]}无效")
                return

    # 创建图形和坐标轴
    fig, ax = plt.subplots(figsize=(8, 8))
    ax.set_xlim(0, n)
    ax.set_ylim(0, n)
    ax.set_aspect('equal')
    ax.invert_yaxis()  # 矩阵第一行在顶部
    ax.set_xticks([])
    ax.set_yticks([])

    # 定义颜色映射
    cmap = ListedColormap(['white', 'blue', 'yellow'])

    # 绘制单元格
    for i in range(n):
        for j in range(n):
            # 确定单元格颜色
            color = cmap(matrix[i][j] + 1)  # 映射：-1->0, 0->1, 1->2
            rect = Rectangle((j, i), 1, 1, facecolor=color,
                             edgecolor='gray', linewidth=1)
            ax.add_patch(rect)

    # 添加粗网格线（每5格）
    for pos in range(0, n + 1, 5):
        # 水平粗线
        ax.axhline(y=pos, xmin=0, xmax=n, color='black', linewidth=3)
        # 垂直粗线
        ax.axvline(x=pos, ymin=0, ymax=n, color='black', linewidth=3)

    plt.title(f"{n}×{n} 矩阵可视化")
    plt.tight_layout()
    plt.show()


# 测试示例
if __name__ == "__main__":
    # 示例行提示和列提示:10*10
    row_clues = [[2, 2], [8], [1, 2, 3], [4], [2, 1], [3], [1, 2], [2, 3], [5, 1], [4]]
    col_clues = [[1, 4, 2], [1, 3], [2, 2], [1, 4], [3], [2, 1], [1, 2], [2], [2, 1], [4]]

    # 初始化网格
    grid = solve_nonogram(row_clues, col_clues)

    # 打印初始化的网格
    for row in grid:
        print(row)
