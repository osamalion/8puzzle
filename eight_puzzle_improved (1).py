import tkinter as tk
from tkinter import messagebox
import random
import heapq


GOAL_STATE = (1, 2, 3, 4, 5, 6, 7, 8, 0)


class PuzzleSolver:
    def __init__(self):
        self.goal_positions = {
            1: (0, 0), 2: (0, 1), 3: (0, 2),
            4: (1, 0), 5: (1, 1), 6: (1, 2),
            7: (2, 0), 8: (2, 1), 0: (2, 2)
        }

    def manhattan_distance(self, state):
        """Heuristic function: sum of Manhattan distances for all tiles."""
        distance = 0
        for index, value in enumerate(state):
            if value == 0:
                continue
            current_row, current_col = divmod(index, 3)
            goal_row, goal_col = self.goal_positions[value]
            distance += abs(current_row - goal_row) + abs(current_col - goal_col)
        return distance

    def get_neighbors(self, state):
        """
        Return all valid neighboring states.
        blank_direction = direction of the empty tile.
        tile_direction = direction of the numbered tile, which is clearer for users.
        """
        neighbors = []
        zero_index = state.index(0)
        row, col = divmod(zero_index, 3)

        directions = [
            (-1, 0, "↑", "↓"),
            (1, 0, "↓", "↑"),
            (0, -1, "←", "→"),
            (0, 1, "→", "←")
        ]

        for dr, dc, blank_direction, tile_direction in directions:
            new_row, new_col = row + dr, col + dc
            if 0 <= new_row < 3 and 0 <= new_col < 3:
                new_index = new_row * 3 + new_col
                moved_tile = state[new_index]

                new_state = list(state)
                new_state[zero_index], new_state[new_index] = new_state[new_index], new_state[zero_index]

                neighbors.append({
                    "state": tuple(new_state),
                    "blank_direction": blank_direction,
                    "tile_direction": tile_direction,
                    "moved_tile": moved_tile
                })
        return neighbors

    def is_solvable(self, state):
        nums = [x for x in state if x != 0]
        inversions = 0
        for i in range(len(nums)):
            for j in range(i + 1, len(nums)):
                if nums[i] > nums[j]:
                    inversions += 1
        return inversions % 2 == 0

    def solve(self, start_state):
        """Solve the 8-puzzle using A* search with Manhattan distance heuristic."""
        if not self.is_solvable(start_state):
            return None

        frontier = []
        start_h = self.manhattan_distance(start_state)
        heapq.heappush(frontier, (start_h, 0, start_state))

        came_from = {start_state: None}
        g_score = {start_state: 0}
        closed_set = set()

        while frontier:
            _, current_cost, current_state = heapq.heappop(frontier)

            if current_state in closed_set:
                continue
            closed_set.add(current_state)

            if current_state == GOAL_STATE:
                return self.reconstruct_path(came_from, current_state)

            for neighbor_info in self.get_neighbors(current_state):
                neighbor = neighbor_info["state"]

                if neighbor in closed_set:
                    continue

                tentative_g = current_cost + 1
                if neighbor not in g_score or tentative_g < g_score[neighbor]:
                    g_score[neighbor] = tentative_g
                    priority = tentative_g + self.manhattan_distance(neighbor)
                    heapq.heappush(frontier, (priority, tentative_g, neighbor))
                    came_from[neighbor] = current_state

        return None

    def reconstruct_path(self, came_from, current):
        path = []
        while current is not None:
            path.append(current)
            current = came_from[current]
        path.reverse()
        return path


class EightPuzzleGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("8 Puzzle Game with AI")
        self.root.resizable(False, False)

        self.solver = PuzzleSolver()
        self.state = list(GOAL_STATE)
        self.buttons = []
        self.move_count = 0
        self.solving = False
        self.possibility_window = None

        self.title_label = tk.Label(root, text="8 Puzzle Game using AI (A*)", font=("Arial", 16, "bold"))
        self.title_label.grid(row=0, column=0, columnspan=4, pady=10)

        self.info_label = tk.Label(root, text="Moves: 0", font=("Arial", 12))
        self.info_label.grid(row=1, column=0, columnspan=4, pady=5)

        self.create_board()

        self.shuffle_button = tk.Button(root, text="Shuffle", width=10, command=self.shuffle_board, bg="#4CAF50", fg="white")
        self.shuffle_button.grid(row=5, column=0, pady=10, padx=2)

        self.solve_button = tk.Button(root, text="Solve with AI", width=10, command=self.solve_with_ai, bg="#2196F3", fg="white")
        self.solve_button.grid(row=5, column=1, pady=10, padx=2)

        self.possibilities_button = tk.Button(root, text="Show Moves", width=10, command=self.show_possibilities, bg="#FF9800", fg="white")
        self.possibilities_button.grid(row=5, column=2, pady=10, padx=2)

        self.reset_button = tk.Button(root, text="Reset", width=10, command=self.reset_board, bg="#f44336", fg="white")
        self.reset_button.grid(row=5, column=3, pady=10, padx=2)

        self.control_buttons = [
            self.shuffle_button,
            self.solve_button,
            self.possibilities_button,
            self.reset_button
        ]

        self.update_board()

    def create_board(self):
        for i in range(3):
            row_buttons = []
            for j in range(3):
                btn = tk.Button(
                    self.root,
                    text="",
                    width=6,
                    height=3,
                    font=("Arial", 20, "bold"),
                    command=lambda r=i, c=j: self.tile_click(r, c)
                )
                btn.grid(row=i + 2, column=j, padx=5, pady=5)
                row_buttons.append(btn)
            self.buttons.append(row_buttons)

    def set_controls_state(self, state):
        for button in self.control_buttons:
            button.config(state=state)

    def update_board(self):
        for i in range(3):
            for j in range(3):
                value = self.state[i * 3 + j]
                btn = self.buttons[i][j]
                if value == 0:
                    btn.config(text="", bg="lightgray", state="disabled")
                else:
                    tile_state = "disabled" if self.solving else "normal"
                    btn.config(text=str(value), bg="white", state=tile_state)
        self.info_label.config(text=f"Moves: {self.move_count}")

    def tile_click(self, row, col):
        if self.solving:
            return

        zero_index = self.state.index(0)
        zero_row, zero_col = divmod(zero_index, 3)

        if abs(zero_row - row) + abs(zero_col - col) == 1:
            clicked_index = row * 3 + col
            self.state[zero_index], self.state[clicked_index] = self.state[clicked_index], self.state[zero_index]
            self.move_count += 1
            self.update_board()
            self.check_win()

    def check_win(self):
        if tuple(self.state) == GOAL_STATE:
            messagebox.showinfo("Congratulations", f"You solved the puzzle in {self.move_count} moves!")

    def reset_board(self):
        if self.solving:
            return
        self.state = list(GOAL_STATE)
        self.move_count = 0
        self.close_possibility_window()
        self.update_board()

    def shuffle_board(self):
        if self.solving:
            return

        self.state = list(GOAL_STATE)
        zero_index = self.state.index(0)

        for _ in range(100):
            row, col = divmod(zero_index, 3)
            possible_moves = []

            for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                new_row, new_col = row + dr, col + dc
                if 0 <= new_row < 3 and 0 <= new_col < 3:
                    possible_moves.append((new_row, new_col))

            move_row, move_col = random.choice(possible_moves)
            new_index = move_row * 3 + move_col
            self.state[zero_index], self.state[new_index] = self.state[new_index], self.state[zero_index]
            zero_index = new_index

        self.move_count = 0
        self.close_possibility_window()
        self.update_board()

    def close_possibility_window(self):
        if self.possibility_window and self.possibility_window.winfo_exists():
            self.possibility_window.destroy()
        self.possibility_window = None

    def show_possibilities(self):
        if self.solving:
            return

        current_state = tuple(self.state)
        neighbors = self.solver.get_neighbors(current_state)

        if not neighbors:
            messagebox.showinfo("No Moves", "No possible moves from this position!")
            return

        self.close_possibility_window()

        self.possibility_window = tk.Toplevel(self.root)
        self.possibility_window.title("Possible Moves")
        self.possibility_window.geometry("520x450")
        self.possibility_window.resizable(False, False)
        self.possibility_window.protocol("WM_DELETE_WINDOW", self.close_possibility_window)

        title = tk.Label(self.possibility_window, text="POSSIBLE MOVES:", font=("Arial", 14, "bold"))
        title.pack(pady=10)

        # Scrollable area for all possible moves.
        # The mouse wheel is bound to the Toplevel window so it works even
        # when the cursor is over labels, frames, or puzzle cells.
        container = tk.Frame(self.possibility_window)
        container.pack(fill="both", expand=True, padx=10)

        canvas = tk.Canvas(container, width=490, height=330, highlightthickness=0)
        scrollbar = tk.Scrollbar(container, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas)

        canvas_window = canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        def update_scroll_region(event=None):
            canvas.configure(scrollregion=canvas.bbox("all"))
            canvas.itemconfig(canvas_window, width=canvas.winfo_width())

        def on_mousewheel(event):
            # Windows/macOS use event.delta. Linux often uses Button-4/Button-5.
            if event.num == 4:
                canvas.yview_scroll(-1, "units")
            elif event.num == 5:
                canvas.yview_scroll(1, "units")
            else:
                canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

        def bind_mousewheel(event=None):
            self.possibility_window.bind_all("<MouseWheel>", on_mousewheel)
            self.possibility_window.bind_all("<Button-4>", on_mousewheel)
            self.possibility_window.bind_all("<Button-5>", on_mousewheel)

        def unbind_mousewheel(event=None):
            self.possibility_window.unbind_all("<MouseWheel>")
            self.possibility_window.unbind_all("<Button-4>")
            self.possibility_window.unbind_all("<Button-5>")

        self.possibility_window.bind("<Enter>", bind_mousewheel)
        self.possibility_window.bind("<Leave>", unbind_mousewheel)
        self.possibility_window.bind("<Destroy>", unbind_mousewheel)
        bind_mousewheel()

        scrollable_frame.bind("<Configure>", update_scroll_region)
        canvas.bind("<Configure>", update_scroll_region)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        current_frame = tk.LabelFrame(scrollable_frame, text="Current State", font=("Arial", 12))
        current_frame.pack(pady=5, padx=10, fill="x")
        self.print_puzzle(current_frame, self.state)

        solution = self.solver.solve(current_state)
        best_next_state = None
        if solution and len(solution) > 1:
            best_next_state = solution[1]

        best_frame = tk.LabelFrame(scrollable_frame, text="Best AI Move", font=("Arial", 12, "bold"))
        best_frame.pack(pady=10, padx=10, fill="x")

        if best_next_state is None:
            tk.Label(
                best_frame,
                text="The puzzle is already solved.",
                font=("Arial", 12, "bold"),
                fg="green"
            ).pack(anchor="w", padx=5, pady=5)
        else:
            best_info = next(info for info in neighbors if info["state"] == best_next_state)
            remaining_moves = len(solution) - 2
            tk.Label(
                best_frame,
                text=(
                    f"Best move: Move tile {best_info['moved_tile']} {best_info['tile_direction']} "
                    f"- then {remaining_moves} move(s) remain to solve."
                ),
                font=("Arial", 12, "bold"),
                fg="green"
            ).pack(anchor="w", padx=5, pady=5)
            self.print_puzzle(best_frame, list(best_next_state))

        moves_frame = tk.LabelFrame(scrollable_frame, text=f"{len(neighbors)} Possible Moves", font=("Arial", 12))
        moves_frame.pack(pady=10, padx=10, fill="both", expand=True)

        for i, neighbor_info in enumerate(neighbors):
            new_state = neighbor_info["state"]
            moved_tile = neighbor_info["moved_tile"]
            tile_direction = neighbor_info["tile_direction"]
            blank_direction = neighbor_info["blank_direction"]
            heuristic_score = self.solver.manhattan_distance(new_state)
            is_best_move = new_state == best_next_state

            move_frame = tk.Frame(moves_frame, relief="groove" if is_best_move else "flat", bd=2 if is_best_move else 0)
            move_frame.pack(fill="x", padx=5, pady=5)

            label_text = (
                f"{i + 1}. Move tile {moved_tile} {tile_direction} "
                f"(empty space moves {blank_direction}) | Manhattan score: {heuristic_score}"
            )
            if is_best_move:
                label_text += "  ✅ BEST MOVE"

            dir_label = tk.Label(
                move_frame,
                text=label_text,
                font=("Arial", 12, "bold"),
                fg="green" if is_best_move else "blue"
            )
            dir_label.pack(anchor="w")

            self.print_puzzle(move_frame, list(new_state))

        close_btn = tk.Button(self.possibility_window, text="Close", command=self.close_possibility_window, bg="#f44336", fg="white")
        close_btn.pack(pady=10)

    def print_puzzle(self, parent, state):
        puzzle_frame = tk.Frame(parent, relief="solid", bd=1)
        puzzle_frame.pack(pady=2)

        for i in range(3):
            row_frame = tk.Frame(puzzle_frame)
            row_frame.pack()
            for j in range(3):
                value = state[i * 3 + j]
                cell = tk.Label(
                    row_frame,
                    text=str(value) if value != 0 else "",
                    width=3,
                    height=1,
                    font=("Arial", 16, "bold"),
                    relief="ridge",
                    bg="white" if value != 0 else "lightgray"
                )
                cell.pack(side="left", padx=1, pady=1)

    def solve_with_ai(self):
        if self.solving:
            return

        current_state = tuple(self.state)
        solution = self.solver.solve(current_state)

        if solution is None:
            messagebox.showerror("No Solution", "This puzzle configuration cannot be solved.")
            return

        self.solving = True
        self.close_possibility_window()
        self.set_controls_state("disabled")
        self.update_board()
        self.animate_solution(solution[1:])

    def animate_solution(self, steps):
        if not steps:
            self.solving = False
            self.set_controls_state("normal")
            self.update_board()
            self.check_win()
            return

        self.state = list(steps[0])
        self.move_count += 1
        self.update_board()
        self.root.after(500, lambda: self.animate_solution(steps[1:]))


if __name__ == "__main__":
    root = tk.Tk()
    app = EightPuzzleGUI(root)
    root.mainloop()
