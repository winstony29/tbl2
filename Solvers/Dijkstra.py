"""
Source code taken from:
Solving Maze with Python by Max Reynolds:
https://towardsdatascience.com/solving-mazes-with-python-f7a412f2493f

Adapted to solve a grid maze (0 = walkable, 1 = wall).
"""

import numpy as np

try:
    import maze_data_generated_mazemate as maze_data
except ModuleNotFoundError:
    # Supports running from repository root: `python3 -m Solvers.Dijkstra`
    from Solvers import maze_data_generated_mazemate as maze_data

try:
    import matplotlib.pyplot as plt  # install matplotlib package to use pyplot
except ModuleNotFoundError:
    plt = None

"""
DO NOT NEED TO CHANGE THIS SECTION --- START
"""


# helper functions and classes
class Vertex:
    def __init__(self, x_coord, y_coord):
        self.x = x_coord
        self.y = y_coord
        self.d = float('inf')  # current distance from source node
        self.parent_x = None
        self.parent_y = None
        self.processed = False
        self.index_in_queue = None


# return neighbor directly above, below, right and left
def get_neighbors(mat, maze_grid, r, c):
    shape = mat.shape
    neighbors = []

    # ensure neighbors are within image boundaries
    if r > 0 and mat[r - 1][c] is not None and maze_grid[r - 1][c] == 0 and not mat[r - 1][c].processed:
        neighbors.append(mat[r - 1][c])
    if r < shape[0] - 1 and mat[r + 1][c] is not None and maze_grid[r + 1][c] == 0 and not mat[r + 1][c].processed:
        neighbors.append(mat[r + 1][c])
    if c > 0 and mat[r][c - 1] is not None and maze_grid[r][c - 1] == 0 and not mat[r][c - 1].processed:
        neighbors.append(mat[r][c - 1])
    if c < shape[1] - 1 and mat[r][c + 1] is not None and maze_grid[r][c + 1] == 0 and not mat[r][c + 1].processed:
        neighbors.append(mat[r][c + 1])
    return neighbors


def bubble_up(queue, index):
    if index <= 0:
        return queue
    p_index = (index - 1) // 2
    if queue[index].d < queue[p_index].d:
        queue[index], queue[p_index] = queue[p_index], queue[index]
        queue[index].index_in_queue = index
        queue[p_index].index_in_queue = p_index
        queue = bubble_up(queue, p_index)
    return queue


def bubble_down(queue, index):
    length = len(queue)
    lc_index = 2 * index + 1
    rc_index = lc_index + 1
    if lc_index >= length:
        return queue
    if lc_index < length and rc_index >= length:  # just left child
        if queue[index].d > queue[lc_index].d:
            queue[index], queue[lc_index] = queue[lc_index], queue[index]
            queue[index].index_in_queue = index
            queue[lc_index].index_in_queue = lc_index
            queue = bubble_down(queue, lc_index)
    else:
        small = lc_index
        if queue[lc_index].d > queue[rc_index].d:
            small = rc_index
        if queue[small].d < queue[index].d:
            queue[index], queue[small] = queue[small], queue[index]
            queue[index].index_in_queue = index
            queue[small].index_in_queue = small
            queue = bubble_down(queue, small)
    return queue


# uniform move cost (up/down/left/right)
def get_distance(_u, _v):
    return 1.0


def drawPath(maze_grid, path, src, dst):
    rows = len(maze_grid)
    cols = len(maze_grid[0])

    # white walkable cells, black walls
    vis = np.full((rows, cols, 3), 255, dtype=np.uint8)
    for r in range(rows):
        for c in range(cols):
            if maze_grid[r][c] == 1:
                vis[r][c] = [0, 0, 0]

    # blue path
    for x, y in path:
        vis[y][x] = [0, 0, 255]

    # green start, red end
    vis[src[1]][src[0]] = [0, 255, 0]
    vis[dst[1]][dst[0]] = [255, 0, 0]

    return vis


def find_shortest_path(maze_grid, src, dst):
    pq = []  # min-heap priority queue
    source_x = src[0]
    source_y = src[1]
    dest_x = dst[0]
    dest_y = dst[1]

    imagerows, imagecols = len(maze_grid), len(maze_grid[0])

    # Validate coordinates and walls
    if not (0 <= source_x < imagecols and 0 <= source_y < imagerows):
        print(f"Error: start {src} is outside maze bounds.")
        return []
    if not (0 <= dest_x < imagecols and 0 <= dest_y < imagerows):
        print(f"Error: end {dst} is outside maze bounds.")
        return []
    if maze_grid[source_y][source_x] == 1:
        print(f"Error: start {src} is inside a wall.")
        return []
    if maze_grid[dest_y][dest_x] == 1:
        print(f"Error: end {dst} is inside a wall.")
        return []
    if src == dst:
        return [src]

    matrix = np.full((imagerows, imagecols), None)
    # access matrix elements by matrix[row][col]

    # fill matrix with vertices (walkable cells only)
    for r in range(imagerows):
        for c in range(imagecols):
            if maze_grid[r][c] == 0:
                matrix[r][c] = Vertex(c, r)
                matrix[r][c].index_in_queue = len(pq)
                pq.append(matrix[r][c])

    # set source distance value to 0
    matrix[source_y][source_x].d = 0

    # maintain min-heap invariant (minimum d Vertex at list index 0)
    pq = bubble_up(pq, matrix[source_y][source_x].index_in_queue)

    while len(pq) > 0:
        u = pq[0]  # smallest-value unprocessed node

        # remove node of interest from the queue
        pq[0] = pq[-1]
        pq[0].index_in_queue = 0
        pq.pop()
        if len(pq) > 0:
            pq = bubble_down(pq, 0)  # min-heap function

        u.processed = True

        # early stop once destination is finalized
        if u.x == dest_x and u.y == dest_y:
            break

        neighbors = get_neighbors(matrix, maze_grid, u.y, u.x)
        for v in neighbors:
            dist = get_distance((u.y, u.x), (v.y, v.x))
            if u.d + dist < v.d:
                v.d = u.d + dist
                v.parent_x = u.x  # keep track of the shortest path
                v.parent_y = u.y
                idx = v.index_in_queue
                pq = bubble_down(pq, idx)
                pq = bubble_up(pq, idx)

    if matrix[dest_y][dest_x].d == float('inf'):
        print(f"No path found from {src} to {dst}.")
        return []

    path = []
    iter_v = matrix[dest_y][dest_x]
    while iter_v is not None:
        path.append((iter_v.x, iter_v.y))
        if iter_v.parent_x is None or iter_v.parent_y is None:
            break
        iter_v = matrix[iter_v.parent_y][iter_v.parent_x]
    return path[::-1]


"""
DO NOT NEED TO CHANGE THIS SECTION --- END
"""

if __name__ == "__main__":
    # Read maze data generated by MazeMate
    maze_grid = maze_data.maze_grid
    start = maze_data.start
    end = maze_data.end

    p = find_shortest_path(maze_grid, start, end)
    print("Path:", p)

    if p:
        if plt is None:
            print("matplotlib is not installed; skipping visualization.")
        else:
            vis = drawPath(maze_grid, p, start, end)
            plt.figure()
            plt.imshow(vis)
            plt.title("Dijkstra Path on Grid Maze")
            plt.show()
