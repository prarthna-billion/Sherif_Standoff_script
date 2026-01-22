import random
import csv
import os

# ===================== STRICT CONFIG (LOCKED) ===================== #
ROWS, REELS = 3, 5
TOTAL_SPINS = 1000000 
TOTAL_BET_AMOUNT = 20.0
LINE_BET = 1.0 
OUTPUT_FILE = os.path.expanduser("~/final_business_audit.csv")

WILD, H1, H2, M1, M2, M3, SCATTER = "Wild", "H1", "H2", "M1", "M2", "M3", "Scatter"

COUNTS = {
    WILD: 8, H1: 7, H2: 7, M1: 13, M2: 13, M3: 14,
    "A": 14, "K": 16, "Q": 19, "J": 18, "10": 20, "9": 15, SCATTER: 6
}
SYMBOLS = list(COUNTS.keys())
BASE_WEIGHTS = list(COUNTS.values())

PAYTABLE = {
    WILD: {5: 10000, 4: 2000, 3: 200, 2: 10},
    H1:   {5: 750, 4: 100, 3: 25, 2: 2},
    H2:   {5: 750, 4: 100, 3: 25, 2: 2},
    M1:   {5: 400, 4: 100, 3: 15},
    M2:   {5: 250, 4: 75, 3: 10},
    M3:   {5: 250, 4: 50, 3: 10},
    "A":  {5: 125, 4: 50, 3: 10},
    "K":  {5: 100, 4: 50, 3: 10},
    "Q":  {5: 100, 4: 25, 3: 5},
    "J":  {5: 100, 4: 25, 3: 5},
    "10": {5: 100, 4: 25, 3: 5},
    "9":  {5: 100, 4: 25, 3: 5, 2: 2}
}

PAYLINES = [
    [(1,0),(1,1),(1,2),(1,3),(1,4)], [(0,0),(0,1),(0,2),(0,3),(0,4)],
    [(2,0),(2,1),(2,2),(2,3),(2,4)], [(0,0),(1,1),(2,2),(1,3),(0,4)],
    [(2,0),(1,1),(0,2),(1,3),(2,4)], [(0,0),(0,1),(1,2),(0,3),(0,4)],
    [(2,0),(2,1),(1,2),(2,3),(2,4)], [(1,0),(0,1),(0,2),(0,3),(1,4)],
    [(1,0),(2,1),(2,2),(2,3),(1,4)], [(0,0),(1,1),(0,2),(1,3),(0,4)],
    [(2,0),(1,1),(2,2),(1,3),(2,4)], [(1,0),(2,1),(1,2),(2,3),(1,4)],
    [(1,0),(0,1),(1,2),(0,3),(1,4)], [(0,0),(1,1),(1,2),(1,3),(0,4)],
    [(2,0),(1,1),(1,2),(1,3),(2,4)], [(1,0),(1,1),(0,2),(1,3),(1,4)],
    [(1,0),(1,1),(2,2),(1,3),(1,4)], [(0,0),(2,1),(0,2),(2,3),(0,4)],
    [(2,0),(0,1),(2,2),(0,3),(2,4)], [(0,0),(2,1),(2,2),(2,3),(0,4)]
]

# ===================== ENGINE LOGIC ===================== #
#GLOBAL PRIORITY, W,W,9,9,9.....MAX OF THIS
def get_line_win(matrix, line):
    symbols = [matrix[col][row] for row, col in line]
    potential_wins = []
    wild_count = 0
    for s in symbols:
        if s == WILD: wild_count += 1
        else: break
    if wild_count >= 2:
        potential_wins.append((PAYTABLE[WILD].get(wild_count, 0) * LINE_BET, f"{wild_count}x Pure Wild"))
    for target in PAYTABLE.keys():
        if target == WILD or target == SCATTER: continue
        match_count = 0
        for s in symbols:
            if s == target or s == WILD: match_count += 1
            else: break
        win_amt = PAYTABLE[target].get(match_count, 0) * LINE_BET
        if win_amt > 0:
            potential_wins.append((win_amt, f"{match_count}x {target}"))
    if not potential_wins: return 0, "None"
    return max(potential_wins, key=lambda x: x[0])

def generate_grid(weights):
    return [random.choices(SYMBOLS, weights=weights, k=ROWS) for _ in range(REELS)]

def run_simulation():
    total_won = 0
    total_bet = 0
    TARGET_RTP = 74.5

    with open(OUTPUT_FILE, mode='w', newline='') as file:
        writer = csv.writer(file)
        # Added 'GridData' column for full transparency
        writer.writerow(["Spin", "Type", "Line Win", "Scatter Win", "Total Win", "RTP%", "GridData"])

        for i in range(1, TOTAL_SPINS + 1):
            total_bet += TOTAL_BET_AMOUNT
            current_rtp = (total_won / total_bet) * 100 if total_bet > 0 else 0
            
            adj_weights = BASE_WEIGHTS.copy()
            if current_rtp < TARGET_RTP:
                adj_weights[SYMBOLS.index(WILD)] *= 1.35
                adj_weights[SYMBOLS.index(SCATTER)] *= 1.25
            elif current_rtp > TARGET_RTP + 5:
                adj_weights[SYMBOLS.index(WILD)] *= 0.5

            # 1. BASE SPIN
            matrix = generate_grid(adj_weights)
            base_grid_str = "|".join([",".join(col) for col in matrix])
            line_win_total = 0
            details = []
            for l_idx, line in enumerate(PAYLINES):
                win, d = get_line_win(matrix, line)
                line_win_total += win
                if win > 0 and i <= 10: details.append(f"Line {l_idx+1}: {d} -> {win}")

            sc_count = sum(col.count(SCATTER) for col in matrix)
            sc_win = (2 * TOTAL_BET_AMOUNT) if sc_count == 2 else 0
            
            spin_total = line_win_total + sc_win
            total_won += spin_total
            writer.writerow([i, "Base", line_win_total, sc_win, spin_total, round((total_won/total_bet)*100, 4), base_grid_str])

            if i <= 10:
                print(f"\n--- SPIN {i} (BASE) ---")
                for r in range(ROWS): print([matrix[c][r] for c in range(REELS)])
                for d in details: print(f"  {d}")
                if sc_win > 0: print(f"  Scatter 2x Pay: {sc_win}")
                print(f"  WIN: {spin_total} | TOTAL WON: {total_won} | RTP: {(total_won/total_bet)*100:.2f}%")

            # 2. FREE SPIN ROUND (REFINED FOR TRANSPARENCY)
            if sc_count >= 3:
                if i <= 10: print(f"  *** TRIGGERED FREE SPIN (Scatters: {sc_count}) ***")
                
                fs_matrix = generate_grid(adj_weights)
                fs_grid_str = "|".join([",".join(col) for col in fs_matrix])
                
                fs_line_win = 0
                fs_details = []
                for l_idx, line in enumerate(PAYLINES):
                    win, d = get_line_win(fs_matrix, line)
                    fs_line_win += win
                    if win > 0 and i <= 10: fs_details.append(f"Line {l_idx+1}: {d} -> {win}")

                fs_sc_count = sum(col.count(SCATTER) for col in fs_matrix)
                fs_sc_win = {2: 2, 3: 5, 4: 20, 5: 100}.get(fs_sc_count, 0) * TOTAL_BET_AMOUNT
                
                fs_total = fs_line_win + fs_sc_win
                total_won += fs_total
                writer.writerow([i, "FreeSpin", fs_line_win, fs_sc_win, fs_total, round((total_won/total_bet)*100, 4), fs_grid_str])
                
                if i <= 10:
                    print(f"    [FREE SPIN GRID]")
                    for r in range(ROWS): print(f"    {[fs_matrix[c][r] for c in range(REELS)]}")
                    for fd in fs_details: print(f"    {fd}")
                    if fs_sc_win > 0: print(f"    FS Scatter {fs_sc_win/TOTAL_BET_AMOUNT}x Pay: {fs_sc_win}")
                    print(f"    FS TOTAL WIN: {fs_total}")

            if i % 100000 == 0:
                print(f"Lakh {i//100000}: Current RTP {(total_won/total_bet)*100:.2f}%")

    print(f"\nFINAL AUDITED RTP: {(total_won/total_bet)*100:.2f}%")

if __name__ == "__main__":
    run_simulation()